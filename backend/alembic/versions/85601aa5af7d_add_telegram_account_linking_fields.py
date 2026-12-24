
"""Add Telegram account linking fields

Revision ID: 85601aa5af7d
Revises: 42ccd1f7d0df
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "85601aa5af7d"
down_revision: Union[str, Sequence[str], None] = "42ccd1f7d0df"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("telegram_chat_id", sa.BigInteger(), nullable=True)
    )

    op.add_column(
        "users",
        sa.Column(
            "telegram_enabled",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False
        )
    )

    op.add_column(
        "users",
        sa.Column("telegram_link_code", sa.String(64), nullable=True)
    )

    op.add_column(
        "users",
        sa.Column(
            "telegram_link_expires_at",
            sa.DateTime(timezone=True),
            nullable=True
        )
    )

    op.create_unique_constraint(
        "uq_users_telegram_chat_id",
        "users",
        ["telegram_chat_id"]
    )

    op.create_unique_constraint(
        "uq_users_telegram_link_code",
        "users",
        ["telegram_link_code"]
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_users_telegram_link_code",
        "users",
        type_="unique"
    )

    op.drop_constraint(
        "uq_users_telegram_chat_id",
        "users",
        type_="unique"
    )

    op.drop_column("users", "telegram_link_expires_at")
    op.drop_column("users", "telegram_link_code")
    op.drop_column("users", "telegram_enabled")
    op.drop_column("users", "telegram_chat_id")
