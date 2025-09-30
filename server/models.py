from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Any

# Pydantic модели для API
class PasswordEntryCreate(BaseModel):
    title: str
    data: dict
    tags: Optional[str] = None

class PasswordEntryResponse(BaseModel):
    id: int
    title: str
    data: dict
    tags: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class PasswordEntryUpdate(BaseModel):
    title: Optional[str] = None
    data: Optional[dict] = None
    tags: Optional[str] = None

class DecryptRequest(BaseModel):
    master_password: str

class EncryptDecryptResponse(BaseModel):
    success: bool
    data: Optional[Any] = None
    message: Optional[str] = None
    error: Optional[str] = None