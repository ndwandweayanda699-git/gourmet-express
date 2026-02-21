import streamlit as st
import pandas as pd
from datetime import datetime

# --- SYSTEM CONFIGURATION ---
st.set_page_config(page_title="Gourmet Express", page_icon="🍔", layout="wide")

# Initialize Session States (The "Bank Vault" for our temporary data)
if 'orders' not in st.session_state:
    st.session_state.orders = []
if 'inventory' not in st.session_state:
    st.session_state.inventory = {
        "Classic Burger": 30.00,
        "Cheese Pizza": 20.00,
        "Greek Salad": 5.00,
        "Iced Coffee": 45.00
    }

# --- NAVIGATION ---
st.sidebar.title("🍱 Gourmet Express")
role = st.sidebar.radio("Switch View", ["Customer Menu", "Kitchen Display", "Admin Dashboard"])

# --- MODULE 1: CUSTOMER MENU ---
if role == "Customer Menu":
    st.header("🍽️ Today's Menu")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Select Items")
        # Display items and allow selection
        selected_items = []
        for item, price in st.session_state.inventory.items():
            qty = st.number_input(f"{item} (R{price})", min_value=0, step=1, key=item)
            if qty > 0:
                selected_items.append({"Item": item, "Qty": qty, "Price": price * qty})

    with col2:
        st.subheader("🛒 Your Order")
        if selected_items:
            order_df = pd.DataFrame(selected_items)
            total = order_df['Price'].sum()
            tax = total * 0.15  # 15% VAT

            st.table(order_df)
            st.write(f"**Subtotal:** R{total:.2f}")
            st.write(f"**VAT (15%):** R{tax:.2f}")
            st.divider()
            st.write(f"### **Total: R{total + tax:.2f}**")

            table_num = st.text_input("Table Number", placeholder="e.g., 5")

            if st.button("Place Order"):
                new_order = {
                    "ID": len(st.session_state.orders) + 1,
                    "Table": table_num,
                    "Details": selected_items,
                    "Total": total + tax,
                    "Status": "Pending",
                    "Time": datetime.now().strftime("%H:%M")
                }
                st.session_state.orders.append(new_order)
                st.success("Order sent to kitchen!")
        else:
            st.info("Your cart is empty.")

# --- MODULE 2: KITCHEN DISPLAY ---
elif role == "Kitchen Display":
    st.header("👨‍🍳 Live Kitchen Feed")
    if not st.session_state.orders:
        st.write("No active orders.")
    else:
        for idx, order in enumerate(st.session_state.orders):
            if order["Status"] != "Completed":
                with st.expander(f"Order #{order['ID']} - Table {order['Table']} ({order['Time']})"):
                    for item in order["Details"]:
                        st.write(f"- {item['Qty']}x {item['Item']}")
                    if st.button("Mark as Ready", key=f"btn_{idx}"):
                        st.session_state.orders[idx]["Status"] = "Completed"
                        st.rerun()

# --- MODULE 3: ADMIN DASHBOARD ---
elif role == "Admin Dashboard":
    st.header("📈 Business Insights")
    if st.session_state.orders:
        df = pd.DataFrame(st.session_state.orders)

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Orders", len(df))
        m2.metric("Total Revenue", f"R{df['Total'].sum():.2f}")
        m3.metric("Completed", len(df[df["Status"] == "Completed"]))

        st.subheader("Recent Transactions")
        st.dataframe(df[["ID", "Table", "Total", "Status", "Time"]], use_container_width=True)
    else:
        st.info("No data available yet.")
import streamlit as st
import qrcode
from io import BytesIO

# --- Add to existing navigation ---
role = st.sidebar.radio("Switch View", ["Customer Menu", "Admin Dashboard", "QR Manager"])

# --- NEW MODULE: QR MANAGER ---
if role == "QR Manager":
    st.header("🖨️ Table QR Code Generator")
    table_id = st.text_input("Enter Table Number", placeholder="e.g., Table-05")

    # URL structure allows passing table info
    base_url = "https://your-restaurant-app.streamlit.app/"

    if st.button("Generate"):
        if table_id:
            # Generate QR code using qrcode library
            img = qrcode.make(f"{base_url}?table={table_id}")
            buf = BytesIO()
            img.save(buf, format="PNG")

            st.image(buf, caption=f"Scan for {table_id}")
            st.download_button("Download", buf.getvalue(), f"QR_{table_id}.png")
