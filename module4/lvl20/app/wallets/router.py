from fastapi import APIRouter, status

from app.wallets import service
from app.wallets.schemas import TransferIn, TransferOut, WalletCreate, WalletOut

router = APIRouter(tags=["wallets"])


@router.post("/wallets", status_code=status.HTTP_201_CREATED)
async def create_wallet(data: WalletCreate) -> WalletOut:
    return service.create_wallet(data)


@router.get("/wallets/{wallet_id}")
async def get_wallet(wallet_id: int) -> WalletOut:
    return service.get_wallet(wallet_id)


@router.post("/transfer")
async def transfer(data: TransferIn) -> TransferOut:
    return await service.transfer(data)
