from sqlalchemy import Column, ForeignKey, Integer, JSON, LargeBinary
from sqlalchemy.orm import deferred
from app.core.database import Base


class ApplicationProfile(Base):
    __tablename__ = "application_profiles"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    details = Column(JSON, nullable=False, default=dict)
    pdf = deferred(Column(LargeBinary))
