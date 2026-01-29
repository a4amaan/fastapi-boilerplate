from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional
import uvicorn

from database import get_db, engine
from models import Base, User
from schemas import UserCreate, UserUpdate, UserResponse, UserList
from crud import UserCRUD

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FastAPI CRUD Application",
    description="A high-quality FastAPI CRUD application with SQLite",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


@app.get("/", tags=["Root"])
async def root():
    return {"message": "Welcome to FastAPI CRUD Application"}


@app.post("/users/", response_model=UserResponse, status_code=201, tags=["Users"])
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user.
    """
    crud = UserCRUD(db)
    
    if crud.user_exists(email=user.email):
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    if crud.user_exists(username=user.username):
        raise HTTPException(
            status_code=400,
            detail="Username already taken"
        )
    
    return crud.create_user(user)


@app.get("/users/", response_model=UserList, tags=["Users"])
async def get_users(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search in username, full name, or email"),
    db: Session = Depends(get_db)
):
    """
    Retrieve users with pagination and search functionality.
    """
    crud = UserCRUD(db)
    skip = (page - 1) * size
    
    users = crud.get_users(skip=skip, limit=size, search=search)
    total = crud.get_total_users(search=search)
    
    return UserList(
        users=users,
        total=total,
        page=page,
        size=size
    )


@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific user by ID.
    """
    crud = UserCRUD(db)
    user = crud.get_user(user_id)
    
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    return user


@app.put("/users/{user_id}", response_model=UserResponse, tags=["Users"])
async def update_user(
    user_id: int, 
    user_update: UserUpdate, 
    db: Session = Depends(get_db)
):
    """
    Update a user's information.
    """
    crud = UserCRUD(db)
    
    existing_user = crud.get_user(user_id)
    if not existing_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    if user_update.email and crud.user_exists(email=user_update.email):
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    if user_update.username and crud.user_exists(username=user_update.username):
        raise HTTPException(
            status_code=400,
            detail="Username already taken"
        )
    
    updated_user = crud.update_user(user_id, user_update)
    return updated_user


@app.delete("/users/{user_id}", tags=["Users"])
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Delete a user.
    """
    crud = UserCRUD(db)
    
    if not crud.delete_user(user_id):
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    
    return JSONResponse(
        status_code=200,
        content={"message": "User deleted successfully"}
    )


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy", "service": "FastAPI CRUD Application"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
