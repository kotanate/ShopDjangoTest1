from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.orders.models import Order
from apps.orders.serializers import OrderSerializer
from apps.orders.services import (
    EmptyCartError,
    InsufficientBalanceError,
    InsufficientStockError,
    create_order_from_cart,
)


class OrderViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Order.objects.none()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not self.request.user.is_authenticated:
            return Order.objects.none()
        return Order.objects.filter(user=self.request.user).prefetch_related("items__product")

    @extend_schema(request=None, responses={201: OrderSerializer})
    def create(self, request, *args, **kwargs):
        try:
            order = create_order_from_cart(user=request.user)
        except (EmptyCartError, InsufficientStockError, InsufficientBalanceError) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        output = OrderSerializer(order)
        return Response(output.data, status=status.HTTP_201_CREATED)
