from fastapi import FastAPI

from routers.admin import admin_router
from routers.auth import auth_router
from routers.short_url import short_router

app = FastAPI()

from models.models import Base
from database.database import engine


Base.metadata.create_all(bind=engine)

'''

main.py starts
      │
      ▼
import models.models
      │
      ▼
User class created
Resume class created
ResumeAnalysis class created
      │
      ▼
All models registered in Base.metadata
      │
      ▼
create_all()
      │
      ▼
Create:
    users
    resumes
    resume_analyses

'''

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(short_router)