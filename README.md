# Enterprise RBAC System

A complete, production-grade **Authentication and Role-Based Access Control** system built with Django REST Framework and Next.js 14.

---

## Architecture

```
rbac-enterprise/
├── apps/
│   ├── authentication/     # JWT auth, password reset, email verification
│   ├── users/              # Custom user model, user CRUD
│   ├── roles/              # Role model, UserRole junction, RolePermission junction
│   ├── permissions_module/ # Permission model (module + action)
│   └── modules/            # Module model (sidebar navigation units)
├── config/                 # Django settings, root URLs
├── frontend/               # Next.js 14 (App Router) frontend
│   ├── app/
│   │   ├── (auth)/         # Login, Register, Forgot/Reset password
│   │   └── (dashboard)/    # Protected dashboard pages
│   ├── components/layout/  # Sidebar, Header
│   ├── hooks/              # useAuth, usePermission
│   ├── store/              # Zustand auth store
│   └── types/              # TypeScript interfaces
└── manage.py
```

---

## Default Roles & Permissions

| Role        | Permissions |
|-------------|-------------|
| Super Admin | All (wildcard `*`) |
| Admin       | User/Role/Permission management + Reports + Settings |
| Manager     | Team + Reports + read-only Users/Products/Orders |
| Employee    | Dashboard + Products (view/create/edit) + Orders (view/create) |
| Customer    | Dashboard + Products (view) + Orders (view/create/cancel) |

---

## Quick Start

### Backend

```bash
# 1. Create virtual environment (recommended)
python3 -m venv venv && source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env .env          # Edit .env as needed

# 4. Run migrations
python3 manage.py migrate

# 5. Seed initial data (roles, modules, permissions, super admin)
python3 manage.py seed_data
#   Default super admin: admin@rbac-enterprise.com / Admin@12345

# 6. Start the server
python3 manage.py runserver
```

Backend runs at **http://localhost:8000**

### API Documentation

| URL | Description |
|-----|-------------|
| http://localhost:8000/api/docs/ | Swagger UI |
| http://localhost:8000/api/redoc/ | ReDoc |
| http://localhost:8000/admin/ | Django Admin |

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at **http://localhost:3000**

---

## API Endpoints

### Authentication (`/api/v1/auth/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register/` | Register a new user |
| POST | `/login/` | Login, returns JWT tokens |
| POST | `/logout/` | Blacklist refresh token |
| POST | `/token/refresh/` | Rotate access + refresh tokens |
| POST | `/change-password/` | Change password (authenticated) |
| POST | `/forgot-password/` | Send reset email |
| POST | `/reset-password/` | Reset with token |
| POST | `/verify-email/` | Verify email address |
| GET  | `/me/` | Current user profile + permissions |

### Users (`/api/v1/users/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List users (paginated, searchable) |
| POST | `/` | Create user |
| GET | `/{id}/` | Get user detail |
| PUT/PATCH | `/{id}/` | Update user |
| DELETE | `/{id}/` | Delete user |
| POST | `/{id}/activate/` | Activate user |
| POST | `/{id}/deactivate/` | Deactivate user |
| POST | `/{id}/assign-roles/` | Assign roles to user |
| DELETE | `/{id}/remove-role/{role_id}/` | Remove role from user |
| GET | `/{id}/permissions/` | List user's effective permissions |

### Roles (`/api/v1/roles/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List roles |
| POST | `/` | Create role |
| GET | `/{id}/` | Role detail with permissions |
| PUT/PATCH | `/{id}/` | Update role |
| DELETE | `/{id}/` | Delete role (non-system only) |
| POST | `/{id}/assign-permissions/` | Assign permissions to role |
| DELETE | `/{id}/remove-permission/{perm_id}/` | Remove permission |
| POST | `/{id}/toggle-status/` | Toggle active/inactive |

### Permissions (`/api/v1/permissions/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List all permissions |
| GET | `/by-module/` | Permissions grouped by module |
| POST | `/` | Create permission |
| DELETE | `/{id}/` | Delete permission |

### Modules (`/api/v1/modules/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List modules (filtered by user access) |
| POST | `/` | Create module |
| GET | `/{id}/` | Module detail |
| DELETE | `/{id}/` | Delete module |

---

## Security Features

- **Password hashing** via Django's PBKDF2 with SHA-256
- **JWT access tokens** (60 min) + **refresh tokens** (7 days)
- **Token blacklisting** on logout (simplejwt token_blacklist)
- **Automatic token rotation** on refresh
- **Privilege escalation prevention**: non-superusers cannot assign Super Admin role
- **System role protection**: built-in roles cannot be deleted or modified
- **Account status checks**: inactive/suspended users are rejected at login
- **Reusable permission classes**: `HasPermission`, `HasRole`, `IsSuperAdmin`
- **Backend-enforced authorization**: every API endpoint validates permissions server-side

---

## Database Schema

```
users           — Custom user (email auth, UUID PK)
roles           — Named roles with system flag
permissions     — module + action pairs (e.g. user_management.create)
modules         — Navigation/feature modules
user_roles      — User ↔ Role junction (many-to-many)
role_permissions— Role ↔ Permission junction (many-to-many)
password_reset_tokens     — Single-use, time-limited
email_verification_tokens — Single-use, 24h expiry
token_blacklist_*         — simplejwt blacklisted tokens
```

---

## Adding a New Role

No code changes needed. Use the API or Admin UI:

```bash
POST /api/v1/roles/
{
  "name": "Finance Manager",
  "description": "Manages financial reports",
  "permission_ids": ["<uuid>", "<uuid>"]
}
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | — | Django secret key |
| `DEBUG` | `True` | Debug mode |
| `DATABASE_URL` | SQLite | Database URL |
| `JWT_ACCESS_TOKEN_LIFETIME_MINUTES` | `60` | Access token lifetime |
| `JWT_REFRESH_TOKEN_LIFETIME_DAYS` | `7` | Refresh token lifetime |
| `EMAIL_BACKEND` | console | Email backend |
| `FRONTEND_URL` | `http://localhost:3000` | Used in email links |

---

## Production Checklist

- [ ] Set `DEBUG=False`
- [ ] Use PostgreSQL (`psycopg2-binary` already installed)
- [ ] Set a strong `SECRET_KEY`
- [ ] Configure a real email backend (SMTP/SendGrid)
- [ ] Run behind gunicorn + nginx
- [ ] Enable HTTPS; set `SECURE_SSL_REDIRECT=True`
- [ ] Set `CORS_ALLOWED_ORIGINS` to your actual frontend domain
- [ ] Run `python3 manage.py collectstatic`
