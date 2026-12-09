import importlib.metadata
from fastapi import FastAPI
from pydantic import BaseModel

from orders.api import router
from orders.config import settings
from orders.db import Base, engine

app = FastAPI(
    title="Сервис заказов",
    description="Заготовка.",
    version="0.1.0",
)

Base.metadata.create_all(bind=engine)


class HealthRead(BaseModel):
    status: str
    service: str
    version: str


@app.get("/health", response_model=HealthRead, tags=["Служебное"], summary="Жив ли сервис")
def health() -> HealthRead:
    # Получаем версию из метаданных установленного пакета
    app_version = importlib.metadata.version("orders")
    return HealthRead(status="ok", service=settings.service_name, version=app_version)


app.include_router(router)