from fastapi import FastAPI, Query, HTTPException, Response
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

menu = [
    {"id": 1, "name": "Pizza", "price": 200, "category": "Food", "is_available": True},
    {"id": 2, "name": "Burger", "price": 120, "category": "Food", "is_available": True},
    {"id": 3, "name": "Coke", "price": 50, "category": "Drink", "is_available": True},
    {"id": 4, "name": "Pasta", "price": 180, "category": "Food", "is_available": False},
]

orders = []
cart = []
order_counter = 1

def find_item(item_id):
    for item in menu:
        if item["id"] == item_id:
            return item
    return None

def calculate_total(price, qty):
    return price * qty

class OrderRequest(BaseModel):
    customer_name: str = Field(..., min_length=2)
    item_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0, le=10)
    address: str = Field(..., min_length=5)

@app.get("/")
def home():
    return {"message": "Welcome to Food Delivery App"}

@app.get("/menu")
def get_menu():
    return {"menu": menu, "total": len(menu)}

@app.get("/menu/summary")
def summary():
    return {
        "total": len(menu),
        "available": sum(i["is_available"] for i in menu)
    }

@app.get("/menu/{item_id}")
def get_item(item_id: int):
    item = find_item(item_id)
    if not item:
        raise HTTPException(404, "Item not found")
    return item

@app.get("/orders")
def get_orders():
    return {"orders": orders}

@app.post("/orders")
def create_order(data: OrderRequest):
    global order_counter

    item = find_item(data.item_id)
    if not item:
        raise HTTPException(404, "Item not found")

    if not item["is_available"]:
        raise HTTPException(400, "Item not available")

    total = calculate_total(item["price"], data.quantity)

    order = {
        "order_id": order_counter,
        "customer": data.customer_name,
        "item": item["name"],
        "total": total
    }

    orders.append(order)
    order_counter += 1

    return order

@app.get("/menu/filter")
def filter_menu(category: Optional[str] = None, max_price: Optional[int] = None):
    result = menu
    if category is not None:
        result = [i for i in result if i["category"] == category]
    if max_price is not None:
        result = [i for i in result if i["price"] <= max_price]
    return result

@app.post("/menu")
def add_item(item: dict, response: Response):
    item["id"] = len(menu) + 1
    menu.append(item)
    response.status_code = 201
    return item

@app.put("/menu/{item_id}")
def update_item(item_id: int, price: Optional[int] = None):
    item = find_item(item_id)
    if not item:
        raise HTTPException(404, "Not found")

    if price:
        item["price"] = price
    return item

@app.delete("/menu/{item_id}")
def delete_item(item_id: int):
    item = find_item(item_id)
    if not item:
        raise HTTPException(404, "Not found")

    menu.remove(item)
    return {"message": "Deleted"}

@app.post("/cart/add")
def add_cart(item_id: int, quantity: int = 1):
    item = find_item(item_id)
    if not item:
        raise HTTPException(404, "Not found")

    cart.append({"item": item["name"], "qty": quantity})
    return {"cart": cart}

@app.get("/cart")
def get_cart():
    return cart

@app.post("/cart/checkout")
def checkout():
    if not cart:
        raise HTTPException(400, "Cart empty")

    total = 0
    for c in cart:
        for m in menu:
            if m["name"] == c["item"]:
                total += m["price"] * c["qty"]

    cart.clear()
    return {"total": total}

@app.get("/menu/search")
def search(keyword: str):
    return [i for i in menu if keyword.lower() in i["name"].lower()]

@app.get("/menu/sort")
def sort(order: str = "asc"):
    return sorted(menu, key=lambda x: x["price"], reverse=(order == "desc"))

@app.get("/menu/page")
def paginate(page: int = 1, limit: int = 2):
    start = (page - 1) * limit
    return menu[start:start + limit]

@app.get("/menu/browse")
def browse(keyword: Optional[str] = None):
    result = menu
    if keyword:
        result = [i for i in result if keyword.lower() in i["name"].lower()]
    return result