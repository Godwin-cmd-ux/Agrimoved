# AgriMove AI API

All authenticated endpoints use the Flask session established by `POST /auth/login`. JSON requests should send `Content-Type: application/json`.

## Authentication
- `POST /auth/register` registers a user with `phone`, `password`, `role`, and role profile fields.
- `POST /auth/login` returns the role and dashboard redirect.
- `POST /auth/logout` invalidates the database-backed session.
- `POST /auth/reset-password` starts SMS reset; include `code` and `new_password` to complete it.

## Core APIs
- `GET /api/requests`, `POST /api/requests`
- `POST /api/requests/<id>/accept`, `PUT /api/requests/<id>/status`
- `GET /api/prices`
- `GET|POST /api/buyer-offers`, `POST /api/buyer-offers/<id>/accept`
- `POST /api/payment/initiate`, `POST /api/payment/confirm`
- `GET /api/storage`, `POST /api/storage/<id>/book`
- `GET|POST /api/admin/users`, `PUT|DELETE /api/admin/users/<id>`
- `GET|POST /api/admin/prices`, `PUT|DELETE /api/admin/prices/<id>`
- `GET /api/analytics`
- `POST /api/distance`
