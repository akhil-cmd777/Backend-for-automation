from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from services.auth_service import AuthService

router = APIRouter()

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest):
    auth = AuthService()
    if not auth.authenticate_admin(request.username, request.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = auth.create_access_token(request.username)
    return {"access_token": token, "token_type": "bearer"}
