"""initial account schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-07
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("account_users",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), nullable=False, unique=True),
        sa.Column("nickname", sa.String(128)),
        sa.Column("avatar_url", sa.String(512)),
        sa.Column("phone", sa.String(32)),
        sa.Column("email", sa.String(128)),
        sa.Column("account_status", sa.String(32), nullable=False),
        sa.Column("has_recharged", sa.Integer(), nullable=False),
        sa.Column("first_recharged_at", sa.DateTime()),
        sa.Column("last_login_at", sa.DateTime()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_account_users_user_id", "account_users", ["user_id"])
    op.create_table("account_auth_identities",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("provider", sa.String(32), nullable=False),
        sa.Column("provider_user_id", sa.String(128), nullable=False),
        sa.Column("union_id", sa.String(128)),
        sa.Column("access_token_hash", sa.String(256)),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["account_users.user_id"]),
        sa.UniqueConstraint("provider", "provider_user_id", name="uq_auth_provider_user"),
    )
    op.create_table("account_wallets",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), nullable=False, unique=True),
        sa.Column("total_token_balance", sa.BigInteger(), nullable=False),
        sa.Column("trial_token_balance", sa.BigInteger(), nullable=False),
        sa.Column("paid_token_balance", sa.BigInteger(), nullable=False),
        sa.Column("frozen_token_balance", sa.BigInteger(), nullable=False),
        sa.Column("lifetime_recharged_amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("lifetime_consumed_tokens", sa.BigInteger(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_account_wallets_user_id", "account_wallets", ["user_id"])
    op.create_table("account_token_holds",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("hold_id", sa.String(64), nullable=False, unique=True),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("biz_type", sa.String(64), nullable=False),
        sa.Column("biz_task_id", sa.String(64), nullable=False),
        sa.Column("estimated_tokens", sa.BigInteger(), nullable=False),
        sa.Column("max_frozen_tokens", sa.BigInteger(), nullable=False),
        sa.Column("actual_consumed_tokens", sa.BigInteger(), nullable=False),
        sa.Column("released_tokens", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("frozen_at", sa.DateTime()),
        sa.Column("settled_at", sa.DateTime()),
        sa.Column("released_at", sa.DateTime()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("biz_type", "biz_task_id", name="uq_hold_biz_task"),
    )
    op.create_index("ix_account_token_holds_hold_id", "account_token_holds", ["hold_id"])
    op.create_index("ix_account_token_holds_user_id", "account_token_holds", ["user_id"])
    op.create_index("ix_account_token_holds_status", "account_token_holds", ["status"])
    op.create_table("account_token_transactions",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("transaction_id", sa.String(64), nullable=False, unique=True),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("transaction_type", sa.String(32), nullable=False),
        sa.Column("amount_tokens", sa.BigInteger(), nullable=False),
        sa.Column("balance_after", sa.BigInteger(), nullable=False),
        sa.Column("related_hold_id", sa.String(64)),
        sa.Column("related_biz_type", sa.String(64)),
        sa.Column("related_biz_task_id", sa.String(64)),
        sa.Column("description", sa.String(512)),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_account_token_transactions_transaction_id", "account_token_transactions", ["transaction_id"])
    op.create_index("ix_account_token_transactions_user_id", "account_token_transactions", ["user_id"])
    op.create_table("account_recharge_orders",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("order_id", sa.String(64), nullable=False, unique=True),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("amount_yuan", sa.Numeric(10, 2), nullable=False),
        sa.Column("token_amount", sa.BigInteger(), nullable=False),
        sa.Column("payment_channel", sa.String(32), nullable=False),
        sa.Column("payment_trade_no", sa.String(128)),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("paid_at", sa.DateTime()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_account_recharge_orders_order_id", "account_recharge_orders", ["order_id"])
    op.create_table("account_refund_requests",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("refund_id", sa.String(64), nullable=False, unique=True),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("order_id", sa.String(64), nullable=False),
        sa.Column("request_amount_yuan", sa.Numeric(10, 2), nullable=False),
        sa.Column("reason", sa.Text()),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("reviewer", sa.String(64)),
        sa.Column("review_note", sa.Text()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_account_refund_requests_refund_id", "account_refund_requests", ["refund_id"])
    op.create_table("account_smart_generation_settings",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), nullable=False, unique=True),
        sa.Column("smart_generation_enabled", sa.Integer(), nullable=False),
        sa.Column("auto_charge_agreed", sa.Integer(), nullable=False),
        sa.Column("auto_charge_agreed_at", sa.DateTime()),
        sa.Column("default_album_count", sa.Integer(), nullable=False),
        sa.Column("trigger_window_minutes", sa.Integer(), nullable=False),
        sa.Column("trigger_photo_threshold", sa.Integer(), nullable=False),
        sa.Column("single_task_freeze_limit", sa.BigInteger(), nullable=False),
        sa.Column("daily_auto_consume_limit", sa.BigInteger(), nullable=False),
        sa.Column("monthly_auto_consume_limit", sa.BigInteger(), nullable=False),
        sa.Column("preferred_copy_styles_json", sa.JSON()),
        sa.Column("preferred_template_styles_json", sa.JSON()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_account_smart_generation_settings_user_id", "account_smart_generation_settings", ["user_id"])
    op.create_table("account_im_configs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("channel_type", sa.String(32), nullable=False),
        sa.Column("enabled", sa.Integer(), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("config_json", sa.JSON()),
        sa.Column("last_success_at", sa.DateTime()),
        sa.Column("last_error_message", sa.Text()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_account_im_configs_user_id", "account_im_configs", ["user_id"])
    op.create_table("account_llm_configs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64)),
        sa.Column("config_scope", sa.String(32), nullable=False),
        sa.Column("model_type", sa.String(32), nullable=False),
        sa.Column("provider", sa.String(64), nullable=False),
        sa.Column("model_name", sa.String(128), nullable=False),
        sa.Column("api_key_encrypted", sa.Text()),
        sa.Column("base_url", sa.String(512)),
        sa.Column("enabled", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    for table in [
        "account_llm_configs",
        "account_im_configs",
        "account_smart_generation_settings",
        "account_refund_requests",
        "account_recharge_orders",
        "account_token_transactions",
        "account_token_holds",
        "account_wallets",
        "account_auth_identities",
        "account_users",
    ]:
        op.drop_table(table)
