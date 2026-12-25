from django.urls import path

from apps.users.views import ProfileView, RegisterView, TopUpBalanceView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("profile/topup/", TopUpBalanceView.as_view(), name="profile-topup"),
]
