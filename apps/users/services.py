import logging
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from apps.users.selectors import get_user_for_update

logger = logging.getLogger("apps")
User = get_user_model()


@transaction.atomic
def register_user(
    *,
    username: str,
    email: str,
    password: str,
    first_name: str = "",
    last_name: str = "",
) -> User:
    validate_password(password)
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
    )
    logger.info("User registered: id=%s username=%s", user.id, user.username)
    return user


@transaction.atomic
def top_up_balance(*, user_id: int, amount: Decimal) -> User:
    if amount <= Decimal("0.00"):
        raise ValueError("Сумма пополнения должна быть больше нуля")

    user = get_user_for_update(user_id)
    user.balance += amount
    user.save(update_fields=["balance"])

    logger.info(
        "Balance topped up: user_id=%s amount=%s new_balance=%s",
        user.id,
        amount,
        user.balance,
    )
    return user
