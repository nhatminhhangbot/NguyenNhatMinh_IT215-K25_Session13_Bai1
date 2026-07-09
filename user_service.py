from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from .models import MenuItem
from .schemas import MenuItemCreate, MenuItemUpdate


def get_all_menu_items(db: Session):
    return db.query(MenuItem).all()


def get_menu_item_by_id(db: Session, item_id: int):
    return db.query(MenuItem).filter(MenuItem.id == item_id).first()


def create_menu_item(db: Session, item_in: MenuItemCreate):
    existing_item = db.query(MenuItem).filter(
        MenuItem.dish_code == item_in.dish_code).first()
    if existing_item:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã món ăn đã tồn tại trên hệ thống"
        )

    new_item = MenuItem(**item_in.model_dump())
    try:
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return new_item
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống khi thêm món ăn"
        )


def update_menu_item(db: Session, item_id: int, item_in: MenuItemUpdate):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )

    existing_code = db.query(MenuItem).filter(
        MenuItem.dish_code == item_in.dish_code,
        MenuItem.id != item_id
    ).first()
    if existing_code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã món ăn này đã được sử dụng bởi món ăn khác"
        )

    try:
        update_data = item_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_item, key, value)
        db.commit()
        db.refresh(db_item)
        return db_item
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống khi cập nhật món ăn"
        )


def delete_menu_item(db: Session, item_id: int):
    db_item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )

    try:
        db.delete(db_item)
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi hệ thống khi xóa món ăn"
        )
