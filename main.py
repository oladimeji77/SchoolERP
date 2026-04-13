from fastapi import FastAPI, Request
from contextlib import asynccontextmanager
from database import init_db, engine
from routes import otp_sender, auth, admin, bulkMail, students, users
from logger import logger
from starlette.middleware.base import BaseHTTPMiddleware
import time
import os
from dotenv import load_dotenv
from dbmodels.students import Base

from fastapi.middleware.cors import CORSMiddleware

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the ML model
    await init_db()
    logger.info("database confirmed started")
    logger.info("Application fully started")
    yield
    # Clean up the ML models and release the resources
    logger.info("Application stopped")

app = FastAPI(lifespan=lifespan, description=os.getenv("project_description"), title=os.getenv("project_title"))
logger.info("Starting the app backend")

# Middleware to log requests & responses
class LogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        logger.info(f"Incoming request: {request.method} {request.url}")
        response = await call_next(request)
        duration = time.time() - start_time
        logger.info(f"Response: {response.status_code} ({duration:.2f}s) for {request.method} {request.url}")
        return response

origins = [
    "http://localhost:5173",  # React dev server
    "http://127.0.0.1:5173",  # sometimes needed too
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # You can also use ["*"] for all origins during development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.add_middleware(LogMiddleware)
logger.info("Attempting database initialization")
# Initialize the database




@app.get("/test")
async def test():
    logger.info("Request to test the test endpoint")
    return {"message": os.getenv("WELCOME_MESSAGE")} 

@app.get("/path/{age}")
async def name(name: str, age: int):
    return {"message": f"my name ism {name}", "age": age}
#age is path param and name is query param


@app.get("/info")
async def get_info(request: Request):
    return {
        "ip": request.client.host,
        "user_agent": request.headers.get("user-agent"),
        "device": request.headers.get("sec-ch-ua"),
        "platform": request.headers.get("sec-ch-ua-platform"),
        "accept_language": request.headers.get("accept-language"),
        "referer": request.headers.get("referer"),
        "host": request.headers.get("host"),
    }

app.include_router(students.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(otp_sender.router)
app.include_router(bulkMail.router)
