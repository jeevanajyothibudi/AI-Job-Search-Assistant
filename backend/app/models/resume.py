from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, func

from app.core.database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        unique=True,   # one resume per user; a new upload replaces the old one
        index=True
    )

    filename = Column(String(255), nullable=False)
    extracted_text = Column(Text, nullable=False)
    skills = Column(Text, nullable=False, default="")  # comma-separated

    uploaded_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )