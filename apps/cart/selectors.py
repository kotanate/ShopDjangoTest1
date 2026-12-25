from apps.cart.models import Cart
from apps.products.models import Product


def get_cart_for_update(user_id: int) -> Cart:
    return Cart.objects.select_for_update().get(user_id=user_id)


def get_product_for_update(product_id: int) -> Product:
    return Product.objects.select_for_update().get(pk=product_id)
