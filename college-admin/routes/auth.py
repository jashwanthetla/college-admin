import os
import secrets

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["auth"])
tokens: set[str] = set()


class Login(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(data: Login):
    # Demo credentials; override with environment variables
    if (data.username, data.password) != (os.getenv("ADMIN_USER", "admin"), os.getenv("ADMIN_PASSWORD", "admin123")):
        raise HTTPException(401, "Invalid username or password")
    token = secrets.token_hex(16)
    tokens.add(token)
    return {"token": token}


def require_login(authorization: str = Header("")):
    if authorization.removeprefix("Bearer ") not in tokens:
        raise HTTPException(401, "Login required")
