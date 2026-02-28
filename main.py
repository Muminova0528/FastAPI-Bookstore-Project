from fastapi import FastAPI

from database import Base, engine
import models  # noqa: F401

from routers.books import router as books_router
from routers.categories import router as categories_router
from routers.users import router as users_router
from routers.orders import router as orders_router


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bookstore API")

app.include_router(books_router)
app.include_router(categories_router)
app.include_router(users_router)
app.include_router(orders_router)

@app.get("/")
def health():
    return {"status": "ok", "message": "Bookstore API ishlayapti"}