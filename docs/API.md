# AgriMove AI API

All state-changing endpoints accept JSON and return JSON. Browser sessions are
created through `/auth/login`; API clients can reuse the session cookie.

## Authentication

- `POST /auth/register` - register a user with `phone`, `password`, `role`, and
  role profile fields.
- `POST /auth/login` - login with `phone` and `password`.
- `POST /auth/logout` - logout active session.
- `POST /auth/reset-password` - send or simulate an SMS reset code.

## Core APIs

- `GET /api/requests` - list transport requests visible to the user.
- `POST /api/requests` - farmer creates a transport request.
- `POST /api/requests/<id>/accept` - driver accepts a pending request.
- `PUT /api/requests/<id>/status` - driver updates status to `In Transit` or
  `Delivered`.
- `GET /api/prices` - public market prices, optional `crop_name` and `region`.
- `GET|POST /api/buyer-offers` - list offers or create one as a buyer.
- `POST /api/payment/initiate` - buyer initiates simulated escrow.
- `POST /api/payment/confirm` - farmer releases simulated escrow.
- `GET|POST /api/storage` - list facilities or create one as storage manager.
- `POST /api/storage/<id>/book` - farmer books storage.
- `GET|POST /api/admin/users` - admin user management.
- `GET|POST /api/admin/prices` - admin market price management.
- `GET /api/analytics` - admin analytics metrics.
