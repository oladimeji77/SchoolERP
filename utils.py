from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import os
from logger import logger
from dotenv import load_dotenv
load_dotenv()


######################################### EMAIL ADDRESS Verification using TOKEN  ##############################################

SECURITY_SALT = "email-confirm-salt"
SECRET_KEY = os.getenv("SECRET_KEY")

def get_serializer():
    return URLSafeTimedSerializer(SECRET_KEY)

serializer = get_serializer() 

def create_safe_token(data: dict):       
    token = serializer.dumps(data, salt=SECURITY_SALT)
    return token

def verify_token(token: str, max_age: int = 3600) -> str:
    try:
        return get_serializer().loads(token, salt=SECURITY_SALT, max_age=max_age)
    except SignatureExpired:
        raise ValueError("Token expired")
    except BadSignature:
        raise ValueError("Invalid token")

######################################### END OF EMAIL TOKEN  ##############################################

###########################################   OTP UTILS
import pyotp
import random
import string

def generate_otp_secret():
    return pyotp.random_base32()

totp_secret = pyotp.random_base32()

def get_totp(secret: str):
    return pyotp.TOTP(secret)

def generate_otp(secret: str):
    totp = get_totp(secret)
    return totp.now()

def verify_otp(secret: str, otp: str):
    totp = get_totp(secret)
    return totp.verify(otp, valid_window=1)  # 30-sec window
