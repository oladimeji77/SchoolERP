from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Mapped, mapped_column
import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, Integer, Boolean, Date, DateTime, TIMESTAMP, ForeignKey, func, text

Base = declarative_base()


class StudentCreate(Base):
    __tablename__ = "StudentCreate"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    username: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(200), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=True)
    verified_at: Mapped[Date | None] = mapped_column(Date, nullable=True)
    registered_at: Mapped[DateTime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()'))
    updated_at: Mapped[DateTime] = mapped_column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    totp_secret: Mapped[str | None] = mapped_column(String, nullable=True)