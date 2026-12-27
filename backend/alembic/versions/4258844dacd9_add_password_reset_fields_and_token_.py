
"""add password reset fields and token version

Revision ID: 4258844dacd9
Revises: e4826e0ed231
Create Date: 2026-12-27 10:42:12.999678

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "4258844dacd9"
down_revision: Union[str, Sequence[str], None] = "e4826e0ed231"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.add_column(
        "users",
        sa.Column(
            "password_reset_token_hash",
            sa.String(length=64),
            nullable=True
        )
    )

    op.add_column(
        "users",
        sa.Column(
            "password_reset_expires_at",
            sa.DateTime(timezone=True),
            nullable=True
        )
    )

    op.add_column(
        "users",
        sa.Column(
            "token_version",
            sa.Integer(),
            server_default="0",
            nullable=False
        )
    )

    op.create_unique_constraint(
        "uq_users_password_reset_token_hash",
        "users",
        ["password_reset_token_hash"]
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_constraint(
        "uq_users_password_reset_token_hash",
        "users",
        type_="unique"
    )

    op.drop_column("users", "token_version")
    op.drop_column("users", "password_reset_expires_at")
    op.drop_column("users", "password_reset_token_hash")
