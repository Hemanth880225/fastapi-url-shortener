import random, string
from datetime import datetime, timezone
from typing import Annotated, List
from models.models import ShortURL
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from routers.auth import get_current_user, admin_required
from schemas.schemas import ShortURLCreate, ShortURLResponse, ShortURLUpdate, URLAnalyticsResponse, AdminStatsResponse
from fastapi.responses import RedirectResponse


short_router = APIRouter( prefix="/shortenurl",tags=["shortenurl"])


db_dependency = Annotated[Session, Depends(get_db)]


def generate_short_code():
     characters = string.ascii_letters + string.digits
     short_code = ''.join(random.choices(characters, k=6))
     return short_code


@short_router.post("/urls/shorten", response_model=ShortURLResponse)
async def shorten_url(short_url: ShortURLCreate, db: db_dependency, current_user = Depends(get_current_user)):
    short_code = generate_short_code()
    exist_code = db.query(ShortURL).filter(ShortURL.short_code == short_code).first()
    while exist_code:
        short_code = generate_short_code()

        exist_code = db.query(ShortURL).filter(
            ShortURL.short_code == short_code
        ).first()

        if not exist_code:
            break

    new_url = ShortURL(original_url=short_url.original_url,
                       short_code= short_code,
                       owner_id= current_user["user_id"],
                       expires_at=short_url.expires_at)


    db.add(new_url)
    db.commit()
    db.refresh(new_url)

    return new_url

@short_router.get("/{short_code}")
async def get_short_code(short_code: str, db: db_dependency):
     find_code = db.query(ShortURL).filter(ShortURL.short_code == short_code).first()
     current_time = datetime.now(timezone.utc)
     if not find_code:
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="The short code does not exist")

     if not find_code.is_active:
         raise HTTPException(status_code=status.HTTP_410_GONE,detail="Inactive url")

     if find_code.expires_at is not None and current_time >= find_code.expires_at:
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="The current time has expired")

     find_code.click_count += 1

     db.commit()
     db.refresh(find_code)

     return RedirectResponse(url=find_code.original_url, status_code=307)



@short_router.get("/urls/my-urls", response_model=List[ShortURLResponse])
async def get_my_urls(db: db_dependency, current_user = Depends(get_current_user)):

    all_urls = db.query(ShortURL).filter(ShortURL.owner_id == current_user['user_id']).all()

    # if not all_urls:
    #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="no urls found")

    return all_urls

@short_router.delete("/{short_code}")
async def delete_my_url(db: db_dependency, short_code: str, current_user = Depends(get_current_user)):
    remove_code = (db.query(ShortURL).filter(ShortURL.short_code == short_code)
                   .filter(ShortURL.owner_id == current_user['user_id']).first())
    if not remove_code:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="The short code does not exist")

    if not remove_code.is_active:
        raise HTTPException(status_code=status.HTTP_410_GONE,detail="Inactive url")


    remove_code.is_active = False
    db.commit()
    db.refresh(remove_code)

@short_router.patch('/urls/{short_code}', response_model=ShortURLResponse)
async def update_my_url(db:db_dependency,update_data: ShortURLUpdate, short_code: str, current_user = Depends(get_current_user)):
    update_url = (db.query(ShortURL).filter(ShortURL.short_code == short_code)
                   .filter(ShortURL.owner_id == current_user['user_id']).first())
    if not update_url:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='The short code does not exist')

    if not update_url.is_active:
        raise HTTPException(status_code=status.HTTP_410_GONE,detail='Inactive url')

    if (update_data.expires_at is not None and update_data.expires_at <= datetime.now(timezone.utc)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Expiry date must be in the future' )


    update_url.expires_at = update_data.expires_at

    db.commit()
    db.refresh(update_url)

    return update_url


@short_router.get('/urls/{short_code}/analytics', response_model=URLAnalyticsResponse)
async def get_url_analysis(short_code: str, db: db_dependency, current_user = Depends(get_current_user)):
     url = (
         db.query(ShortURL).filter(ShortURL.short_code == short_code)
            .filter(ShortURL.owner_id == current_user['user_id']).first()
     )

     if not url:
         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='The short code does not exist')

     return url




