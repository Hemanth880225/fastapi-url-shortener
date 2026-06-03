from typing import Annotated
from fastapi.routing import APIRouter
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from  models.models import User
from database.database import get_db
from schemas.schemas import UserCreate, UserResponse, UserLogin, Token

auth_router = APIRouter(prefix="/auth",tags=["auth"])

SECRET_KEY = 'c277faeb70979d3cbe7d27bde2bda9e29e1d10a45392dda450c636278ea5444f'
ALGORITHM = 'HS256'

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token')


db_dependency = Annotated[Session,Depends(get_db)]
token_dependency = Annotated[str, Depends(oauth2_bearer)]




def create_access_token(username:str, user_id: int, role:str,  expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id,'role': role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY ,algorithm=ALGORITHM)



@auth_router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate, db:db_dependency):
    existing_user = db.query(User).filter(
        User.username == user.username
    ).first()
    existing_email = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='user already exists, Try taking another username')
    if existing_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='email already exists, Try with another email')

    if user.password != user.confirm_password:
        raise HTTPException(status_code=400,detail="Passwords do not match")

    new_user = User(
        username = user.username,
        email = user.email,
        hashed_password = bcrypt_context.hash(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@auth_router.post("/token", response_model=Token, status_code=status.HTTP_200_OK)
async def login(user: Annotated[OAuth2PasswordRequestForm, Depends()], db:db_dependency):
    existing_user = db.query(User).filter(
        User.username == user.username
    ).first()

    if existing_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid username or password')

    if not bcrypt_context.verify(user.password, existing_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid username or password')

    token = create_access_token(username=existing_user.username,user_id=existing_user.id,role=existing_user.role,expires_delta=timedelta(minutes=60))

    return {"access_token": token, "token_type": "bearer"}



async def get_current_user(token: token_dependency):
    try:
        payload = jwt.decode(token,SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get('sub')
        user_id: int = payload.get('id')
        user_role: str = payload.get('role')

        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')

        return {'username': username, 'user_id': user_id, 'user_role': user_role}

    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')




def admin_required(current_user = Depends(get_current_user)):

    if current_user['user_role'] != 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not authorized')

    return current_user

def is_admin(current_user):
    return current_user['user_role'] == 'admin'




@auth_router.get("/me")
async def get_me(db:db_dependency, current_user = Depends(get_current_user)):
     user = db.query(User).filter(
         User.id == current_user['user_id']
     ).first()

     if not user:
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')

     return user
