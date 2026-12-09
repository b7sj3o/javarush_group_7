from typing import Literal

from pydantic import BaseModel, Field

Currency = Literal["UAH", "USD", "EUR"]


class WalletCreate(BaseModel):
    user_id: int
    currency: Currency = "UAH"
    balance: float = Field(default=0, ge=0)


class WalletOut(WalletCreate):
    id: int


class TransferIn(BaseModel):
    from_wallet_id: int
    to_wallet_id: int
    amount: float = Field(gt=0)


class TransferOut(BaseModel):
    from_wallet: WalletOut
    to_wallet: WalletOut
    amount: float
    credited: float  # скільки зарахували отримувачу після конвертації
