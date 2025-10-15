from pydantic import BaseModel, EmailStr, Field
from typing import Optional

# Pydantic v2: usar model_config com from_attributes=True para ORM
class UsuarioBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    email: EmailStr

class UsuarioCreate(UsuarioBase):
    pass

class UsuarioUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=120)
    email: Optional[EmailStr] = None

class UsuarioOut(UsuarioBase):
    id: int

    model_config = {
        "from_attributes": True
    }
