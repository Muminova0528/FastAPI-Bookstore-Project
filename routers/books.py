from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Book
from schemas import BookCreate, BookOut

router = APIRouter(prefix="/books", tags=["Books"])

@router.post("", response_model=BookOut)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    row = Book(
        title=book.title,
        author=book.author,
        price=book.price,
        stock=book.stock,
        category_id=book.category_id
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

@router.get("", response_model=List[BookOut])
def list_books(db: Session = Depends(get_db)):
    return db.query(Book).order_by(Book.id).all()