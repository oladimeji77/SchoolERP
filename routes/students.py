from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database import get_db
from dbmodels.students import StudentCreate
from schemas.students import StudentCreate as pStudentCreate, StudentUpdate, StudentResponse, PasswordResetConfirm
from oauth import hash_password, get_current_user
from dotenv import load_dotenv
from sqlalchemy import delete
from logger import logger
from routes.email import create_message, mail
from utils import create_safe_token, get_serializer, verify_token
import os
from oauth import create_reset_token, verify_reset_token
from datetime import datetime

load_dotenv()

router = APIRouter(prefix="/students", tags=["STUDENTS"])

serializer = get_serializer() 
SECURITY_SALT = "email-confirm-salt"
SECRET_KEY = os.getenv("SECRET_KEY")

    
@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_student_account(user: pStudentCreate, db: AsyncSession = Depends(get_db)):
    email_check = await db.execute(select(StudentCreate).where(StudentCreate.email == user.email))
    phone = await db.execute(select(StudentCreate).where(StudentCreate.phone_number == user.phone_number))
    existing_mail = email_check.scalar_one_or_none() 
    existing_phone = phone.scalar_one_or_none()   
    if existing_mail:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    if existing_phone:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Phone number already registered")
    new_user = StudentCreate(username=user.username, email=user.email, password=hash_password(user.password), first_name=user.first_name, last_name=user.last_name, phone_number=user.phone_number)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    token = create_safe_token(user.email)
    link = f"http://{os.getenv('DOMAIN')}/students/verify/{token}"
    html_message = f"""
    <h1>Thank you, kindly click on the <a href="{link}">Link!</a>...</h1>"""
    logger.info(f"User {new_user.username} created successfully")
    message = create_message(
        recipients=[user.email],
        subject="Activate your Account",
        body=html_message
    )
    await mail.send_message(message)
    return {"new" : new_user, 
            "message" : f"your account has been created, an email has been sent to {user.email}"}


@router.post("/resend-token", status_code=status.HTTP_200_OK)
async def resend_email_token(email: str, db: AsyncSession = Depends(get_db)):
    email_check = await db.execute(select(StudentCreate).where(StudentCreate.email == email))
    if not email_check.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Email not found")
    token = create_safe_token(email)
    link = f"http://{os.getenv('DOMAIN')}/students/verify/{token}"
    html_message = f"""
    <h1>Thank you, kindly click on the <a href="{link}">Link!</a>...</h1>"""
    message = create_message(
        recipients=[email],
        subject="Activate your Account",
        body=html_message
    )
    await mail.send_message(message)
    return {"message" : f"A new token as been sent to {email}"}


@router.get("/verify/{token}")
async def verify_email(token: str, db: AsyncSession = Depends(get_db)):
    try:
        email = verify_token(token)
        print(email)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    result = await db.execute(select(StudentCreate).where(StudentCreate.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.is_active:
        return {"message": "Email already verified"}

    user.is_active = True
    user.verified_at = datetime.utcnow()
    await db.commit()
    return {"message": "Email verified successfully"}



@router.get('/', status_code=status.HTTP_200_OK, response_model=StudentResponse)
async def userProfile(db: AsyncSession = Depends(get_db), current_user: int = Depends(get_current_user)):
    user_profile = await db.execute(select(StudentCreate).where(StudentCreate.id == current_user.id))
    print(current_user.first_name)
    # single_user = session.query(dbmodel.StudentCreate).filter(dbmodel.StudentCreate.id == current_user.id).first()
    if not user_profile:
        raise HTTPException(detail=f"No user with this profile exist", status_code=status.HTTP_404_NOT_FOUND)
    user = user_profile.scalar_one_or_none()    
    return current_user


@router.delete('', status_code=status.HTTP_204_NO_CONTENT)
async def deluser(db: AsyncSession = Depends(get_db), current_user: StudentResponse = Depends(get_current_user)):
    quser = await db.execute(delete(StudentCreate).where(StudentCreate.id == current_user.id))
    # quser = session.query(dbmodel.StudentCreate).filter(dbmodel.StudentCreate.id == current_user.id)
    if quser == None:
        raise HTTPException(detail=f"No user with this profile", status_code=status.HTTP_404_NOT_FOUND)
    await db.commit()
    return {"message": "User deleted successfully"}

@router.put("", status_code=status.HTTP_200_OK)
async def updateuser(user_update: StudentUpdate, db: AsyncSession = Depends(get_db), current_user: StudentResponse = Depends(get_current_user)):
    quser = await db.execute(select(StudentCreate).where(StudentCreate.id == current_user.id))
    try:
        if quser == None:
            raise HTTPException(detail=f"No user with this profile", status_code=status.HTTP_404_NOT_FOUND)
        if user_update.username:
            current_user.username = user_update.username
        if user_update.email:
            current_user.email = user_update.email
        if user_update.password:
            current_user.password = hash_password(user_update.password)

        await db.commit()
        await db.refresh(current_user)
        logger.info(f"User {current_user.id} updated successfully")

        return current_user
    except Exception as e:
        logger.error(f"Failed to update user {current_user.id}: {e}")
        raise HTTPException(status_code=500, detail="Update failed")




################################################################## PASSWORD RESET   ################################################
#working endpoint, 
@router.post("/password-reset/request", status_code=200)
async def request_password_reset(db: AsyncSession = Depends(get_db), current_user: StudentResponse = Depends(get_current_user)):
    email_check = await db.execute(select(StudentCreate).where(StudentCreate.email == current_user.email))
    user = email_check.scalar_one_or_none() 
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    token = create_reset_token(user.email)
    reset_link = f"http://{os.getenv('DOMAIN')}/password-reset/confirm?token={token}"

    # Send email with link
    html_message = f"""
    <h1>Thank you, kindly click on the <a href="{reset_link}">Reset Link!</a>...</h1>"""
    message = create_message(
        recipients=[user.email],
        subject="Activate your Account",
        body=html_message
    )
    await mail.send_message(message)
    return {"message": "Password reset link sent"}


@router.post("/password-reset/confirm", status_code=200)
async def reset_password(data: PasswordResetConfirm, db: AsyncSession = Depends(get_db), current_user: StudentResponse = Depends(get_current_user)):
    if data.new_password != data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    email = verify_reset_token(data.token)
    if not email:
        raise HTTPException(status_code=400, detail="Invalid or expired token")    
    user_check = await db.execute(select(StudentCreate).where(StudentCreate.email == current_user.email))
    user = user_check.scalar_one_or_none() 
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.password = hash_password(data.new_password)
    #user.hashed_password = pwd_context.hash(data.new_password)
    await db.commit()
    await db.refresh(user)
    return {"message": "Password reset successful"}

############################################### END OF PASSWORD RESET  ###############################################