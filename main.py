from fastapi import FastAPI, APIRouter

from products.views import products_router
from users.views import users_router

app = FastAPI()

api_router = APIRouter(prefix="/api")
api_router.include_router(products_router)
api_router.include_router(users_router)
app.include_router(api_router)