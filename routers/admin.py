from typing import Annotated, List
from sqlalchemy import func, desc
from fastapi import Depends, HTTPException, APIRouter, status
# from sqlalchemy.sql.functions import count

from models.models import User, ShortURL
from sqlalchemy.orm import Session
from routers.auth import get_current_user, admin_required
from database.database import get_db
from schemas.schemas import AdminStatsResponse, UserAdminresponse, ShortURLResponse, UserResponse, TopUsersResponse

admin_router = APIRouter(prefix="/admin", tags=["admin"])

db_dependency = Annotated[Session, Depends(get_db)]



# @admin_router.get("/users", response_model=List[UserAdminresponse])
# async def get_admin_users(db:db_dependency, current_user = Depends(get_current_user)):
#     if current_user['user_role']!= 'admin':
#         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')
#
#     users = db.query(User).all()
#
#     return users

# @admin_router.get("/admin/users", response_model=List[UserAdminresponse])
# async def get_admin_users(db:db_dependency, current_user = Depends(admin_required)):
#
#     users = db.query(User).all()
#     return users
#



@admin_router.get("/users", response_model=List[UserAdminresponse])
async def get_admin_users(db:db_dependency, current_user = Depends(get_current_user),search:str | None = None, is_active: bool | None = None):
    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

    users = db.query(User)

    if search:
        users = users.filter(User.username.ilike(f"%{search}%"))

    if is_active is not None:
        users = users.filter(User.is_active == is_active)

    all_users = users.all()

    return all_users




@admin_router.get("/users/{user_id}", response_model=UserResponse)
async def get_admin_user(user_id : int, db:db_dependency, current_user = Depends(get_current_user)):
     if current_user['user_role']!= 'admin':
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

     user = db.query(User).filter(User.id == user_id).first()

     if not user:
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')

     return user



@admin_router.delete("/users/{user_id}")
async def delete_admin_user(user_id : int, db:db_dependency, current_user = Depends(get_current_user)):
    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

    if current_user["user_id"] == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Admin cannot permanently delete own account")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')

    if user.is_active == False:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='User is not active')
    user.is_active = False

    db.commit()
    db.refresh(user)

    return {"message": "User deactivated successfully"}



@admin_router.patch("/users/{user_id}/reactivate")
async def delete_admin_user(user_id : int, db:db_dependency, current_user = Depends(get_current_user)):
    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

    # if current_user["user_id"] == user_id:
    #     raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Admin cannot permanently delete own account")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')

    if user.is_active == True:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='User is already active')

    user.is_active = True

    db.commit()
    db.refresh(user)

    return {"message": "User reactivated Successfully"}




@admin_router.delete("/users/{user_id}/permanent")
async def permanent_delete_admin_user(user_id : int, db:db_dependency, current_user = Depends(get_current_user)):
    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

    if current_user["user_id"] == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Admin cannot permanently delete own account")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')


    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}



@admin_router.get("/urls", response_model=List[ShortURLResponse])
async def get_admin_urls(db:db_dependency, current_user = Depends(get_current_user), skip: int = 0, limit: int = 10):

     if current_user['user_role']!= 'admin':
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

     total_urls = (
         db.query(ShortURL)
         .offset(skip)
         .limit(limit)
         .all()
     )

     return total_urls



@admin_router.get('/urls/{short_code}', response_model=ShortURLResponse)
async def get_admin_url(short_code: str, db:db_dependency, current_user = Depends(get_current_user)):
    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

    url = db.query(ShortURL).filter(ShortURL.short_code == short_code).first()

    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Url not found')

    return url



@admin_router.delete("/urls/{short_code}")
async def delete_admin_url(short_code: str, db:db_dependency, current_user = Depends(get_current_user)):
    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

    url = db.query(ShortURL).filter(ShortURL.short_code == short_code).first()

    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Url not found')

    if url.is_active == False:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Url is already deleted')

    url.is_active = False

    db.commit()
    db.refresh(url)

    return {"message": "Url deleted successfully"}



@admin_router.patch("/urls/{short_code}/reactivate")
async def reactive_admin_url(short_code: str, db:db_dependency, current_user = Depends(get_current_user)):
    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

    url = db.query(ShortURL).filter(ShortURL.short_code == short_code).first()

    if not url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Url not found')

    if url.is_active == True:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Url is already active')

    url.is_active = True

    db.commit()
    db.refresh(url)

    return {"message": "Url reactivate successfully"}



@admin_router.get("/top-urls", response_model=List[ShortURLResponse])
async def get_top_urls(db:db_dependency, current_user = Depends(get_current_user),skip: int = 0, limit: int = 10):
     if current_user['user_role']!= 'admin':
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail='Not Authorized for the information')

     total_urls = (
         db.query(ShortURL).order_by(desc(ShortURL.click_count)).offset(skip).limit(limit).all()
     )

     return total_urls



@admin_router.get("/top-users", response_model=List[TopUsersResponse])
async def get_top_users(db:db_dependency,current_user = Depends(get_current_user), skip: int = 0, limit: int = 10):
    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Not Authorized for the information')

    total_users = (
        db.query( User.id,User.username, func.count(ShortURL.id).label("total_urls"))
    .join(ShortURL, User.id == ShortURL.owner_id).group_by(User.id, User.username)
    .order_by(func.count(ShortURL.id).desc()).offset(skip).limit(limit).all()
    )

    return total_users





@admin_router.get('/stats', response_model=AdminStatsResponse)
async def admin_stats(db: db_dependency, current_user = Depends(get_current_user)):

    if current_user['user_role']!= 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail='Not Authorized for the information')

    total_users = db.query(User).count()
    total_urls = db.query(ShortURL).count()
    active_urls = db.query(ShortURL).filter(ShortURL.is_active == True).count()
    inactive_urls = db.query(ShortURL).filter(ShortURL.is_active == False).count()
    total_clicks = (
        db.query(func.sum(ShortURL.click_count)).scalar()
    ) or 0

    return {
        'total_users': total_users,
        'total_urls': total_urls,
        'active_urls': active_urls,
        'inactive_urls': inactive_urls,
        'total_clicks': total_clicks
    }





