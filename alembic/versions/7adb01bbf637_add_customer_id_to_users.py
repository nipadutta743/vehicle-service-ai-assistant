"""add customer id to users

Revision ID: 7adb01bbf637
Revises: 2a6971eebe86
Create Date: 2026-09-11 00:13:43.693229

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7adb01bbf637"
down_revision: Union[str, Sequence[str], None] = "2a6971eebe86"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("customer_id", sa.Integer(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("users", "customer_id")