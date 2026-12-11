# Deployment & Runtime Guide

## 1. Environment Configuration

Copy `.env.example` to `.env` and replace all placeholder secrets before running in any shared or production environment:

- `DATABASE_URL` — PostgreSQL 16 connection string (`postgresql+psycopg://...`)
- `SECRET_KEY` — high-entropy random secret (`>= 32` characters) for HS256 JWT signing
- `ACCESS_TOKEN_EXPIRE_MINUTES` — token lifetime (default `60`)
- `CORS_ORIGINS` — comma-separated list of allowed frontend origins
- `ADMIN_NAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` — used solely by `python -m app.cli seed-admin`

Never commit `.env` or real credentials to Git.

---

## 2. Full-Stack Docker Compose Run

```bash
docker compose up --build -d
```

Services started:
- `db` (`postgres:16-alpine`) on port `5432`
- `backend` (FastAPI + Alembic `upgrade head`) on port `8000`
- `frontend` (Nginx serving built SPA and proxying `/api/*` to `backend:8000`) on port `3000`

Bootstrap admin & demo data inside the running `backend` container:
```bash
docker compose exec backend python -m app.cli seed-admin
docker compose exec backend python -m app.cli seed-demo
```

---

## 3. Production Hardening Checklist
- Rotate `SECRET_KEY` to a cryptographically random 256-bit value.
- Terminate TLS at a reverse proxy or managed load balancer (HTTPS).
- Restrict `CORS_ORIGINS` to the deployed frontend domain only.
- Use managed PostgreSQL backups and automated Alembic migration steps on deploy.
