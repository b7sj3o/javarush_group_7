from app.external.currency import convert
from app.users.service import get_user
from app.wallets.errors import InsufficientFunds, SameWalletTransfer, WalletNotFound
from app.wallets.schemas import TransferIn, TransferOut, WalletCreate, WalletOut

wallets: dict[int, WalletOut] = {
    1: WalletOut(id=1, user_id=1, currency="UAH", balance=1000),
    2: WalletOut(id=2, user_id=1, currency="USD", balance=50),
    3: WalletOut(id=3, user_id=2, currency="UAH", balance=200),
}


def create_wallet(data: WalletCreate) -> WalletOut:
    get_user(data.user_id)  # кине UserNotFound, якщо такого користувача немає
    wallet = WalletOut(id=len(wallets) + 1, **data.model_dump())
    wallets[wallet.id] = wallet
    return wallet


def get_wallet(wallet_id: int) -> WalletOut:
    wallet = wallets.get(wallet_id)
    if wallet is None:
        raise WalletNotFound(f"Гаманець з id={wallet_id} не знайдено")
    return wallet


async def transfer(data: TransferIn) -> TransferOut:
    if data.from_wallet_id == data.to_wallet_id:
        raise SameWalletTransfer()
    source = get_wallet(data.from_wallet_id)
    target = get_wallet(data.to_wallet_id)
    if source.balance < data.amount:
        raise InsufficientFunds(f"Недостатньо коштів: на балансі {source.balance} {source.currency}")

    # Спершу все, що може впасти (зовнішній API), і лише потім рухаємо гроші
    credited = await convert(data.amount, source.currency, target.currency)
    source.balance = round(source.balance - data.amount, 2)
    target.balance = round(target.balance + credited, 2)
    return TransferOut(from_wallet=source, to_wallet=target, amount=data.amount, credited=credited)
