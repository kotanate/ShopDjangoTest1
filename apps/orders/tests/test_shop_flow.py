from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.cart.services import add_to_cart
from apps.orders.services import (
    EmptyCartError,
    InsufficientBalanceError,
    InsufficientStockError,
    create_order_from_cart,
)
from apps.products.models import Category, Product

pytestmark = pytest.mark.django_db
User = get_user_model()


@pytest.fixture
def user():
    return User.objects.create_user(
        username="user1",
        password="Str0ng!Passw0rd",
        balance=Decimal("10000.00"),
    )


@pytest.fixture
def admin():
    return User.objects.create_user(
        username="admin1",
        password="Str0ng!Passw0rd",
        is_staff=True,
    )


@pytest.fixture
def product():
    category = Category.objects.create(name="Tech", slug="tech")
    return Product.objects.create(
        category=category,
        name="Phone",
        price=Decimal("500.00"),
        stock=5,
    )


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(user):
    client = APIClient()
    token = str(RefreshToken.for_user(user).access_token)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


@pytest.fixture
def admin_client(admin):
    client = APIClient()
    token = str(RefreshToken.for_user(admin).access_token)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


# --- Сервисные тесты ---


def test_create_order_from_cart_success(user, product):
    add_to_cart(user=user, product_id=product.id, quantity=2)
    order = create_order_from_cart(user=user)

    user.refresh_from_db()
    product.refresh_from_db()

    assert order.items.count() == 1
    assert user.balance == Decimal("9000.00")
    assert product.stock == 3
    assert user.cart.items.count() == 0


def test_create_order_empty_cart(user):
    with pytest.raises(EmptyCartError):
        create_order_from_cart(user=user)


def test_create_order_insufficient_balance(user, product):
    user.balance = Decimal("100.00")
    user.save()
    add_to_cart(user=user, product_id=product.id, quantity=1)

    with pytest.raises(InsufficientBalanceError):
        create_order_from_cart(user=user)

    user.refresh_from_db()
    product.refresh_from_db()
    assert user.balance == Decimal("100.00")
    assert product.stock == 5
    assert user.cart.items.count() == 1


def test_create_order_insufficient_stock(user, product):
    add_to_cart(user=user, product_id=product.id, quantity=2)
    product.stock = 1
    product.save()

    with pytest.raises(InsufficientStockError):
        create_order_from_cart(user=user)

    user.refresh_from_db()
    assert user.balance == Decimal("10000.00")


# --- API-тесты ---


def test_product_create_forbidden_for_regular_user(auth_client, product):
    resp = auth_client.post(
        "/api/products/",
        {
            "name": "New",
            "price": "100.00",
            "stock": 1,
            "category_id": product.category_id,
        },
        format="json",
    )
    assert resp.status_code == 403


def test_product_create_allowed_for_admin(admin_client, product):
    resp = admin_client.post(
        "/api/products/",
        {
            "name": "Admin Phone",
            "price": "100.00",
            "stock": 1,
            "category_id": product.category_id,
        },
        format="json",
    )
    assert resp.status_code == 201


def test_cart_and_order_api_flow(auth_client, product):
    add = auth_client.post(
        "/api/cart/items/",
        {"product_id": product.id, "quantity": 1},
        format="json",
    )
    assert add.status_code == 201

    order = auth_client.post("/api/orders/", {}, format="json")
    assert order.status_code == 201

    cart = auth_client.get("/api/cart/")
    assert cart.status_code == 200
    assert cart.json()["items"] == []
