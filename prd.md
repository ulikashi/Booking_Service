PROJECT 3 — Booking Service

1. Overview

Сервис бронирования переговорных комнат / ресурсов.

2. Tech Stack
	•	Python 3.10+
	•	FastAPI (async)
	•	PostgreSQL
	•	SQLAlchemy async
	•	Redis
	•	WebSocket

3. Functional Requirements
	•	Пользователи
	•	Ресурсы для бронирования
	•	Проверка пересечений дат
	•	Статусы бронирований
	•	Уведомления

4. Database Schema

CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255)
);

CREATE TABLE rooms (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    capacity INT
);

CREATE TABLE bookings (
    id UUID PRIMARY KEY,
    room_id UUID REFERENCES rooms(id),
    user_id UUID REFERENCES users(id),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT now()
);

CREATE INDEX idx_booking_time ON bookings (room_id, start_time, end_time);
