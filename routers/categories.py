from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Category
from schemas import CategoryCreate, CategoryOut

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.post("", response_model=CategoryOut)
def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    # name unique bo'lgani uchun tekshirib olamiz
    exists = db.query(Category).filter(Category.name == category.name).first()
    if exists:
        raise HTTPException(status_code=400, detail="Category already exists")

    row = Category(name=category.name, description=category.description)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

@router.get("", response_model=List[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).order_by(Category.id).all()