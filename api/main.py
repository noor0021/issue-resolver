from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from api.routes import router
from db.session import init_db

app = FastAPI(title="Issue Resolver")
app.include_router(router)


@app.on_event("startup")
def _startup():
    init_db()


WEB = Path(__file__).parent.parent / "web"
if WEB.exists():
    app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
