import json
import os

FILE = "data.json"

def load_data():
    if not os.path.exists(FILE):
        return {"products": [], "events": []}
    with open(FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)

def add_product(name, qty, price):
    data = load_data()
    data["products"].append({
        "name": name,
        "quantity": qty,
        "price": price
    })
    save_data(data)

def add_event(name, income, worker_cost, product_cost):
    data = load_data()
    profit = income - (worker_cost + product_cost)

    data["events"].append({
        "event": name,
        "income": income,
        "worker_cost": worker_cost,
        "product_cost": product_cost,
        "profit": profit
    })

    save_data(data)
    return profit