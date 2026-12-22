"""add editor role

Revision ID: db0612901ded
Revises: 3eeec0fffa9f
Create Date: 2026-12-21 13:40:26.672350

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'db0612901ded'
down_revision: Union[str, Sequence[str], None] = '3eeec0fffa9f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.drop_constraint(
        "valid_user_role",
        "users",
        type_="check"
    )

    op.create_check_constraint(
        "valid_user_role",
        "users",
        "role IN ('admin', 'user', 'author')"
    )


def downgrade() -> None:

    op.drop_constraint(
        "valid_user_role",
        "users",
        type_="check"
    )

    op.create_check_constraint(
        "valid_user_role",
        "users",
        "role IN ('admin', 'user')"
    )
