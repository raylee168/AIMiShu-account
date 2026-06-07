from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import (
    AccountImConfig,
    AccountRechargeOrder,
    AccountRefundRequest,
    AccountSmartGenerationSettings,
    AccountTokenHold,
    AccountTokenTransaction,
    AccountUser,
    AccountWallet,
)
from app.schemas import RechargeCreate, RefundCreate, SettingsUpdate, TokenHoldCreate


def _id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:24]}"


def create_transaction(
    db: Session,
    *,
    user_id: str,
    transaction_type: str,
    amount_tokens: int,
    balance_after: int,
    description: str,
    related_hold_id: str | None = None,
    related_biz_type: str | None = None,
    related_biz_task_id: str | None = None,
) -> None:
    db.add(
        AccountTokenTransaction(
            transaction_id=_id("txn"),
            user_id=user_id,
            transaction_type=transaction_type,
            amount_tokens=amount_tokens,
            balance_after=balance_after,
            related_hold_id=related_hold_id,
            related_biz_type=related_biz_type,
            related_biz_task_id=related_biz_task_id,
            description=description,
        )
    )


def get_user(db: Session, user_id: str) -> AccountUser | None:
    return db.scalar(select(AccountUser).where(AccountUser.user_id == user_id))


def require_user(db: Session, user_id: str) -> AccountUser:
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user_not_found")
    return user


def get_wallet(db: Session, user_id: str) -> AccountWallet:
    wallet = db.scalar(select(AccountWallet).where(AccountWallet.user_id == user_id))
    if not wallet:
        raise HTTPException(status_code=404, detail="wallet_not_found")
    return wallet


def get_settings_row(db: Session, user_id: str) -> AccountSmartGenerationSettings:
    row = db.scalar(select(AccountSmartGenerationSettings).where(AccountSmartGenerationSettings.user_id == user_id))
    if not row:
        raise HTTPException(status_code=404, detail="settings_not_found")
    return row


def create_user(db: Session, data) -> AccountUser:
    existing = get_user(db, data.user_id)
    if existing:
        return existing
    settings = get_settings()
    user = AccountUser(
        user_id=data.user_id,
        nickname=data.nickname,
        avatar_url=data.avatar_url,
        phone=data.phone,
        email=data.email,
    )
    wallet = AccountWallet(
        user_id=data.user_id,
        total_token_balance=settings.initial_trial_tokens,
        trial_token_balance=settings.initial_trial_tokens,
        paid_token_balance=0,
        frozen_token_balance=0,
    )
    smart_settings = AccountSmartGenerationSettings(
        user_id=data.user_id,
        default_album_count=settings.default_album_count,
        trigger_window_minutes=settings.trigger_window_minutes,
        trigger_photo_threshold=settings.trigger_photo_threshold,
        single_task_freeze_limit=settings.single_task_freeze_limit,
        daily_auto_consume_limit=settings.daily_auto_consume_limit,
        monthly_auto_consume_limit=settings.monthly_auto_consume_limit,
    )
    db.add_all([user, wallet, smart_settings])
    create_transaction(
        db,
        user_id=data.user_id,
        transaction_type="gift",
        amount_tokens=settings.initial_trial_tokens,
        balance_after=settings.initial_trial_tokens,
        description="新用户体验 Token",
    )
    db.commit()
    db.refresh(user)
    return user


def account_summary(db: Session, user_id: str) -> dict:
    user = require_user(db, user_id)
    wallet = get_wallet(db, user_id)
    settings = get_settings_row(db, user_id)
    return {
        "user_id": user_id,
        "has_recharged": bool(user.has_recharged),
        "token_balance": wallet.total_token_balance,
        "frozen_token_balance": wallet.frozen_token_balance,
        "smart_generation_enabled": bool(settings.smart_generation_enabled),
    }


