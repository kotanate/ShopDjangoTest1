# Shop API — REST API интернет-магазина

Backend интернет-магазина исключительно на REST API: пользователи и баланс, каталог товаров, корзина, оформление заказов с проверкой остатков и баланса, уведомления.

## Стек
- Python 3.11+
- Django 4+
- Django REST Framework
- PostgreSQL
- JWT (`djangorestframework-simplejwt`)
- Документация: `drf-spectacular` (Swagger UI / ReDoc)
- Контейнеризация: Docker + Docker Compose (Gunicorn)
- Тесты: pytest + pytest-django

## Структура
- `config/` — настройки (`base.py`, `local.py`, `production.py`, `test.py`), корневые URL
- `apps/users/` — регистрация, JWT, профиль, баланс и пополнение
- `apps/products/` — категории и товары (CRUD только для `is_staff`)
- `apps/cart/` — корзина (добавление, изменение количества, удаление, просмотр)
- `apps/orders/` — заказ из корзины, сервисный слой, уведомления (лог + email)
- `apps/core/` — общие permission-классы (`IsAdminOrReadOnly`)

## Запуск через Docker Compose
В корне проекта уже лежит `.env` с dev-значениями.

```bash
docker compose up --build -d