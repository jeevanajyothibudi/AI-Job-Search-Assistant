
"""Add job notification preferences"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a2689948d4db"
down_revision: Union[str, Sequence[str], None] = "85601aa5af7d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "preferred_job_title",
            sa.String(150),
            nullable=True
        )
    )

    op.add_column(
        "users",
        sa.Column(
            "preferred_job_location",
            sa.String(150),
            nullable=True
        )
    )


def downgrade() -> None:
    op.drop_column("users", "preferred_job_location")
    op.drop_column("users", "preferred_job_title")
