# 0003: Project layout and local run

Date: 2026-12-30

**Decision:** `backend/` holds the Python package `photo_manager` with `domain`, `application`, `infrastructure` and `api` layers. `frontend/` holds the React app, built with Vite.

**Consequences**
- The back end listens on 127.0.0.1:8000 and accepts only local `Host` values.
- In development, Vite on 127.0.0.1:5173 proxies `/api` to it, so CORS stays off.
