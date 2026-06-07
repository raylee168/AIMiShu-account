from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    user_id: str
    nickname: str | None = None
    avatar_url: str | None = None
    phone: str | None = None
    email: str | None = None


class AccountSummary(BaseModel):
    user_id: str
    has_recharged: bool
    token_balance: int
    frozen_token_balance: int
    smart_generation_enabled: bool


class TokenHoldCreate(BaseModel):
    user_id: str
    biz_type: str = "moments_album_generation"
    biz_task_id: str
    estimated_tokens: int = Field(gt=0)
    max_frozen_tokens: int = Field(gt=0)


class TokenHoldResponse(BaseModel):
    hold_id: str
    status: str
    frozen_tokens: int
    balance_after: int


class TokenHoldSettle(BaseModel):
    actual_consumed_tokens: int = Field(ge=0)
    cost_items: list[dict] = []


class RechargeCreate(BaseModel):
    user_id: str
    amount_yuan: float = Field(ge=10)
    payment_channel: str = "mock"
    payment_trade_no: str | None = None


class RechargeResponse(BaseModel):
    order_id: str
    status: str
    token_amount: int
    balance_after: int
    has_recharged: bool


class RefundCreate(BaseModel):
    user_id: str
    order_id: str
    request_amount_yuan: float = Field(gt=0)
    reason: str | None = None


class SettingsUpdate(BaseModel):
    smart_generation_enabled: bool | None = None
    auto_charge_agreed: bool | None = None
    default_album_count: int | None = Field(default=None, ge=1, le=9)
    trigger_window_minutes: int | None = Field(default=None, ge=1, le=120)
    trigger_photo_threshold: int | None = Field(default=None, ge=1, le=100)
    single_task_freeze_limit: int | None = Field(default=None, ge=1)
    daily_auto_consume_limit: int | None = Field(default=None, ge=1)
    monthly_auto_consume_limit: int | None = Field(default=None, ge=1)
    preferred_copy_styles_json: dict | None = None
    preferred_template_styles_json: dict | None = None
