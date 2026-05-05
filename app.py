import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import json
import os

# -------------------------
# JSON FUNCTIONS
# -------------------------
def load_data(file):
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return []

def save_data(data, file):
    with open(file, "w") as f:
        json.dump(data, f, indent=4, default=str)

# -------------------------
# INIT SESSION STATE
# -------------------------
if "user" not in st.session_state:
    st.session_state.user = None

if "users" not in st.session_state:
    data = load_data("users.json")
    if not data:
        data = [{"username": "admin", "password": "admin123", "role": "admin"}]
        save_data(data, "users.json")
    st.session_state.users = data

if "products" not in st.session_state:
    st.session_state.products = load_data("products.json")

if "sales" not in st.session_state:
    st.session_state.sales = load_data("sales.json")

if "bills" not in st.session_state:
    st.session_state.bills = load_data("bills.json")

if "cart" not in st.session_state:
    st.session_state.cart = []

# -------------------------
# LOGIN
# -------------------------
def login():
    st.title("🔐 Login")

    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        for user in st.session_state.users:
            if user["username"] == u and user["password"] == p:
                st.session_state.user = user
                st.success("Login Success")
                st.rerun()
                return
        st.error("Invalid credentials")

# -------------------------
# SIGNUP
# -------------------------
def signup():
    st.title("🧾 Signup")

    u = st.text_input("Username")
    p = st.text_input("Password")

    if st.button("Create"):
        new_user = {
            "username": u,
            "password": p,
            "role": "user"
        }

        st.session_state.users.append(new_user)
        save_data(st.session_state.users, "users.json")

        st.success("Account created")

# -------------------------
# ADMIN DASHBOARD
# -------------------------
def admin():
    st.title("👨‍💼 ADMIN DASHBOARD")

    menu = st.sidebar.selectbox("Menu", [
        "Inventory",
        "Sales History",
        "Bills",
        "Users",
        "Daily Report",
        "Monthly Report",
        "Graph Dashboard",
        "Logout"
    ])

    # INVENTORY
    if menu == "Inventory":
        st.subheader("📦 Inventory")

        name = st.text_input("Product Name")
        price = st.number_input("Price", min_value=0.0)
        stock = st.number_input("Stock", min_value=0, step=1)
        reorder = st.number_input("Reorder Point", min_value=0, step=1)

        if st.button("Add Product"):
            new_product = {
                "name": name,
                "price": price,
                "stock": int(stock),
                "reorder": int(reorder)
            }

            st.session_state.products.append(new_product)
            save_data(st.session_state.products, "products.json")

            st.success("Product Added")

        for p in st.session_state.products:
            if p["stock"] <= p["reorder"]:
                st.error(f"⚠ LOW STOCK: {p['name']} ({p['stock']})")
            else:
                st.write(p)

    # SALES
    elif menu == "Sales History":
        st.subheader("📊 Sales History")
        st.dataframe(st.session_state.sales)

    # BILLS
    elif menu == "Bills":
        st.subheader("🧾 All Bills")
        for b in st.session_state.bills:
            st.write(b)

    # USERS
    elif menu == "Users":
        st.subheader("👥 Users")
        st.table(st.session_state.users)

    # DAILY REPORT
    elif menu == "Daily Report":
        st.subheader("📅 Daily Report")

        if st.session_state.sales:
            df = pd.DataFrame(st.session_state.sales)
            df["date"] = pd.to_datetime(df["date"])

            daily = df.groupby(df["date"].dt.date)["total"].sum()
            st.bar_chart(daily)

            st.write("Total Sales:", df["total"].sum())
        else:
            st.info("No sales yet")

    # MONTHLY REPORT
    elif menu == "Monthly Report":
        st.subheader("📆 Monthly Report")

        if st.session_state.sales:
            df = pd.DataFrame(st.session_state.sales)
            df["date"] = pd.to_datetime(df["date"])

            monthly = df.groupby(df["date"].dt.to_period("M"))["total"].sum()
            st.bar_chart(monthly)
        else:
            st.info("No data")

    # GRAPH
    elif menu == "Graph Dashboard":
        st.subheader("📊 Sales Graph")

        if st.session_state.sales:
            df = pd.DataFrame(st.session_state.sales)
            df["date"] = pd.to_datetime(df["date"])

            chart = df.groupby(df["date"].dt.date)["total"].sum()

            fig, ax = plt.subplots()
            chart.plot(kind="line", marker="o", ax=ax)
            ax.set_title("Sales Trend")

            st.pyplot(fig)
        else:
            st.info("No data")

    # LOGOUT
    elif menu == "Logout":
        st.session_state.user = None
        st.rerun()

# -------------------------
# USER DASHBOARD
# -------------------------
def user():
    st.title("🛍 USER DASHBOARD")

    menu = st.sidebar.selectbox("Menu", [
        "Shop",
        "Cart",
        "My Bills",
        "Logout"
    ])

    # SHOP
    if menu == "Shop":
        for i, p in enumerate(st.session_state.products):
            st.write(f"{p['name']} | Price: {p['price']} | Stock: {p['stock']}")

            qty = st.number_input(
                "Qty",
                min_value=1,
                max_value=int(p["stock"]) if p["stock"] > 0 else 1,
                value=1,
                key=f"q{i}"
            )

            if st.button(f"Add {p['name']}", key=f"a{i}"):
                st.session_state.cart.append({
                    "product": p["name"],
                    "qty": qty,
                    "price": p["price"]
                })
                st.success("Added to cart")

    # CART
    elif menu == "Cart":
        st.subheader("🛒 Cart")

        total = 0
        for item in st.session_state.cart:
            st.write(item)
            total += item["qty"] * item["price"]

        st.write("💰 Total:", total)

        if st.button("Generate Bill"):
            for item in st.session_state.cart:
                for p in st.session_state.products:
                    if p["name"] == item["product"]:
                        p["stock"] -= item["qty"]

            bill = {
                "user": st.session_state.user["username"],
                "items": st.session_state.cart,
                "total": total,
                "date": str(datetime.now())
            }

            st.session_state.bills.append(bill)
            save_data(st.session_state.bills, "bills.json")

            sale = {
                "user": st.session_state.user["username"],
                "total": total,
                "date": str(datetime.now())
            }

            st.session_state.sales.append(sale)
            save_data(st.session_state.sales, "sales.json")

            save_data(st.session_state.products, "products.json")

            st.success("Bill Generated")
            st.session_state.cart = []

    # MY BILLS
    elif menu == "My Bills":
        for b in st.session_state.bills:
            if b["user"] == st.session_state.user["username"]:
                st.write(b)

    # LOGOUT
    elif menu == "Logout":
        st.session_state.user = None
        st.rerun()

# -------------------------
# MAIN FLOW
# -------------------------
if st.session_state.user is None:
    option = st.sidebar.selectbox("Auth", ["Login", "Signup"])

    if option == "Login":
        login()
    else:
        signup()
else:
    if st.session_state.user["role"] == "admin":
        admin()
    else:
        user()