# AIXiaoMi Account Server

账号与计费服务，负责用户、Token 钱包、充值、冻结、结算、释放、退款申请、智能生成配置和 IM 配置。

## Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set DATABASE_URL=mysql+pymysql://user:password@host:3306/account_db?charset=utf8mb4
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8001
```
