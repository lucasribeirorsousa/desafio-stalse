from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import settings 

cors_config = {
    "middleware_class": CORSMiddleware,
    "allow_origins": settings.allowed_origins,
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"],
}