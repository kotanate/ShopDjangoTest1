import logging

from django.core.mail import send_mail

logger = logging.getLogger("apps")


def send_order_confirmation(order) -> None:
    logger.info(
        "Order #%s created for user %s (items=%s)",
        order.id,
        order.user_id,
        order.items.count(),
    )
    if order.user.email:
        send_mail(
            subject=f"Заказ #{order.id} создан",
            message=f"Ваш заказ #{order.id} успешно оформлен.",
            from_email="noreply@shop.local",
            recipient_list=[order.user.email],
            fail_silently=True,
        )
