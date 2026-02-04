# Booking Service

Сервис бронирования переговорных комнат с JWT-аутентификацией, проверкой пересечений, статусами бронирований и WebSocket-уведомлениями.

## Возможности
- Регистрация и логин с JWT
- Управление комнатами
- Создание бронирований с запретом пересечений
- Статусы бронирований: `pending`, `approved`, `canceled`
- WebSocket-события о создании и изменении брони

## Стек
- Python 3.10+
- FastAPI (async)
- PostgreSQL
- SQLAlchemy async
- Redis (pub/sub)
- Alembic

## Быстрый старт

1. Установить зависимости

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Поднять PostgreSQL и Redis

```bash
docker-compose up -d
```

3. Создать `.env`

```bash
cp .env.example .env
```

4. Создать миграцию и применить ее

```bash
alembic revision --autogenerate -m "init"
alembic upgrade head
```

5. Запустить приложение

```bash
uvicorn app.main:app --reload
```

Проверка: `GET /health` должен вернуть `{"status": "ok"}`.

## API (основные маршруты)

### Auth
- `POST /auth/register`
- `POST /auth/login`

### Users
- `GET /users/me`

### Rooms
- `POST /rooms`
- `GET /rooms`
- `GET /rooms/{room_id}`

### Bookings
- `POST /bookings`
- `GET /bookings`
- `GET /bookings/{booking_id}`
- `PATCH /bookings/{booking_id}/status`

### WebSocket
- `WS /ws/bookings`

## Логика бронирований
- Пересечения запрещены для активных броней (`status != canceled`).
- Время принимается в ISO-8601 с таймзоной и сохраняется в UTC.
- При создании брони статус по умолчанию — `pending`.

## Тесты

```bash
pytest
```

## Примеры WebSocket событий

```json
{
  "type": "booking_created",
  "booking_id": "...",
  "room_id": "...",
  "user_id": "...",
  "start_time": "...",
  "end_time": "...",
  "status": "pending",
  "created_at": "..."
}
```

## Структура проекта

```
app/
  api/
  core/
  models/
  schemas/
  services/
  utils/
  main.py
migrations/
requirements.txt
```

## Лицензия
MIT (при необходимости можно добавить LICENSE).
