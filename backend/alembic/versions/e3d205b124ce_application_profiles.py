"""Application details and original PDF for opt-in autofill."""
from alembic import op
import sqlalchemy as sa

revision = "e3d205b124ce"
down_revision = "4258844dacd9"


def upgrade():
    op.create_table(
        "application_profiles",
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("details", sa.JSON, nullable=False),
        sa.Column("pdf", sa.LargeBinary),
        if_not_exists=True,
    )


def downgrade():
    op.drop_table("application_profiles")
