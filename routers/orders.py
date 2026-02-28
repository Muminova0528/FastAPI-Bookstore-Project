from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import User, Book, Order, OrderItem
from schemas import OrderCreate, OrderOut

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=OrderOut)
def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    # 1) user tekshirish
    user = db.query(User).filter(User.id == order.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not order.items:
        raise HTTPException(status_code=400, detail="Order items empty")

    # 2) order yaratamiz (hozircha total=0)
    new_order = Order(user_id=order.user_id, total_price=0, status="pending")
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    total = 0.0

    # 3) itemlar bo'yicha yuramiz
    for it in order.items:
        if it.quantity <= 0:
            raise HTTPException(status_code=400, detail="Quantity must be > 0")

        book = db.query(Book).filter(Book.id == it.book_id).first()
        if not book:
            raise HTTPException(status_code=404, detail=f"Book not found: {it.book_id}")

        if book.stock < it.quantity:
            raise HTTPException(status_code=400, detail=f"Not enough stock for book_id={it.book_id}")

        # narxni buyurtma vaqtida "muzlatib" qo'yamiz
        line_price = float(book.price)
        total += line_price * it.quantity

        # stock kamaytiramiz
        book.stock -= it.quantity

        # order_item yaratamiz
        oi = OrderItem(
            order_id=new_order.id,
            book_id=book.id,
            quantity=it.quantity,
            price=line_price
        )
        db.add(oi)

    # 4) total_price ni update qilamiz
    new_order.total_price = total
    db.commit()
    db.refresh(new_order)
    return new_order


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order