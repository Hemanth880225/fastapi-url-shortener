import datetime
from sqlalchemy.orm import relationship
from database.database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, DateTime
# from sqlalchemy import Enum


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(50), unique=True, nullable=False)
    username = Column(String(100), nullable=False, unique=True)
    hashed_password = Column(String(300), nullable=False)
    role = Column(String, default="user")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    urls = relationship("ShortURL", back_populates="owner")
    is_active = Column(Boolean, default=True)


class ShortURL(Base):
    __tablename__ = "short_urls"
    id = Column(Integer, primary_key=True, index=True)
    original_url = Column(Text, nullable=False)
    short_code = Column(String, unique=True,nullable=False)
    click_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    owner_id = Column(Integer, ForeignKey('users.id'))
    owner = relationship("User", back_populates="urls")
