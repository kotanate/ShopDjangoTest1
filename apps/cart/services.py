import logging

from django.db import transaction

from apps.cart.models import Cart, CartItem
from apps.cart.selectors import get_product_for_update

logger = logging.getLogger("apps")


class CartError(Exception):
    pass


class InsufficientStockError(CartError):
    pass


def get_or_create_cart(user) -> Cart:
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@transaction.atomic
def add_to_cart(*, user, product_id: int, quantity: int) -> CartItem:
    if quantity <= 0:
        raise CartError("Количество должно быть положительным")

    cart = get_or_create_cart(user)
    product = get_product_for_update(product_id)

    if not product.is_active:
        raise CartError("Товар недоступен")

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={"quantity": quantity},
    )
    if not created:
        item.quantity += quantity

    if item.quantity > product.stock:
        raise InsufficientStockError(f"На складе только {product.stock} шт. товара {product.name}")

    item.save(update_fields=["quantity"])
    logger.info(
        "Cart item added: user_id=%s product_id=%s qty=%s",
        user.id,
        product.id,
        item.quantity,
    )
    return item


@transaction.atomic
def update_cart_item(*, user, item_id: int, quantity: int) -> CartItem | None:
    if quantity <= 0:
        raise CartError("Количество должно быть положительным")

    try:
        item = (
            CartItem.objects.select_for_update()
            .select_related("product", "cart")
            .get(pk=item_id, cart__user=user)
        )
    except CartItem.DoesNotExist as exc:
        raise CartError("Позиция корзины не найдена") from exc

    product = get_product_for_update(item.product_id)
    if quantity > product.stock:
        raise InsufficientStockError(f"На складе только {product.stock} шт. товара {product.name}")

    item.quantity = quantity
    item.save(update_fields=["quantity"])
    logger.info(
        "Cart item updated: user_id=%s item_id=%s qty=%s",
        user.id,
        item.id,
        item.quantity,
    )
    return item


@transaction.atomic
def remove_cart_item(*, user, item_id: int) -> None:
    deleted, _ = CartItem.objects.filter(pk=item_id, cart__user=user).delete()
    if not deleted:
        raise CartError("Позиция корзины не найдена")
    logger.info("Cart item removed: user_id=%s item_id=%s", user.id, item_id)


@transaction.atomic
def clear_cart(*, cart: Cart) -> None:
    cart.items.all().delete()
