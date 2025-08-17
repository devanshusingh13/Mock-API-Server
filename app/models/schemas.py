from pydantic import BaseModel, EmailStr
from typing import Dict, Optional, Any, Union, List
from enum import Enum
from uuid import UUID

class UserRole(str, Enum):
    admin = "admin"
    maintainer = "maintainer"
    reader = "reader"


class SignupRequest(BaseModel):
    mail: EmailStr
    password: str

class LoginRequest(BaseModel):
    mail: EmailStr
    password: str


class UserResponse(BaseModel):
    user_id: Optional[UUID] = None
    mail: EmailStr
    role: Optional[UserRole] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: Optional[UUID] = None
    mail: EmailStr

# Data Models
class RegisterRequest(BaseModel):
    project_name: str
    module_name: str
    user_id: Optional[UUID] = None
    role: Optional[UserRole] = None
    response_schema: Dict[str, Any]

RegisterInput = Union[RegisterRequest, List[RegisterRequest]]   

class MockRequest(BaseModel):
    project_name: str
    module_name: str

class MockCallBody(BaseModel):
    status_code: Optional[int] = 200
    input: Optional[Dict[str, Any]] = {} 

class SchemaGenerate(BaseModel):
    response: Dict[str, Any]    


#class UserCreate(BaseModel):
#    mail: str
#    password: str
#    user_role: UserRole