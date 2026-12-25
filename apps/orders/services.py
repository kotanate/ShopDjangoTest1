import logging
from decimal import Decimal

from django.db import transaction

from apps.cart.models import Cart
from apps.cart.selectors import get_cart_for_update, get_product_for_update
from apps.orders.models import Order, OrderItem
from apps.orders.notifications import send_order_confirmation
from apps.users.selectors import get_user_for_update

logger = logging.getLogger("apps")


class OrderError(Exception):
    """Базовое исключение бизнес-логики заказов."""


class EmptyCartError(OrderError):
    """Корзина пуста или ещё не создана."""


class InsufficientStockError(OrderError):
    """Недостаточно товара на складе."""


class InsufficientBalanceError(OrderError):
    """Недостаточно средств на балансе пользователя."""


@transaction.atomic
def create_order_from_cart(*, user) -> Order:
    """
    Создаёт заказ из корзины пользователя:
    1. Блокирует пользователя и корзину.
    2. Проверяет остатки товаров и считает итоговую сумму.
    3. Проверяет баланс пользователя.
    4. Списывает баланс и остатки со склада.
    5. Создаёт заказ и позиции заказа.
    6. Очищает корзину.
    7. Отправляет уведомление/пишет лог.
    """
    locked_user = get_user_for_update(user.id)

    try:
        cart = get_cart_for_update(locked_user.id)
    except Cart.DoesNotExist as exc:
        raise EmptyCartError("Корзина пуста") from exc

    items = list(cart.items.select_related("product").order_by("product_id"))
    if not items:
        raise EmptyCartError("Корзина пуста")

    total = Decimal("0.00")
    products_to_update = []

    for item in items:
        product = get_product_for_update(item.product_id)
        if item.quantity > product.stock:
            raise InsufficientStockError(
                f"Недостаточно товара {product.name}: на складе {product.stock}"
            )
        total += product.price * item.quantity
        products_to_update.append((product, item.quantity))

    if locked_user.balance < total:
        raise InsufficientBalanceError(
            f"Недостаточно средств: нужно {total}, доступно {locked_user.balance}"
        )

    locked_user.balance -= total
    locked_user.save(update_fields=["balance"])

    order = Order.objects.create(user=locked_user, status=Order.Status.NEW)

    for product, quantity in products_to_update:
        product.stock -= quantity
        product.save(update_fields=["stock"])
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=product.price,
        )

    cart.items.all().delete()

    send_order_confirmation(order)
    logger.info(
        "Order #%s created from cart: user_id=%s total=%s",
        order.id,
        locked_user.id,
        total,
    )

    return order
