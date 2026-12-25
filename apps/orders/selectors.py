from apps.products.models import Product


def get_product_for_update(product_id: int) -> Product:
    return Product.objects.select_for_update().get(pk=product_id)
