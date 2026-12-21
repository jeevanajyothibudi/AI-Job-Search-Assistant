from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    func,
)

from app.core.database import Base


class Reward(Base):
    __tablename__ = "rewards"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    job_id = Column(
        Integer,
        nullable=False
    )

    action = Column(
        String(50),
        nullable=False
    )

    xp = Column(
        Integer,
        nullable=False,
        default=0
    )

    bounty = Column(
        Integer,
        nullable=False,
        default=0
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "job_id",
            "action",
            name="unique_job_reward"
        ),
    )