from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from services.auth_service import AuthService
from services.client_service import ClientService

router = APIRouter()
security = HTTPBearer()

from pydantic import BaseModel, EmailStr, Field

class ClientCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    whatsapp_number: Optional[str] = None
    email_addresses: Optional[List[EmailStr]] = Field(default_factory=list)
    whatsapp_numbers: Optional[List[str]] = Field(default_factory=list)

class ClientResponse(BaseModel):
    id: str
    name: str
    email: Optional[EmailStr] = None
    whatsapp_number: Optional[str] = None
    email_addresses: Optional[List[EmailStr]] = Field(default_factory=list)
    whatsapp_numbers: Optional[List[str]] = Field(default_factory=list)
    created_at: str


def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    auth = AuthService()
    try:
        return auth.get_current_admin(credentials.credentials)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.post("/clients", response_model=ClientResponse)
def create_client(request: ClientCreate, admin: str = Depends(get_current_admin)):
    client_service = ClientService()
    client = client_service.create_client(request.model_dump())
    return client

@router.get("/clients", response_model=List[ClientResponse])
def list_clients(admin: str = Depends(get_current_admin)):
    client_service = ClientService()
    return client_service.list_clients()
