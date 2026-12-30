from fastapi import APIRouter, FastAPI
from starlette.middleware.trustedhost import TrustedHostMiddleware

LOCAL_HOSTS = ["127.0.0.1", "localhost"]


def create_app() -> FastAPI:
    app = FastAPI(title="Photo Manager", docs_url=None, redoc_url=None)
    # Rejects foreign Host headers, which guards against DNS rebinding.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=LOCAL_HOSTS)

    router = APIRouter(prefix="/api")

    @router.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(router)
    return app
