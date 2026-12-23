from sqlalchemy import (
    Column, Integer, String, Text,
    ForeignKey, DateTime, Date, func,
    UniqueConstraint
)

from app.core.database import Base


class JobApplication(Base):
    __tablename__ = "job_applications"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "source",
            "external_id",
            name="unique_user_external_job"
        ),
    )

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

    source = Column(String(50), nullable=True)
    external_id = Column(String(150), nullable=True)

    status = Column(
        String(50),
        default="Saved",
        nullable=False
    )

    application_date = Column(Date)
    deadline = Column(Date)
    notes = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )