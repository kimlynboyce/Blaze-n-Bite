import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta
from streamlit_drawable_canvas import st_canvas
from PIL import Image

# 1. RUGGED UI CONFIGURATION
st.set_page_config(page_title="Blaze and Bite POS", layout="wide")
st.markdown("""
    <style>
    .main { background-color: #000000; color: #FFFFFF; }
    [data-testid="stSidebar"] { background-color: #111111; border-right: 2px solid #D32F2F; }
    h1, h2, h3 { color: #FFD700 !important; font-family: 'Impact', sans-serif; }
    .stButton>button { background-color: #D32F2F; color: white; border-radius: 0px; font-weight: bold; width: 100%; border: 1px solid #FFD700; }
    .metric-card { background: #1a1a1a; padding: 15px; border: 1px solid #333; border-left: 5px solid #D32F2F; }
    </style>
""", unsafe_allow_html=True)

# 2. DATA PERSISTENCE
DB_FILE = "blaze_bite_core.json"

def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f: return json.load(f)
    return {
        "inventory": {}, "recipes": {}, "overhead": {"labor":0, "utilities":0, "transport":0},
        "sales": [], "config": {"logo_path": None}
    }

def save_data(data):
    with open(DB_FILE, 'w') as f: json.dump(data, f, indent=4)

data = load_data()

# 3. SIDEBAR NAVIGATION
st.sidebar.title("BLAZE & BITE")
menu = st.sidebar.radio("Go To", ["Dashboard", "Recipe & Production", "Inventory & Costs", "Sales & Receipts", "Collections Calendar"])

# 4. MODULES
if menu == "Inventory & Costs":
    st.header("Raw Ingredients & Overhead")
    col1, col2 = st.columns(2)
    with col1:
        ing_name = st.text_input("Ingredient Name (e.g., Scotch Bonnet)")
        ing_qty = st.number_input("Quantity in Stock (lb/unit)", min_value=0.0)
        ing_price = st.number_input("Total Price Paid ($)", min_value=0.0)
        if st.button("Update Inventory"):
            data["inventory"][ing_name] = {"qty": ing_qty, "price": ing_price, "unit_cost": ing_price/ing_qty if ing_qty > 0 else 0}
            save_data(data)
    
    with col2:
        st.subheader("Monthly Overhead")
        data["overhead"]["labor"] = st.number_input("Labor ($)", value=data["overhead"]["labor"])
        data["overhead"]["utilities"] = st.number_input("Utilities/Gas ($)", value=data["overhead"]["utilities"])
        if st.button("Save Expenses"): save_data(data)

elif menu == "Recipe & Production":
    st.header("Recipe Architect")
    recipe_name = "Blaze and Bite Original"
    if recipe_name not in data["recipes"]: data["recipes"][recipe_name] = {}
    
    selected_ing = st.selectbox("Add Ingredient to Recipe", list(data["inventory"].keys()))
    amt_needed = st.number_input("Amount per Batch", min_value=0.0)
    if st.button("Add to Recipe"):
        data["recipes"][recipe_name][selected_ing] = amt_needed
        save_data(data)
    
    st.table(pd.DataFrame.from_dict(data["recipes"][recipe_name], orient='index', columns=['Amt per Batch']))

elif menu == "Sales & Receipts":
    st.header("New Sale / Receipt Maker")
    c_name = st.text_input("Customer/Business Name")
    c_phone = st.text_input("Phone Number")
    pay_term = st.selectbox("Terms", ["Cash/Paid", "30 Days", "60 Days"])
    
    st.subheader("Authorization (Signature)")
    canvas_result = st_canvas(fill_color="rgba(255, 165, 0, 0.3)", stroke_width=3, stroke_color="#FFD700", background_color="#111", height=150, key="canvas")
    
    if st.button("Finalize Sale & Generate Receipt"):
        due_date = datetime.now() + timedelta(days=int(pay_term.split()[0]) if "Days" in pay_term else 0)
        sale = {
            "customer": c_name, "phone": c_phone, "terms": pay_term, 
            "timestamp": datetime.now().isoformat(), "due_date": due_date.isoformat(),
            "status": "Paid" if "Paid" in pay_term else "Pending"
        }
        data["sales"].append(sale)
        save_data(data)
        st.success(f"Receipt Generated for {c_name}. Due: {due_date.strftime('%Y-%m-%d')}")

elif menu == "Collections Calendar":
    st.header("Debt Management & Collections")
    sales_df = pd.DataFrame(data["sales"])
    if not sales_df.empty:
        sales_df['due_date'] = pd.to_datetime(sales_df['due_date'])
        st.subheader("Upcoming Payments")
        st.dataframe(sales_df[sales_df['status'] == "Pending"][['customer', 'due_date', 'phone']])
        
        # Simple Logic: Highlight overdue
        overdue = sales_df[(sales_df['due_date'] < datetime.now()) & (sales_df['status'] == "Pending")]
        if not overdue.empty:
            st.error(f"ATTENTION: {len(overdue)} Payments are OVERDUE.")

elif menu == "Dashboard":
    st.header("Business Health & Predictions")
    # Prediction Logic
    total_spent = sum(item['price'] for item in data['inventory'].values()) + sum(data['overhead'].values())
    st.markdown(f'<div class="metric-card"><h3>TOTAL EXPENDITURE</h3><h1>${total_spent:,.2f}</h1></div>', unsafe_allow_html=True)
    
    st.info("Stock Prediction: Based on current raw ingredients, you can produce X more batches. (Logic syncing...)")