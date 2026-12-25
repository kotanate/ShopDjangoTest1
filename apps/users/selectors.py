from django.contrib.auth import get_user_model

User = get_user_model()


def get_user_for_update(user_id: int):
    return User.objects.select_for_update().get(pk=user_id)
