# Login Mini Project — Flutter + Django + PostgreSQL

A full-stack login system with:
- Username/password login (validated against PostgreSQL via Django)
- Google Sign-In
- Navigation to a Home/Welcome screen after successful login

---

## 1. Project Structure

```
login_fullstack_project/
│
├── backend/                         # Django REST API
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example                 # copy to .env and fill in your values
│   │
│   ├── backend_project/             # Django project (settings, URLs)
│   │   ├── settings.py              # PostgreSQL + DRF + CORS config
│   │   ├── urls.py                  # root URL router
│   │   ├── wsgi.py
│   │   └── asgi.py
│   │
│   └── authentication/              # Django app: all login logic lives here
│       ├── models.py                # UserProfile (extends Django's built-in User)
│       ├── serializers.py           # input validation for each endpoint
│       ├── views.py                 # register / login / google-login / me / logout
│       ├── urls.py                  # /api/auth/... routes
│       ├── admin.py
│       └── migrations/
│
└── frontend/                        # Flutter app
    ├── pubspec.yaml                 # dependencies: http, google_sign_in, shared_preferences
    └── lib/
        ├── main.dart                 # app entry point, starts at LoginScreen
        ├── config/
        │   └── api_config.dart       # <-- set your backend URL here
        ├── models/
        │   └── user_model.dart       # AppUser model
        ├── services/
        │   └── auth_service.dart     # calls Django API + Google Sign-In SDK
        └── screens/
            ├── login_screen.dart     # Username/Password + Google login UI
            └── home_screen.dart      # Welcome screen after login
```

---

## 2. How It Works (Flow)

1. **Username/Password login**
   `LoginScreen` → `AuthService.loginWithPassword()` → `POST /api/auth/login/`
   → Django's `authenticate()` checks the username + hashed password stored in
   **PostgreSQL** → returns `{success, token, user}` or `{success: false, message}`.
   On success, Flutter saves the token and navigates to `HomeScreen`
   (`Navigator.pushReplacement`). On failure, the error message is shown on screen.

2. **Google login**
   `LoginScreen` → `AuthService.loginWithGoogle()` → the `google_sign_in` package
   opens the native Google sign-in flow → Flutter sends the resulting **ID token**
   to `POST /api/auth/google-login/` → Django verifies the token with Google's
   servers, creates/finds the matching user, and returns a token just like the
   password flow. Flutter then navigates to `HomeScreen`.

3. Both flows store an auth token locally with `shared_preferences` and end at
   the same `HomeScreen`, which shows a logout button.

---

## 3. Backend Setup (Django + PostgreSQL)

### 3.1 Create the PostgreSQL database

```bash
# Open the psql shell (or use pgAdmin)
psql -U postgres

CREATE DATABASE login_app_db;
\q
```

### 3.2 Set up the Python environment

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3.3 Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:
```
SECRET_KEY=any-random-string
DEBUG=True
DB_NAME=login_app_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
GOOGLE_CLIENT_ID=your-google-web-client-id.apps.googleusercontent.com
```

### 3.4 Run migrations and start the server

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser     # optional, for /admin access

python manage.py runserver 0.0.0.0:8000
```

The API is now available at `http://localhost:8000/api/auth/`.

### 3.5 Create a test user

Easiest way — call the register endpoint once with curl or Postman:

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "test1234", "email": "test@example.com"}'
```

You can now log in from the Flutter app with `testuser` / `test1234`.

### 3.6 API Endpoints Summary

| Method | Endpoint                     | Purpose                              |
|--------|-------------------------------|---------------------------------------|
| POST   | `/api/auth/register/`         | Create a user (for testing)           |
| POST   | `/api/auth/login/`            | Username/password login               |
| POST   | `/api/auth/google-login/`     | Verify Google ID token & log in       |
| POST   | `/api/auth/logout/`           | Invalidate the auth token             |
| GET    | `/api/auth/me/`               | Get the logged-in user's info         |

**Login request/response example:**
```json
// Request
POST /api/auth/login/
{ "username": "testuser", "password": "test1234" }

// Success (200)
{ "success": true, "message": "Login successful.", "token": "...", "user": {"id": 1, "username": "testuser", "email": "test@example.com"} }

// Failure (401)
{ "success": false, "message": "Invalid username or password." }
```

---

## 4. Frontend Setup (Flutter)

### 4.1 Install dependencies

```bash
cd frontend
flutter pub get
```

### 4.2 Point the app at your backend

Edit `lib/config/api_config.dart`:
- Android emulator → keep `10.0.2.2` (it maps to your computer's localhost)
- iOS simulator → use `127.0.0.1`
- Physical device → use your computer's LAN IP (e.g. `192.168.1.10`), and make
  sure your phone and computer are on the same Wi-Fi network

### 4.3 Run the app

```bash
flutter run
```

---

## 5. Google Sign-In Setup

Google Sign-In requires a project in **Google Cloud Console**:

1. Go to [Google Cloud Console](https://console.cloud.google.com/) → create/select a project.
2. **APIs & Services → Credentials → Create Credentials → OAuth client ID**.
3. Create a **Web application** client ID — copy it. This is your `GOOGLE_CLIENT_ID`.
   - Put it in `backend/.env` as `GOOGLE_CLIENT_ID`.
   - Put it in `frontend/lib/services/auth_service.dart` as `googleWebClientId`
     (it's used as `serverClientId` so Android can return an ID token).
4. Create an **Android** OAuth client ID:
   - Package name: from `frontend/android/app/build.gradle` (`applicationId`).
   - SHA-1 fingerprint: get it with
     ```bash
     cd frontend/android
     ./gradlew signingReport
     ```
5. (iOS only) Create an **iOS** OAuth client ID and add the reversed client ID
   to `frontend/ios/Runner/Info.plist` as a URL scheme, per the
   [google_sign_in package docs](https://pub.dev/packages/google_sign_in).

> Note: You do **not** need a `google-services.json` file just to compile this
> project — it's only required to actually complete a real Google sign-in.
> The login screen and password-based login work without it.

---

## 6. Quick Checklist

- [ ] PostgreSQL running, `login_app_db` created
- [ ] `backend/.env` filled in
- [ ] `python manage.py migrate` run successfully
- [ ] Django server running on port 8000
- [ ] `flutter pub get` run in `frontend/`
- [ ] `api_config.dart` points to the right backend URL
- [ ] (Optional) Google OAuth client IDs configured for Google Sign-In

---

## 7. Tech Stack Summary

| Layer       | Technology                                  |
|-------------|-----------------------------------------------|
| Frontend    | Flutter (Dart), `http`, `google_sign_in`, `shared_preferences` |
| Backend     | Django, Django REST Framework, `django-cors-headers` |
| Database    | PostgreSQL                                   |
| Auth        | DRF Token Authentication + Google ID Token verification |
