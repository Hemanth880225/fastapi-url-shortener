'''

   Client
      │
      ▼
     API
      │
      ▼
SQLAlchemy Models
      │
      ▼
   Database

'''

from datetime import  datetime
from pydantic import BaseModel  # imports the parent class used to define data schemas that validate, parse, and structure incoming and outgoing data in FastAPI.
from typing import Optional

class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    confirm_password: str

class UserResponse(BaseModel):
    id:int
    username: str
    email: str
    role: str




class Token(BaseModel):
    access_token: str
    token_type: str


class ShortURLCreate(BaseModel):
    original_url: str
    expires_at: Optional[datetime]


class ShortURLResponse(BaseModel):
     id: int
     original_url: str
     short_code: str
     click_count: int
     is_active: bool

class ShortURLUpdate(BaseModel):
    expires_at: Optional[datetime]

class URLAnalyticsResponse(BaseModel):
    short_code: str
    original_url: str
    click_count: int
    created_at: datetime
    expires_at: Optional[datetime]
    is_active: bool

    model_config = {
        'from_attributes': True
    }


class AdminStatsResponse(BaseModel):
    total_users : int
    total_urls : int
    active_urls : int
    inactive_urls : int
    total_clicks: int

class UserAdminresponse(BaseModel):
    id:int
    username: str
    email: str
    role: str

    model_config = {
        'from_attributes': True
    }


class TopUsersResponse(BaseModel):
    id: int
    username: str
    total_urls: int
















































































