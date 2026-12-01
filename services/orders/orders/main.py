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


@app.get("/health", response_model=HealthRead, tags=["Служебное"], summary="Жив ли сервис")
def health() -> HealthRead:
    return HealthRead(status="ok", service=settings.service_name)


app.include_router(router)
