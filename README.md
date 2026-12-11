# Videoflix Backend

REST API for a video streaming platform with user accounts and HLS streaming.

## Features

- Registration with email activation
- Login, logout and token refresh with JWT in HttpOnly cookies
- Password reset by email
- Automatic HLS conversion (480p, 720p, 1080p) and thumbnail creation
- Background jobs with Django RQ, Redis cache, PostgreSQL

## Tech Stack

Django, Django REST Framework, SimpleJWT, PostgreSQL, Redis, Django RQ, FFmpeg, Docker

## Requirements

- Docker Desktop
- Git

## Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/AnthonyPizzuti/videoflix-backend.git
   cd videoflix-backend
   ```
2. Create your environment file:
   ```bash
   cp .env.template .env
   ```
3. Edit `.env`: set a secret key, database credentials and your SMTP data.
4. Build and start the containers:
   ```bash
   docker compose up --build
   ```
5. Open the admin at `http://127.0.0.1:8000/admin/` with the superuser from `.env`.

## Environment Variables

| Variable                        | Description                                                             |
| ------------------------------- | ----------------------------------------------------------------------- |
| `DJANGO_SUPERUSER_*`            | Admin account created on startup                                        |
| `SECRET_KEY`                    | Django secret key                                                       |
| `ALLOWED_HOSTS`                 | Allowed host names                                                      |
| `CSRF_TRUSTED_ORIGINS`          | Allowed frontend origins (also used for CORS)                           |
| `DB_*`                          | PostgreSQL connection                                                   |
| `REDIS_*`                       | Redis connection                                                        |
| `EMAIL_*`, `DEFAULT_FROM_EMAIL` | SMTP settings                                                           |
| `FRONTEND_URL`                  | Optional. Base URL for links in emails, default `http://127.0.0.1:5500` |

## API Endpoints

| Method | Endpoint                                        | Description                             |
| ------ | ----------------------------------------------- | --------------------------------------- |
| POST   | `/api/register/`                                | Register a user                         |
| GET    | `/api/activate/<uidb64>/<token>/`               | Activate an account                     |
| POST   | `/api/login/`                                   | Log in and set cookies                  |
| POST   | `/api/logout/`                                  | Log out and blacklist the refresh token |
| POST   | `/api/token/refresh/`                           | Get a new access token                  |
| POST   | `/api/password_reset/`                          | Request a password reset email          |
| POST   | `/api/password_confirm/<uidb64>/<token>/`       | Set a new password                      |
| GET    | `/api/video/`                                   | List all videos                         |
| GET    | `/api/video/<movie_id>/<resolution>/index.m3u8` | HLS playlist                            |
| GET    | `/api/video/<movie_id>/<resolution>/<segment>/` | HLS segment                             |

Video endpoints require authentication.

## Adding Videos

Upload a video in the admin. The worker converts it in the background.

## Frontend

Serve the Videoflix frontend at `http://127.0.0.1:5500`, for example with VS Code Live Server.
