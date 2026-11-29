# practice
from typing import TypedDict

from fastapi import FastAPI, HTTPException


class Order(TypedDict):
    id: str
    customer: str
    total: int
    status: str

app = FastAPI(title="Noor Foods Orders API")

@app.get("/")
def read_root() -> dict[str, str]:
    return {"app":"Noor Foods Orders API", "docs": "/docs"}

# 1. A health check. Add a route GET /health that returns {"status": "ok"}. 
# Deployment platforms and monitoring tools call a route like this to check your app is alive. 
# Check it in the browser and on the docs page.
# -----------------------------------------------------------------------------------------------

@app.get("/health")
def checkHealth()-> dict[str, str]:
    return {"status": "ok"}

# 2. A list. Add a route GET /products that returns a list of three Noor Foods products, 
# each a dictionary with name and price. What return type should the function have? 
# What does the docs page show for it?

@app.get("/products")
def readProducts() -> list[dict[str, int]]:
    return [{"oil": 1000}, {"sugar": 500}, {"rice": 400}]

# 3. Break it. Change the path of /health to health, without the slash, and save.
# What happens in the terminal? Put the slash back.
# 127.0.0.1:54330 - "GET /health HTTP/1.1" 404
# without slash it wasnt calling the api on browser, output was like a dict
# detail: not found


# Routes and Parameters
# --------------------------------------------------------------------------------

ORDERS: dict[str, Order] = {
    "A101": {
        "id": "A101",
        "customer": "Noor Foods",
        "total": 4500,
        "status": "pending",
    },
    "A102": {
        "id": "A102",
        "customer": "Bilal Traders",
        "total": 12800,
        "status": "delivered",
    },
    "A103": {
        "id": "A103",
        "customer": "Karachi Crafts",
        "total": 2300,
        "status": "pending",
    },
}

# @app.get("/orders")
# def readOrders() -> list[dict]:
#     return list(ORDERS.values())

@app.get("/orders/{order_id}")
def readOrderIds(order_id: str) -> dict:
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail=f"{order_id} not found")
    return ORDERS[order_id]

# @app.get("/orders")
# def settingLimits(limit: int=10) -> list[dict]:
#     return list(ORDERS.values())[:limit]

# 1. Filter by customer. Add an optional customer query parameter to 
# GET /orders that returns only that customer's orders. Make it ignore capital letters, 
# so ?customer=noor foods finds Noor Foods.

@app.get("/orders")
def read_orders(customer: str | None = None) -> list[dict]:
    orders = list(ORDERS.values())
    newOrders = []
    if customer is None:
        return orders
    
    for order in orders:
        lowered = order["customer"].lower()
        if lowered == customer.lower():
            newOrders.append(order)

    if not newOrders:
        raise HTTPException(status_code=400, detail=f"{customer} not found")
    
    return newOrders

# 2. Orders above a total. Add an optional min_total query parameter, an int, 
# that returns only orders with a total of at least that amount. 
# Check that ?min_total=4500 includes A101 and that ?min_total=lots gives a 422. 
# Check that it works together with status.

@app.get("/orderstotal")
def minTotal(status: str | None = None, min_total: int | None = None) -> list[dict]:
    orders = list(ORDERS.values())
    totals = []

    for order in orders:
        if status is not None and order["status"].lower() != status.lower():
            continue
        if min_total is not None and order["total"] < min_total:
            continue
        totals.append(order)

    return totals

# 3. A customer's orders. Add a route GET /customers/{name}/orders that returns all orders for one customer. 
# If the customer has no orders, return a 404 with a message that names the customer. 
# When would you use this route instead of GET /orders?customer=...?
