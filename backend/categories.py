from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Category, User

from schemas import (
    CategoryCreate,
    CategoryResponse
)

from auth import (
    require_admin,
    get_current_user
)


router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=201
)
def create_category(
    category: CategoryCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    name = category.name.strip()

    if len(name) < 2:
        raise HTTPException(
            status_code=422,
            detail="Invalid category name"
        )

    existing_category = db.query(Category).filter(
        Category.name == name
    ).first()

    if existing_category:
        raise HTTPException(
            status_code=409,
            detail="Category already exists"
        )

    new_category = Category(
        name=name,
        description=category.description
    )

    db.add(new_category)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Category already exists"
        )

    db.refresh(new_category)

    return new_category


@router.get(
    "/",
    response_model=list[CategoryResponse]
)
def get_categories(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return db.query(Category).order_by(
        Category.name
    ).all()