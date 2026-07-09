from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime
from .database import engine, Base, get_db
from .schemas import MenuItemCreate, MenuItemUpdate, MenuItemResponseData, StandardResponse
from .user_service import *

Base.metadata.create_all(bind=engine)

app = FastAPI()


def format_response_dict(status_code: int, message: str, error: str | None, data: any, path: str):
    current_time = datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")

    formatted_data = None
    if data:
        if isinstance(data, list):
            formatted_data = []
            for item in data:
                formatted_data.append({
                    "id": item.id,
                    "dish_code": item.dish_code,
                    "dish_name": item.dish_name,
                    "calorie_count": item.calorie_count,
                    "price": item.price,
                    "status": item.status
                })
        elif not isinstance(data, dict) and not isinstance(data, bool):
            formatted_data = {
                "id": data.id,
                "dish_code": data.dish_code,
                "dish_name": data.dish_name,
                "calorie_count": data.calorie_count,
                "price": data.price,
                "status": data.status
            }
        elif isinstance(data, dict):
            formatted_data = data

    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": formatted_data,
        "path": path,
        "timestamp": current_time
    }


@app.exception_handler(HTTPException)
def custom_http_exception_handler(request: Request, exc: HTTPException):
    error_phrase = "Bad Request"
    if exc.status_code == 404:
        error_phrase = "Not Found"
    elif exc.status_code == 500:
        error_phrase = "Internal Server Error"

    res_content = format_response_dict(
        status_code=exc.status_code,
        message=exc.detail,
        error=error_phrase,
        data=None,
        path=str(request.url.path)
    )
    return JSONResponse(status_code=exc.status_code, content=res_content)


@app.post("/menu-items", response_model=StandardResponse, status_code=status.HTTP_201_CREATED)
def create_item_endpoint(request: Request, item_in: MenuItemCreate, db: Session = Depends(get_db)):
    new_item = create_menu_item(db, item_in)
    return format_response_dict(
        status_code=status.HTTP_201_CREATED,
        message="Thêm món ăn mới thành công",
        error=None,
        data=new_item,
        path=str(request.url.path)
    )


@app.get("/menu-items", response_model=StandardResponse)
def get_all_items_endpoint(request: Request, db: Session = Depends(get_db)):
    items = get_all_menu_items(db)
    return format_response_dict(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách món ăn thành công",
        error=None,
        data=items,
        path=str(request.url.path)
    )


@app.get("/menu-items/{item_id}", response_model=StandardResponse)
def get_item_detail_endpoint(item_id: int, request: Request, db: Session = Depends(get_db)):
    item = get_menu_item_by_id(db, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found"
        )
    return format_response_dict(
        status_code=status.HTTP_200_OK,
        message="Lấy chi tiết món ăn thành công",
        error=None,
        data=item,
        path=str(request.url.path)
    )


@app.put("/menu-items/{item_id}", response_model=StandardResponse)
def update_item_endpoint(item_id: int, request: Request, item_in: MenuItemUpdate, db: Session = Depends(get_db)):
    updated_item = update_menu_item(db, item_id, item_in)
    return format_response_dict(
        status_code=status.HTTP_200_OK,
        message="Cập nhật món ăn thành công",
        error=None,
        data=updated_item,
        path=str(request.url.path)
    )


@app.delete("/menu-items/{item_id}", response_model=StandardResponse)
def delete_item_endpoint(item_id: int, request: Request, db: Session = Depends(get_db)):
    delete_menu_item(db, item_id)
    return format_response_dict(
        status_code=status.HTTP_200_OK,
        message="Xóa món ăn thành công",
        error=None,
        data=None,
        path=str(request.url.path)
    )
