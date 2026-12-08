from fastapi import APIRouter

from app.api.routes import appointments, auth, clients, pets, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(clients.router)
api_router.include_router(pets.router)
api_router.include_router(appointments.router)
