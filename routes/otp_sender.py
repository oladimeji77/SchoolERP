# routes/verify.py (continued)
from utils import generate_otp_secret, generate_otp, verify_otp
from routes.email import create_message, mail
from fastapi import Body
from fastapi import APIRouter, Depends, HTTPException, status, Query
import os
from dbmodels.students import StudentCreate
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from oauth import get_current_user
import schemas

from database import get_db
from models import UserCreate

load_dotenv()

router = APIRouter(prefix="/otp", tags=["Token Validation"])



async def send_otp_logic(db: AsyncSession = Depends(get_db), current_user_email: str = Depends(get_current_user)):   
    result = await db.execute(select(StudentCreate).where(StudentCreate.email == current_user_email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.totp_secret:  
        user.totp_secret = generate_otp_secret()

    otp = generate_otp(user.totp_secret)
    print(otp)
    
    await db.commit()

    # Replace with your real email sender
    print(f"Sending OTP to {user.email}: {otp}")
    # await send_email(email, subject="Your OTP Code", body=f"Your OTP is {otp}")
    html_message = f"""
    <h1>Thank you, kindly use the {otp}"</h1>
    <p>It will expire in 5 minutes </p>"""
    message = create_message(
        recipients=[user.email],
        subject="OTP SENT",
        body=html_message
    )
    await mail.send_message(message)
    return {"message": "OTP sent to your email"}


@router.post("/send-otp")
async def send_otp(db: AsyncSession = Depends(get_db), current_user: int = Depends(get_current_user)):
    return await send_otp_logic(db, current_user)


@router.post("/verify-otp")
async def verify_otp_code(otp: str, current_user: int = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(StudentCreate).where(StudentCreate.email == current_user.email))
    user = result.scalar_one_or_none()

    if not user or not user.totp_secret:
        raise HTTPException(status_code=404, detail="User or OTP not found")
    print(user.totp_secret)
    print(otp)
    if verify_otp(user.totp_secret, otp):        
        return {"message": "OTP verified successfully"}
    else:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")



@router.post("/resend-otp")
async def resend_otp(db: AsyncSession = Depends(get_db), current_user: int = Depends(get_current_user)):
    return await send_otp(current_user, db)