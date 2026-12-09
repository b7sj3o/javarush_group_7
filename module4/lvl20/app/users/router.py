from fastapi import APIRouter, status

from app.users.schemas import UserCreate, UserOut
from app.users import service


router = APIRouter(prefix="/users", tags=["users"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_user(data: UserCreate) -> UserOut: 
    return service.create_user(data)


@router.get("/{user_id}")
async def get_user(user_id: int) -> UserOut: 
    return service.get_user(user_id)


