"""allow author user role

Revision ID: c7a62e9041bd
Revises: db0612901ded
Create Date: 2026-12-21

"""
from typing import Sequence, Union

from alembic import op


revision: str = "c7a62e9041bd"
down_revision: Union[str, Sequence[str], None] = "db0612901ded"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "valid_user_role",
        "users",
        type_="check",
    )
    op.create_check_constraint(
        "valid_user_role",
        "users",
        "role IN ('admin', 'user', 'author')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "valid_user_role",
        "users",
        type_="check",
    )
    op.create_check_constraint(
        "valid_user_role",
        "users",
        "role IN ('admin', 'user')",
    )