def recharge(db: Session, data: RechargeCreate) -> dict:
    settings = get_settings()
    if data.amount_yuan < settings.min_recharge_yuan:
        raise HTTPException(status_code=400, detail="min_recharge_is_10_yuan")
    user = require_user(db, data.user_id)
    wallet = get_wallet(db, data.user_id)
    token_amount = int(Decimal(str(data.amount_yuan)) * settings.token_per_yuan)
    now = datetime.utcnow()
    if not user.has_recharged:
        user.has_recharged = 1
        user.first_recharged_at = now
        wallet.paid_token_balance += wallet.trial_token_balance
        wallet.trial_token_balance = 0
    wallet.total_token_balance += token_amount
    wallet.paid_token_balance += token_amount
    wallet.lifetime_recharged_amount = Decimal(str(wallet.lifetime_recharged_amount or 0)) + Decimal(str(data.amount_yuan))
    order = AccountRechargeOrder(
        order_id=_id("recharge"),
        user_id=data.user_id,
        amount_yuan=data.amount_yuan,
        token_amount=token_amount,
        payment_channel=data.payment_channel,
        payment_trade_no=data.payment_trade_no,
        status="paid",
        paid_at=now,
    )
    db.add(order)
    create_transaction(
        db,
        user_id=data.user_id,
        transaction_type="recharge",
        amount_tokens=token_amount,
        balance_after=wallet.total_token_balance,
        description="充值成功",
    )
    db.commit()
    return {
        "order_id": order.order_id,
        "status": order.status,
        "token_amount": token_amount,
        "balance_after": wallet.total_token_balance,
        "has_recharged": bool(user.has_recharged),
    }


def create_hold(db: Session, data: TokenHoldCreate) -> dict:
    require_user(db, data.user_id)
    existing = db.scalar(
        select(AccountTokenHold).where(
            AccountTokenHold.biz_type == data.biz_type,
            AccountTokenHold.biz_task_id == data.biz_task_id,
        )
    )
    if existing:
        wallet = get_wallet(db, data.user_id)
        return {
            "hold_id": existing.hold_id,
            "status": existing.status,
            "frozen_tokens": existing.max_frozen_tokens,
            "balance_after": wallet.total_token_balance,
        }
    frozen_tokens = min(data.estimated_tokens, data.max_frozen_tokens)
    wallet = get_wallet(db, data.user_id)
    if wallet.total_token_balance < frozen_tokens:
        raise HTTPException(status_code=400, detail="insufficient_token_balance")
    wallet.total_token_balance -= frozen_tokens
    wallet.frozen_token_balance += frozen_tokens
    hold = AccountTokenHold(
        hold_id=_id("hold"),
        user_id=data.user_id,
        biz_type=data.biz_type,
        biz_task_id=data.biz_task_id,
        estimated_tokens=data.estimated_tokens,
        max_frozen_tokens=frozen_tokens,
        status="frozen",
        frozen_at=datetime.utcnow(),
    )
    db.add(hold)
    create_transaction(
        db,
        user_id=data.user_id,
        transaction_type="freeze",
        amount_tokens=-frozen_tokens,
        balance_after=wallet.total_token_balance,
        related_hold_id=hold.hold_id,
        related_biz_type=data.biz_type,
        related_biz_task_id=data.biz_task_id,
        description="生成任务冻结 Token",
    )
    db.commit()
    return {
        "hold_id": hold.hold_id,
        "status": hold.status,
        "frozen_tokens": frozen_tokens,
        "balance_after": wallet.total_token_balance,
    }


