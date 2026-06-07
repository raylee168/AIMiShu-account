from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas import (
    AccountSummary,
    RechargeCreate,
    RechargeResponse,
    RefundCreate,
    SettingsUpdate,
    TokenHoldCreate,
    TokenHoldResponse,
    TokenHoldSettle,
    UserCreate,
)
from app.services import (
    account_summary,
    create_hold,
    create_refund,
    create_user,
    im_configs,
    recharge,
    release_hold,
    settle_hold,
    update_settings,
    get_settings_row,
)

app = FastAPI(title="AIXiaoMi Account Server", version="0.1.0")


@app.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "service": "aixiaomi-account"}


@app.post("/internal/users")
def create_internal_user(payload: UserCreate, db: Session = Depends(get_db)) -> dict:
    user = create_user(db, payload)
    return {"user_id": user.user_id, "account_status": user.account_status}


@app.get("/internal/users/{user_id}/account-summary", response_model=AccountSummary)
def get_account_summary(user_id: str, db: Session = Depends(get_db)) -> dict:
    return account_summary(db, user_id)


@app.post("/internal/recharge/orders", response_model=RechargeResponse)
def create_recharge_order(payload: RechargeCreate, db: Session = Depends(get_db)) -> dict:
    return recharge(db, payload)


@app.post("/internal/billing/token-holds", response_model=TokenHoldResponse)
def post_token_hold(payload: TokenHoldCreate, db: Session = Depends(get_db)) -> dict:
    return create_hold(db, payload)


@app.post("/internal/billing/token-holds/{hold_id}/settle")
def post_hold_settle(hold_id: str, payload: TokenHoldSettle, db: Session = Depends(get_db)) -> dict:
    return settle_hold(db, hold_id, payload.actual_consumed_tokens)


@app.post("/internal/billing/token-holds/{hold_id}/release")
def post_hold_release(hold_id: str, db: Session = Depends(get_db)) -> dict:
    return release_hold(db, hold_id)


@app.post("/internal/refund-requests")
def post_refund_request(payload: RefundCreate, db: Session = Depends(get_db)) -> dict:
    return create_refund(db, payload)


@app.get("/internal/users/{user_id}/smart-generation-settings")
def get_smart_generation_settings(user_id: str, db: Session = Depends(get_db)):
    return get_settings_row(db, user_id)


@app.put("/internal/users/{user_id}/smart-generation-settings")
def put_smart_generation_settings(user_id: str, payload: SettingsUpdate, db: Session = Depends(get_db)):
    return update_settings(db, user_id, payload)


@app.get("/internal/users/{user_id}/im-configs")
def get_im_configs(user_id: str, db: Session = Depends(get_db)):
    return im_configs(db, user_id)
