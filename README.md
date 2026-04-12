# FastAPI Authentication System

A simple FastAPI project that provides:
- User registration and login with JWT authentication
- Admin-only and self-service user management
- Basic user statistics endpoints

## Tech Stack
- FastAPI
- SQLAlchemy
- Pydantic
- JWT (`python-jose`)
- Password hashing (`passlib[bcrypt]`)
- SQLite by default

## Project Structure

```text
.
├── api_test.ps1
├── requirements.txt
└── app
    ├── main.py
    ├── database.py
    ├── core
    │   ├── dependencies.py
    │   └── security.py
    ├── models
    │   └── user.py
    ├── routes
    │   ├── auth.py
    │   ├── users.py
    │   └── stats.py
    └── schemas
        └── user.py
```

## Installation

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

The app supports these optional environment variables:
- `DATABASE_URL` (default: `sqlite:///./app.db`)
- `SECRET_KEY` (default: `change-me-in-production`)
- `ACCESS_TOKEN_EXPIRE_MINUTES` (default: `60`)

Example (PowerShell):

```powershell
$env:SECRET_KEY="your-strong-secret"
$env:ACCESS_TOKEN_EXPIRE_MINUTES="60"
```

## Run

```bash
uvicorn app.main:app --reload
```

Open API docs at:
- `http://127.0.0.1:8000/docs`

## API Endpoints

### Health
- `GET /` - Returns API status message

### Auth
- `POST /register` - Register a new user
- `POST /login` - Login and receive bearer token

### Users
- `GET /users` - List all users (admin only)
- `PUT /users/{user_id}` - Update a user (admin or same user)
- `DELETE /users/{user_id}` - Delete a user (admin or same user)

### Stats
- `GET /stats/count` - Total users count
- `GET /stats/average-age` - Average user age
- `GET /stats/top-cities` - Top 5 cities by user count

## Notes
- Database tables are created automatically on startup.
- `bcrypt==4.0.1` is pinned for compatibility with current auth stack.