def settle_hold(db: Session, hold_id: str, actual_consumed_tokens: int) -> dict:
    hold = db.scalar(select(AccountTokenHold).where(AccountTokenHold.hold_id == hold_id))
    if not hold:
        raise HTTPException(status_code=404, detail="hold_not_found")
    wallet = get_wallet(db, hold.user_id)
    if hold.status == "settled":
        return {"hold_id": hold.hold_id, "status": hold.status, "released_tokens": hold.released_tokens}
    if hold.status != "frozen":
        raise HTTPException(status_code=400, detail="hold_not_frozen")
    consumed = min(actual_consumed_tokens, hold.max_frozen_tokens)
    released = hold.max_frozen_tokens - consumed
    wallet.frozen_token_balance -= hold.max_frozen_tokens
    wallet.total_token_balance += released
    wallet.lifetime_consumed_tokens += consumed
    hold.actual_consumed_tokens = consumed
    hold.released_tokens = released
    hold.status = "settled"
    hold.settled_at = datetime.utcnow()
    create_transaction(
        db,
        user_id=hold.user_id,
        transaction_type="consume",
        amount_tokens=-consumed,
        balance_after=wallet.total_token_balance,
        related_hold_id=hold.hold_id,
        related_biz_type=hold.biz_type,
        related_biz_task_id=hold.biz_task_id,
        description="生成任务实际结算",
    )
    if released:
        create_transaction(
            db,
            user_id=hold.user_id,
            transaction_type="release",
            amount_tokens=released,
            balance_after=wallet.total_token_balance,
            related_hold_id=hold.hold_id,
            related_biz_type=hold.biz_type,
            related_biz_task_id=hold.biz_task_id,
            description="冻结差额退回",
        )
    db.commit()
    return {"hold_id": hold.hold_id, "status": hold.status, "released_tokens": released}


def release_hold(db: Session, hold_id: str) -> dict:
    hold = db.scalar(select(AccountTokenHold).where(AccountTokenHold.hold_id == hold_id))
    if not hold:
        raise HTTPException(status_code=404, detail="hold_not_found")
    wallet = get_wallet(db, hold.user_id)
    if hold.status == "released":
        return {"hold_id": hold.hold_id, "status": hold.status, "released_tokens": hold.released_tokens}
    if hold.status != "frozen":
        raise HTTPException(status_code=400, detail="hold_not_frozen")
    wallet.frozen_token_balance -= hold.max_frozen_tokens
    wallet.total_token_balance += hold.max_frozen_tokens
    hold.released_tokens = hold.max_frozen_tokens
    hold.status = "released"
    hold.released_at = datetime.utcnow()
    create_transaction(
        db,
        user_id=hold.user_id,
        transaction_type="release",
        amount_tokens=hold.max_frozen_tokens,
        balance_after=wallet.total_token_balance,
        related_hold_id=hold.hold_id,
        related_biz_type=hold.biz_type,
        related_biz_task_id=hold.biz_task_id,
        description="任务失败或取消释放冻结 Token",
    )
    db.commit()
    return {"hold_id": hold.hold_id, "status": hold.status, "released_tokens": hold.released_tokens}


def create_refund(db: Session, data: RefundCreate) -> dict:
    require_user(db, data.user_id)
    row = AccountRefundRequest(
        refund_id=_id("refund"),
        user_id=data.user_id,
        order_id=data.order_id,
        request_amount_yuan=data.request_amount_yuan,
        reason=data.reason,
    )
    db.add(row)
    db.commit()
    return {"refund_id": row.refund_id, "status": row.status}


def update_settings(db: Session, user_id: str, data: SettingsUpdate) -> AccountSmartGenerationSettings:
    require_user(db, user_id)
    row = get_settings_row(db, user_id)
    payload = data.model_dump(exclude_unset=True)
    if payload.get("smart_generation_enabled") and not payload.get("auto_charge_agreed") and not row.auto_charge_agreed:
        raise HTTPException(status_code=400, detail="auto_charge_agreement_required")
    for key, value in payload.items():
        if key in {"smart_generation_enabled", "auto_charge_agreed"} and value is not None:
            setattr(row, key, int(value))
            if key == "auto_charge_agreed" and value:
                row.auto_charge_agreed_at = datetime.utcnow()
        elif value is not None:
            setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row


def im_configs(db: Session, user_id: str) -> list[AccountImConfig]:
    require_user(db, user_id)
    return list(db.scalars(select(AccountImConfig).where(AccountImConfig.user_id == user_id).order_by(AccountImConfig.priority)))
