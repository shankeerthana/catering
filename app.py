import streamlit as st
import pandas as pd
import json
import os
from PIL import Image, ImageDraw

# ---------- FILE ----------
FILE = "data.json"

def load_data():
    if not os.path.exists(FILE):
        return {"events": [], "bills": []}
    with open(FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------- PAGE ----------
st.set_page_config(page_title="Catering Manager", layout="wide")

menu = st.sidebar.selectbox("Menu", [
    "🏠 Home",
    "🎉 Event Entry",
    "🧾 Bill Book",
    "📜 View Bills",
    "📊 Reports"
])

data = load_data()

# ---------- HOME ----------
if menu == "🏠 Home":
    st.title("🍽️ Sri Sai Catering Services")
    st.write("Welcome to Catering Manager")

# ---------- EVENT ENTRY ----------
elif menu == "🎉 Event Entry":
    st.header("🎉 Event Entry")

    event_name = st.text_input("Event Name")
    date = st.date_input("Event Date")

    income = st.text_input("Customer Payment")
    workers = st.text_input("No of Workers")
    wage = st.text_input("Wage per Worker")
    product_cost = st.text_input("Product Cost")
    gas_cost = st.text_input("Gas Cost")
    transport_cost = st.text_input("Transport Cost")

    if st.button("Calculate Profit", key="event_btn"):
        try:
            income = int(income)
            workers = int(workers)
            wage = int(wage)
            product_cost = int(product_cost)
            gas_cost = int(gas_cost)
            transport_cost = int(transport_cost)

            worker_cost = workers * wage
            total_expense = worker_cost + product_cost + gas_cost + transport_cost
            profit = income - total_expense

            data["events"].append({
                "event": event_name,
                "date": str(date),
                "profit": profit
            })

            save_data(data)

            st.success(f"Profit: ₹{profit}")

        except:
            st.error("Enter valid numbers")

# ---------- BILL BOOK ----------
elif menu == "🧾 Bill Book":
    st.header("🧾 Bill Generator")

    customer = st.text_input("Customer Name")
    mobile = st.text_input("Mobile")

    if "items" not in st.session_state:
        st.session_state["items"] = []

    if st.button("➕ Add Item", key="add_item"):
        st.session_state["items"].append({"item": "", "qty": 1, "price": 0})

    menu_items = []

    for i in range(len(st.session_state["items"])):
        col1, col2, col3 = st.columns(3)

        with col1:
            item = st.text_input(f"Item {i+1}", key=f"item{i}")
        with col2:
            qty = st.number_input(f"Qty {i+1}", min_value=1, key=f"qty{i}")
        with col3:
            price = st.number_input(f"Price {i+1}", step=100, key=f"price{i}")

        total = qty * price

        if item:
            menu_items.append({
                "item": item,
                "qty": qty,
                "price": price,
                "total": total
            })

    if st.button("Generate Bill", key="bill_btn"):

        grand_total = sum(i["total"] for i in menu_items)

        st.subheader("🧾 Bill")
        df = pd.DataFrame(menu_items)
        st.table(df)

        st.success(f"Total: ₹{grand_total}")

        # SAVE BILL
        data["bills"].append({
            "customer": customer,
            "mobile": mobile,
            "items": menu_items,
            "total": grand_total
        })
        save_data(data)

        # CREATE IMAGE
        img = Image.new('RGB', (600, 800), color='white')
        d = ImageDraw.Draw(img)

        y = 20
        d.text((150, y), "Sri Sai Catering", fill="black")
        y += 40

        d.text((20, y), f"Customer: {customer}", fill="black")
        y += 30
        d.text((20, y), f"Mobile: {mobile}", fill="black")
        y += 40

        for i in menu_items:
            text = f"{i['item']} - {i['qty']} x {i['price']} = {i['total']}"
            d.text((20, y), text, fill="black")
            y += 25

        y += 20
        d.text((20, y), f"Total: ₹{grand_total}", fill="black")

        img.save("bill.png")

        with open("bill.png", "rb") as file:
            st.download_button("📥 Download Bill", file, "bill.png")

# ---------- VIEW BILLS ----------
elif menu == "📜 View Bills":
    st.header("📜 Saved Bills")

    if data["bills"]:
        for b in data["bills"]:
            st.markdown("---")
            st.write(f"Customer: {b['customer']}")
            st.write(f"Mobile: {b['mobile']}")

            for i in b["items"]:
                st.write(f"{i['item']} - {i['qty']} x ₹{i['price']}")

            st.success(f"Total: ₹{b['total']}")
    else:
        st.warning("No bills found")

# ---------- REPORTS ----------
elif menu == "📊 Reports":
    st.header("📊 Reports")

    if data["events"]:
        df = pd.DataFrame(data["events"])
# Convert date safely
        # Convert date safely
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

# Remove invalid rows
        df = df.dropna(subset=["date"])

# Now extract
        df["month"] = df["date"].dt.strftime("%B")
        df["year"] = df["date"].dt.year.astype(int)    

        monthly = df.groupby(["year", "month"])["profit"].sum().reset_index()
        monthly.index += 1
        monthly.reset_index(inplace=True)
        monthly.rename(columns={"index": "S.No"}, inplace=True)

        st.subheader("📅 Monthly Report")
        st.table(monthly)

        yearly = df.groupby("year")["profit"].sum().reset_index()
        yearly.index += 1
        yearly.reset_index(inplace=True)
        yearly.rename(columns={"index": "S.No"}, inplace=True)

        st.subheader("📆 Yearly Report")
        st.table(yearly)
    else:
        st.warning("No data available")