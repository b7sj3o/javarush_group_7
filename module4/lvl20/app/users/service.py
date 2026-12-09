from fastapi import HTTPException

from app.users.schemas import UserCreate, UserOut
from app.users.errors import UserAlreadyExists, UserNotFound


users: dict[int, UserOut] = {
    1: UserOut(id=1, name="Оля", email="olia@example.com"),
    2: UserOut(id=2, name="Тарас", email="taras@example.com"),
}

def create_user(data: UserCreate) -> UserOut:
    if any(data.email == user.email for user in users.values()):
        raise UserAlreadyExists()
    
    user = UserOut(id=list(users.keys())[-1]+1, **data.model_dump())
    users[user.id] = user
    
    return user
    

def get_user(user_id: int) -> UserOut:
    user = users.get(user_id)
    
    if user is None:
        raise UserNotFound(f"Користувача з id={user_id} не знайдено")
    
    return user