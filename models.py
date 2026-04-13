from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Mapped, mapped_column
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, Integer, Boolean, Date, DateTime, TIMESTAMP, ForeignKey, func, text

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)

class UserCreate(Base):
    __tablename__ = "UserCreate"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    username: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(200), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=True)
    verified_at: Mapped[Date | None] = mapped_column(Date, nullable=True)
    registered_at: Mapped[DateTime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))
    updated_at: Mapped[DateTime] = mapped_column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    account_type: Mapped[str | None] = mapped_column(String(15), nullable=True)
    totp_secret: Mapped[str | None] = mapped_column(String, nullable=True)


class Candidate(Base):
    __tablename__ = "candidate"

    candidate_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    party: Mapped[str] = mapped_column(String(100), nullable=False)  # Changed 'Party' to 'party' for consistency


class Vote(Base):
    __tablename__ = "election"

    voter_id: Mapped[int] = mapped_column(UUID(as_uuid=True), ForeignKey("UserCreate.id", ondelete="CASCADE"), primary_key=True, nullable=False, default=uuid.uuid4)
    candidate_name: Mapped[str] = mapped_column(String(20), ForeignKey("candidate.name", ondelete="CASCADE"), nullable=False)


class SMS(Base):
    __tablename__ = "sms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    phone: Mapped[str] = mapped_column(String(15), nullable=False)
    src_address: Mapped[str] = mapped_column(String(100), nullable=False, default="ZENITHBANK")  # Renamed 'srcAddress' to 'src_address' for consistency
    priority: Mapped[int] = mapped_column(Integer, nullable=False)
    text: Mapped[str] = mapped_column(String(1000), nullable=False)