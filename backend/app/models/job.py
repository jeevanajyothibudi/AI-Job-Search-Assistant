
from sqlalchemy import (
    Column, Integer, String, Text,
    ForeignKey, DateTime, Date, func
)

from app.core.database import Base


class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    company_name = Column(String(150), nullable=False)
    job_title = Column(String(150), nullable=False)
    location = Column(String(150))
    salary = Column(String(100))
    job_url = Column(Text)
    job_description = Column(Text)

    status = Column(String(50), default="Saved", nullable=False)

    application_date = Column(Date)
    deadline = Column(Date)
    notes = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
