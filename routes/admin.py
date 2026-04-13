from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database import get_db
from models import UserCreate
from schemas import schemas
from oauth import hash_password, get_current_user
import oauth
from typing import List
import uuid
from sqlalchemy import Column, Integer, String, update, select, delete

router = APIRouter(prefix="/admin", tags=["ADMINISTRATOR"])


def check_admin(current_user):
    if not current_user.username == "admin":
        raise HTTPException(detail=f"Not an admin", status_code=status.HTTP_401_UNAUTHORIZED)

@router.post("/", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db), current_user: schemas.UserResponse = Depends(get_current_user)):
    email = await db.execute(select(UserCreate).where(UserCreate.email == user.email))
    result = await db.execute(select(UserCreate).where(UserCreate.username == user.username))
    existing_user = result.scalar_one_or_none()    
    existing_email = email.scalar_one_or_none()    
    if existing_user or existing_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    new_user = UserCreate(username=user.username, email=user.email, password=hash_password(user.password), first_name=user.first_name, last_name=user.last_name, phone_number=user.phone_number)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


@router.get('/{id}', status_code=status.HTTP_200_OK, response_model=schemas.UserResponse)
async def userProfile(id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: schemas.UserResponse = Depends(get_current_user)):
    user_profile = await db.execute(select(UserCreate).where(UserCreate.id == id))
    # single_user = session.query(dbmodel.UserCreate).filter(dbmodel.UserCreate.id == current_user.id).first()
    if not user_profile:
        raise HTTPException(detail=f"No user with this profile exist", status_code=status.HTTP_404_NOT_FOUND)
    user = user_profile.scalar_one_or_none()    
    return user


@router.get('/', status_code=status.HTTP_200_OK, response_model=List[schemas.UserResponse])
async def alluser(db: AsyncSession = Depends(get_db), current_user: schemas.UserCreate = Depends(get_current_user)):
    check_admin(current_user)
    all_user = await db.execute(select(UserCreate))
    if not all_user:
        raise HTTPException(detail=f"No user with this profile exist", status_code=status.HTTP_404_NOT_FOUND)
    user = all_user.scalars().all()
    return user

@router.delete('/', status_code=status.HTTP_204_NO_CONTENT)
async def deluser(id: str, db: AsyncSession = Depends(get_db), current_user: schemas.UserCreate = Depends(get_current_user)):
    check_admin(current_user)
    quser = await db.execute(delete(UserCreate).where(UserCreate.id == id))
    if quser == None:
        raise HTTPException(detail=f"No user with this profile", status_code=status.HTTP_404_NOT_FOUND)
    await db.commit()
    return {"message": "User deleted successfully"}

@router.put("/{id}", status_code=status.HTTP_200_OK)
async def updateuser(id: str, user_update: schemas.UserUpdate, db: AsyncSession = Depends(get_db), current_user: schemas.UserUpdate = Depends(get_current_user)):
    quser = await db.execute(select(UserCreate).where(UserCreate.id == current_user.id))
    # quser = session.query(dbmodel.UserCreate).filter(dbmodel.UserCreate.id == current_user.id)
    if quser == None:
        raise HTTPException(detail=f"No user with this profile", status_code=status.HTTP_404_NOT_FOUND)
    if user_update.username:
        current_user.username = user_update.username
    if user_update.email:
        current_user.email = user_update.email
    if user_update.password:
        current_user.hashed_password = hash_password(user_update.password)

    await db.commit()
    await db.refresh(current_user)

    return current_user