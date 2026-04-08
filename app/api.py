
from typing import List
from fastapi import FastAPI, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.db_orm import get_db_session
from app.models import UserORM



from app.db import get_db
#from app.users import get_users_filtered 

from app.users.service import get_users, create_users_table, get_user_by_id, upsert_user, update_user_by_id, delete_user_by_id

from app.schemas import (
    DeleteUserResponse,
    UserCreate,
    UserResponse,
    UserUpdate,
)

app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_users_table()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/users", response_model=List[UserResponse])
def list_users(
    email: str = None,
    city: str = None,
    name: str = None,
    conn=Depends(get_db)
):
    return get_users(conn, email=email, city=city, name=name)

@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, conn=Depends(get_db)):
    user = get_user_by_id(conn, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return user

@app.post("/users", response_model=UserResponse, status_code=status.HTTP_200_OK)
def create_user(user: UserCreate, conn=Depends(get_db)):
    try:
        return upsert_user(conn, user.name, user.email, user.city)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.patch("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user: UserUpdate, conn=Depends(get_db)):
    if user.name is None and user.city is None:
        raise HTTPException(status_code=400, detail="No fields to update")
    try:
        updated = update_user_by_id(
            conn, 
            user_id,
            name=user.name,
            city=user.city
        )

        if updated is None:
            raise HTTPException(status_code=404, detail="User not found or no fields provided")

        return updated
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/users/{user_id}", response_model=DeleteUserResponse)
def delete_user(user_id: int, conn=Depends(get_db)):
    deleted_id = delete_user_by_id(conn, user_id)
    
    if deleted_id is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    return  {"message": "User deleted"}

@app.get("/orm-users")
def list_orm_users(db: Session = Depends(get_db_session)):
    users = db.query(UserORM).order_by(UserORM.id).all()

    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "city": u.city,
        }
        for u in users
    ]

@app.post("/orm-users")
def create_orm_user(db: Session = Depends(get_db_session)):
    user = UserORM(
        name="Test ORM",
        email="test-orm@test.com",
        city="Madrid",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "id": user.id,
        "name": user.name,
    }