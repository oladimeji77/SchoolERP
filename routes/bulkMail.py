from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from schemas import schemas
from dotenv import load_dotenv
from logger import logger
from routes.email import create_message, mail
import os
import pyotp


load_dotenv()

router = APIRouter(prefix="/bulkmail", tags=["MAIL SENDER"])

@router.post("/send_bulk_mail")
async def send_mail(emails: schemas.Emailmodel, main_subject: str):
    email = emails.addresses
    html = "<h1>Welcome to Oladimeji world</h1>"
    message = create_message(
        recipients=email,
        subject=f"Welcome {main_subject}",
        body=html
    )
    await mail.send_message(message)
    return {"message": "email sent sucessfully"}


@router.get("/confirm-transaction")
def confirmtrans():
    totp_secret = pyotp.random_base32()