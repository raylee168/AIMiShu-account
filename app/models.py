from datetime import datetime

from sqlalchemy import (
    JSON,
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

IdType = BigInteger().with_variant(Integer, "sqlite")


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class AccountUser(Base, TimestampMixin):
    __tablename__ = "account_users"

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    nickname: Mapped[str | None] = mapped_column(String(128))
    avatar_url: Mapped[str | None] = mapped_column(String(512))
    phone: Mapped[str | None] = mapped_column(String(32))
    email: Mapped[str | None] = mapped_column(String(128))
    account_status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)
    has_recharged: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    first_recharged_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime)


class AccountAuthIdentity(Base, TimestampMixin):
    __tablename__ = "account_auth_identities"
    __table_args__ = (UniqueConstraint("provider", "provider_user_id", name="uq_auth_provider_user"),)

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), ForeignKey("account_users.user_id"), index=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    provider_user_id: Mapped[str] = mapped_column(String(128), nullable=False)
    union_id: Mapped[str | None] = mapped_column(String(128))
    access_token_hash: Mapped[str | None] = mapped_column(String(256))
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)


class AccountWallet(Base, TimestampMixin):
    __tablename__ = "account_wallets"

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    total_token_balance: Mapped[int] = mapped_column(BigInteger, nullable=False)
    trial_token_balance: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    paid_token_balance: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    frozen_token_balance: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    lifetime_recharged_amount: Mapped[float] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    lifetime_consumed_tokens: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)


class AccountTokenHold(Base, TimestampMixin):
    __tablename__ = "account_token_holds"
    __table_args__ = (UniqueConstraint("biz_type", "biz_task_id", name="uq_hold_biz_task"),)

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    hold_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    biz_type: Mapped[str] = mapped_column(String(64), nullable=False)
    biz_task_id: Mapped[str] = mapped_column(String(64), nullable=False)
    estimated_tokens: Mapped[int] = mapped_column(BigInteger, nullable=False)
    max_frozen_tokens: Mapped[int] = mapped_column(BigInteger, nullable=False)
    actual_consumed_tokens: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    released_tokens: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="frozen", index=True, nullable=False)
    frozen_at: Mapped[datetime | None] = mapped_column(DateTime)
    settled_at: Mapped[datetime | None] = mapped_column(DateTime)
    released_at: Mapped[datetime | None] = mapped_column(DateTime)


class AccountTokenTransaction(Base):
    __tablename__ = "account_token_transactions"

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    transaction_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    transaction_type: Mapped[str] = mapped_column(String(32), nullable=False)
    amount_tokens: Mapped[int] = mapped_column(BigInteger, nullable=False)
    balance_after: Mapped[int] = mapped_column(BigInteger, nullable=False)
    related_hold_id: Mapped[str | None] = mapped_column(String(64))
    related_biz_type: Mapped[str | None] = mapped_column(String(64))
    related_biz_task_id: Mapped[str | None] = mapped_column(String(64))
    description: Mapped[str | None] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class AccountRechargeOrder(Base, TimestampMixin):
    __tablename__ = "account_recharge_orders"

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    order_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    amount_yuan: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    token_amount: Mapped[int] = mapped_column(BigInteger, nullable=False)
    payment_channel: Mapped[str] = mapped_column(String(32), nullable=False)
    payment_trade_no: Mapped[str | None] = mapped_column(String(128))
    status: Mapped[str] = mapped_column(String(32), default="paid", nullable=False)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime)


class AccountRefundRequest(Base, TimestampMixin):
    __tablename__ = "account_refund_requests"

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    refund_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    order_id: Mapped[str] = mapped_column(String(64), nullable=False)
    request_amount_yuan: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), default="submitted", nullable=False)
    reviewer: Mapped[str | None] = mapped_column(String(64))
    review_note: Mapped[str | None] = mapped_column(Text)


class AccountSmartGenerationSettings(Base, TimestampMixin):
    __tablename__ = "account_smart_generation_settings"

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    smart_generation_enabled: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    auto_charge_agreed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    auto_charge_agreed_at: Mapped[datetime | None] = mapped_column(DateTime)
    default_album_count: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    trigger_window_minutes: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    trigger_photo_threshold: Mapped[int] = mapped_column(Integer, default=6, nullable=False)
    single_task_freeze_limit: Mapped[int] = mapped_column(BigInteger, default=300000, nullable=False)
    daily_auto_consume_limit: Mapped[int] = mapped_column(BigInteger, default=1000000, nullable=False)
    monthly_auto_consume_limit: Mapped[int] = mapped_column(BigInteger, default=100000000, nullable=False)
    preferred_copy_styles_json: Mapped[dict | None] = mapped_column(JSON)
    preferred_template_styles_json: Mapped[dict | None] = mapped_column(JSON)


class AccountImConfig(Base, TimestampMixin):
    __tablename__ = "account_im_configs"

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    channel_type: Mapped[str] = mapped_column(String(32), nullable=False)
    enabled: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    config_json: Mapped[dict | None] = mapped_column(JSON)
    last_success_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_error_message: Mapped[str | None] = mapped_column(Text)


class AccountLlmConfig(Base, TimestampMixin):
    __tablename__ = "account_llm_configs"

    id: Mapped[int] = mapped_column(IdType, primary_key=True, autoincrement=True)
    user_id: Mapped[str | None] = mapped_column(String(64), index=True)
    config_scope: Mapped[str] = mapped_column(String(32), nullable=False)
    model_type: Mapped[str] = mapped_column(String(32), nullable=False)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    model_name: Mapped[str] = mapped_column(String(128), nullable=False)
    api_key_encrypted: Mapped[str | None] = mapped_column(Text)
    base_url: Mapped[str | None] = mapped_column(String(512))
    enabled: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
