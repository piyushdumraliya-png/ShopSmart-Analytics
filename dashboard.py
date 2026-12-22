import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR / "src"))

import subprocess
ready = BASE_DIR / "database" / "ready.txt"
if not ready.exists():
    for script in ["database_setup.py", "build_vector_db.py"]:
        subprocess.run([sys.executable, str(BASE_DIR / "src" / script)], check=True)
    ready.write_text("ok")

from hybrid_chatbot import ask_shopsmart
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from pathlib import Path

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="ShopSmart Analytics",
    page_icon="🛍️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "ecommerce.db"


# =====================================
# 2. LOAD DATABASE DATA
# =====================================

@st.cache_data(ttl=60)
def load_data():

    conn = sqlite3.connect(DB_PATH)

    orders = pd.read_sql_query("""
        SELECT
            o.order_id,
            o.customer_id,
            c.customer_name,
            c.city,
            c.state,
            p.product_name,
            p.category,
            o.quantity,
            o.order_amount,
            o.order_date,
            o.status
        FROM orders o
        LEFT JOIN customers c
            ON o.customer_id = c.customer_id
        LEFT JOIN products p
            ON o.product_id = p.product_id
    """, conn)

    products = pd.read_sql_query("""
        SELECT *
        FROM products
    """, conn)

    conn.close()

    orders["order_date"] = pd.to_datetime(
        orders["order_date"],
        errors="coerce"
    )

    return orders, products


orders, products = load_data()


# =====================================
# 3. DASHBOARD HEADER
# =====================================

st.title("🛍️ ShopSmart Analytics Dashboard")

st.caption(
    "E-commerce Business Intelligence & Analytics"
)

st.divider()


# =====================================
# 4. SIDEBAR FILTERS
# =====================================

st.sidebar.title("Dashboard Filters")

statuses = ["All"] + sorted(
    orders["status"].dropna().unique().tolist()
)

selected_status = st.sidebar.selectbox(
    "Order Status",
    statuses
)

cities = ["All"] + sorted(
    orders["city"].dropna().unique().tolist()
)

selected_city = st.sidebar.selectbox(
    "Customer City",
    cities
)

filtered_orders = orders.copy()

if selected_status != "All":
    filtered_orders = filtered_orders[
        filtered_orders["status"] == selected_status
    ]

if selected_city != "All":
    filtered_orders = filtered_orders[
        filtered_orders["city"] == selected_city
    ]


# =====================================
# 5. KPI METRICS
# =====================================

total_orders = filtered_orders["order_id"].nunique()

total_revenue = filtered_orders.loc[
    filtered_orders["status"] == "Delivered",
    "order_amount"
].sum()

total_customers = filtered_orders[
    "customer_id"
].nunique()

total_products = products["product_id"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Orders",
    f"{total_orders:,}"
)

col2.metric(
    "Delivered Revenue",
    f"₹{total_revenue:,.0f}"
)

col3.metric(
    "Customers",
    f"{total_customers:,}"
)

col4.metric(
    "Products",
    f"{total_products:,}"
)

st.divider()


# =====================================
# 6. SALES ANALYTICS
# =====================================

st.subheader("📈 Sales Analytics")

delivered = filtered_orders[
    filtered_orders["status"] == "Delivered"
].copy()

monthly_sales = delivered.dropna(
    subset=["order_date"]
).copy()

monthly_sales["Month"] = (
    monthly_sales["order_date"].dt.to_period("M").astype(str)
)

monthly_sales = monthly_sales.groupby(
    "Month", as_index=False
)["order_amount"].sum()

if not monthly_sales.empty:

    fig = px.line(
        monthly_sales,
        x="Month",
        y="order_amount",
        markers=True,
        title="Monthly Revenue"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:
    st.info("No delivered sales data available.")


# =====================================
# 7. TOP SELLING PRODUCTS
# =====================================

st.subheader("🏆 Top Selling Products")

top_products = (
    delivered.groupby("product_name")["quantity"]
    .sum()
    .reset_index()
    .sort_values("quantity", ascending=False)
    .head(10)
)

if not top_products.empty:

    fig = px.bar(
        top_products,
        x="product_name",
        y="quantity",
        title="Top 10 Products by Units Sold"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:
    st.info("No product sales available.")


# =====================================
# 8. CUSTOMER ANALYTICS
# =====================================

st.subheader("👥 Customer Analytics")

customer_data = (
    filtered_orders.groupby(
        ["customer_name", "city"],
        as_index=False
    )
    .agg(
        Total_Orders=("order_id", "nunique"),
        Total_Spending=(
            "order_amount",
            lambda x: x[
                filtered_orders.loc[
                    x.index, "status"
                ] == "Delivered"
            ].sum()
        )
    )
    .sort_values("Total_Orders", ascending=False)
)

left, right = st.columns(2)

with left:

    st.write("Top 10 Customers")

    st.dataframe(
        customer_data.head(10),
        use_container_width=True,
        hide_index=True
    )

with right:

    city_data = (
        filtered_orders.groupby("city")["order_id"]
        .nunique()
        .reset_index(name="Total Orders")
        .sort_values("Total Orders", ascending=False)
        .head(10)
    )

    fig = px.bar(
        city_data,
        x="city",
        y="Total Orders",
        title="City-wise Orders"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================
# 9. ORDER STATUS ANALYTICS
# =====================================

st.subheader("📦 Order Status Analytics")

status_data = (
    filtered_orders["status"]
    .value_counts()
    .reset_index()
)

status_data.columns = ["Status", "Orders"]

if not status_data.empty:

    fig = px.pie(
        status_data,
        names="Status",
        values="Orders",
        hole=0.4,
        title="Order Status Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================
# 10. INVENTORY ANALYTICS
# =====================================

st.subheader("📋 Product Inventory")

inventory = (
    products.groupby(
        ["product_name", "category"],
        as_index=False
    )["stock"].sum()
    .sort_values("stock")
)

st.dataframe(
    inventory,
    use_container_width=True,
    hide_index=True
)


# =====================================
# 11. COMPLETE ORDER DETAILS
# =====================================

st.subheader("🧾 Complete Order Details")

st.dataframe(
    filtered_orders.sort_values(
        "order_date",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "ShopSmart AI | E-commerce RAG Project"
)

# =====================================
# 12. AI CHATBOT INTEGRATION
# =====================================

st.divider()

st.header("🤖 ShopSmart AI Assistant")

st.write(
    "Ask anything about sales, customers, products "
    "or company policies."
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("route"):
            st.caption(
                f"Detected Route: {message['route']}"
            )

        if message.get("sources"):

            with st.expander("View Sources"):

                for source in message["sources"]:
                    st.write("📄", source)


# Chat input
user_question = st.chat_input(
    "Ask ShopSmart AI anything..."
)

if user_question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("ShopSmart AI is thinking..."):

            try:

                result = ask_shopsmart(user_question)

                answer = result["answer"]
                route = result["route"]
                sources = result["sources"]

                st.markdown(answer)

                st.caption(
                    f"Detected Route: {route}"
                )

                if sources:

                    with st.expander("View Sources"):

                        for source in sources:
                            st.write("📄", source)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "route": route,
                    "sources": sources
                })

            except Exception as error:

                error_message = (
                    f"Sorry, something went wrong: {error}"
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })


# Clear Chat Button
if st.button("🗑️ Clear Chat"):

    st.session_state.messages = []
    st.rerun()