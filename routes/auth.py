from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from passlib.context import CryptContext
from datetime import timedelta
from database import get_db
from models import UserCreate
from dbmodels.students import StudentCreate
from schemas2 import Token
from jose import JWTError, jwt
from oauth import create_access_token, verify_password, oauth2_scheme, create_refresh_token, REFRESH_SECRET_KEY, ALGORITHM
from logger import logger
from .otp_sender import send_otp

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/login", response_model=Token)
async def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(StudentCreate).where(StudentCreate.username == user_credentials.username))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(user_credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    demail = user.email
    await send_otp(db, demail)
    access_token = create_access_token(data={"sub": user.username})
    
    logger.info(f"User {user.username} is logged in.")
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/refresh")
async def refresh_access_token(refresh_token: str, db: AsyncSession = Depends(get_db)):
    """
    Refresh access token using a valid refresh token.
    """
    try:
        payload = jwt.decode(refresh_token, REFRESH_SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    # Get user from DB
    result = await db.execute(select(StudentCreate).where(StudentCreate.username == username))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    # Generate new access token
    new_access_token = create_access_token(data={"sub": user.username})

    return {"access_token": new_access_token, "token_type": "bearer"}
