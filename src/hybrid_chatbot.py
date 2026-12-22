
import sqlite3
import chromadb
import requests

from pathlib import Path

# =====================================
# 1. CONFIGURATION
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "ecommerce.db"
CHROMA_PATH = BASE_DIR / "database" / "chroma_db"

OLLAMA_URL = "http://localhost:11434"

LLM_MODEL = "qwen2.5:3b"
EMBEDDING_MODEL = "nomic-embed-text"


# =====================================
# 2. DATABASE CONNECTION
# =====================================

def get_db_connection():

    return sqlite3.connect(DB_PATH)


# =====================================
# 3. CONNECT TO CHROMADB
# =====================================

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_collection(
    name="shopsmart_policies"
)

print("SQLite and ChromaDB connected!")


# =====================================
# 4. QUESTION ROUTER
# =====================================

def route_question(question):

    q = question.lower()

    # Customer and Order Analytics
    customer_keywords = [
        "customer",
        "customers",
        "who placed",
        "each customer",
        "per customer",
        "customer wise",
        "customer-wise",
        "top customer",
        "most orders",
        "order history",
        "orders from",
        "કયા ગ્રાહક",
        "ગ્રાહક"
    ]

    if any(word in q for word in customer_keywords):
        return "customer"
    sql_keywords = [
      
        "who placed",
        "who ordered",
        "order history",
        "each customer",
        "per customer",
        "customer wise",
        "customer-wise",
        "top customer",
        "most orders",
        "orders from",
        "when did",
        "which city",        
        "revenue",
        "sales",
        "selling",
        "sold",
        "product",
        "products",
        "order",
        "orders",
        "customer",
        "customers",
        "city",
        "cities",
        "stock",
        "inventory",
        "total",
        "top",
        "timing",
        "amount",
        "quantity",
        "date",
        "price",
        "amount",
        "stock",
        "laptop",
        "mobile",
        "headphones",
        "camera",
        "television",
        "refrigerator",
        "washing machine",
        "microwave",
        "oven",


        
    ]

    policy_keywords = [
        "return",
        "refund",
        "shipping",
        "delivery",
        "cancel",
        "cancellation",
        "policy",
        "policies",
        "support",
        "warranty",
        "guarantee",
        "exchange",
        "replacement",
        "terms",
        "conditions",
        "timing",
        "process",  
        " Employee Code of Conduct",
        " Company Introduction",
        " Employee Code of Conduct",
        " Working Hours & Attendance",
        
    ]

    sql_match = any(word in q for word in sql_keywords)
    policy_match = any(word in q for word in policy_keywords)

    if sql_match and policy_match:
        return "hybrid"

    if sql_match:
        return "sql"

    if policy_match:
        return "rag"

    return "rag"


def customer_order_analytics(question):

    q = question.lower()

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get all customer names and cities
    cursor.execute("""
    SELECT customer_name, city, state
    FROM customers
    """)

    customer_records = cursor.fetchall()

    matched_customer = next(
        (
            name
            for name, city, state in customer_records
            if name.lower() in q
        ),
        None
    )

    matched_city = next(
        (
            city
            for name, city, state in customer_records
            if city.lower() in q
        ),
        None
    )

    matched_state = next(
        (
            state
            for name, city, state in customer_records
            if state.lower() in q
        ),
        None
    )
    

    # =================================
    # 1. CUSTOMER-WISE ORDER SUMMARY
    # =================================

    if "each customer" in q or "per customer" in q or "customer wise" in q or "customer-wise" in q or "top customer" in q or "most orders" in q:

        cursor.execute("""
            SELECT
                c.customer_name,
                c.city,
                c.state,
                COUNT(o.order_id),
                COALESCE(SUM(o.order_amount), 0),
                MAX(o.order_date)
            FROM customers c
            LEFT JOIN orders o
                ON c.customer_id = o.customer_id
            GROUP BY c.customer_id
            ORDER BY COUNT(o.order_id) DESC
            LIMIT 20
        """)

        rows = cursor.fetchall()

        answer = "CUSTOMER-WISE ORDER SUMMARY:\n"

        for name, city, state, count, amount, last_date in rows:

            answer += (
                f"\nCustomer: {name}\n"
                f"Location: {city}, {state}\n"
                f"Total Orders: {count}\n"
                f"Total Spending: ₹{amount:,.2f}\n"
                f"Last Order Date: {last_date}\n"
            )

    # =================================
    # 2. CITY-WISE ORDERS
    # =================================
    elif matched_city or matched_state:

        cursor.execute("""
            SELECT
                c.customer_name,
                c.city,
                c.state,
                o.order_id,
                o.order_date,
                o.order_amount,
                o.status
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            WHERE LOWER(c.city) = LOWER(?)
               OR LOWER(c.state) = LOWER(?)
            ORDER BY o.order_date DESC
        """, (matched_city or "", matched_state or ""))

        rows = cursor.fetchall()
        location = matched_city or matched_state
        answer = f"ORDERS FROM {location}:\n"

        for name, city, state, order_id, date, amount, status in rows:
            answer += (
                f"\nCustomer: {name}\n"
                f"Location: {city}, {state}\n"
                f"Order ID: {order_id}\n"
                f"Order Date: {date}\n"
                f"Amount: ₹{amount:,.2f}\n"
                f"Status: {status}\n"
            )

        answer += f"\nTotal Orders: {len(rows)}"

    # 3. SPECIFIC CUSTOMER ORDER HISTORY
    elif matched_customer:
        cursor.execute("""
            SELECT
                c.customer_name,
                c.city,
                c.state,
                o.order_id,
                p.product_name,
                o.quantity,
                o.order_amount,
                o.order_date,
                o.status
            FROM customers c
            JOIN orders o
                ON c.customer_id = o.customer_id
            LEFT JOIN products p
                ON o.product_id = p.product_id
            WHERE LOWER(c.customer_name) = LOWER(?)
            ORDER BY o.order_date DESC
        """, (matched_customer,))

        rows = cursor.fetchall()
        answer = f"ORDER HISTORY OF {matched_customer}:\n"

        for name, city, state, order_id, product, quantity, amount, date, status in rows:
            answer += (
                f"\nCustomer: {name}\n"
                f"Location: {city}, {state}\n"
                f"Order ID: {order_id}\n"
                f"Product: {product}\n"
                f"Quantity: {quantity}\n"
                f"Amount: ₹{amount:,.2f}\n"
                f"Date: {date}\n"
                f"Status: {status}\n"
            )

        if rows:
            answer += f"\nTotal Orders: {len(rows)}"
        else:
            answer = "This customer has no orders."

    # 4. ALL CUSTOMER ORDER DETAILS
    else:
        cursor.execute("""
            SELECT
                c.customer_name,
                c.city,
                c.state,
                COUNT(o.order_id),
                MAX(o.order_date)
            FROM customers c
            LEFT JOIN orders o
                ON c.customer_id = o.customer_id
            GROUP BY c.customer_id, c.customer_name, c.city, c.state
            ORDER BY c.customer_name
        """)

        rows = cursor.fetchall()
        answer = "CUSTOMER ORDER DETAILS:\n"

        for name, city, state, count, last_date in rows:
            answer += (
                f"\nCustomer: {name}\n"
                f"City: {city}, {state}\n"
                f"Total Orders: {count}\n"
                f"Last Order: {last_date or 'No orders'}\n"
            )

    conn.close()
    return answer

# =====================================
# 5. SQL ANALYTICS
# =====================================


def sql_analytics(question):

    q = question.lower()

    conn = get_db_connection()
    cursor = conn.cursor()

    
    # 1. Product-specific stock

    if "stock" in q or "inventory" in q:

        # Get all product names from database
        cursor.execute("""
            SELECT DISTINCT product_name
            FROM products
        """)

        product_names = [
            row[0] for row in cursor.fetchall()
        ]

        # Normalize question and product names
        normalized_question = q.lower()

        # Find exact product names mentioned in question
        matched_products = [
            name for name in product_names
            if name.lower() in normalized_question
        ]

        # If exact product name is not found,
        # match category words such as laptop
        if not matched_products:

            search_words = [
                word for word in q.split()
                if word not in [
                    "how", "many", "is", "are",
                    "the", "available", "stock",
                    "inventory", "of", "what"
                ]
            ]

            matched_products = [
                name for name in product_names
                if any(
                    word in name.lower()
                    for word in search_words
                )
            ]

        if matched_products:

            placeholders = ",".join(
                "?" for _ in matched_products
            )

            cursor.execute(f"""
                SELECT
                    product_name,
                    SUM(stock) AS total_stock
                FROM products
                WHERE product_name IN ({placeholders})
                GROUP BY product_name
            """, matched_products)

            rows = cursor.fetchall()

            answer = "Product Stock Availability:\n"

            for name, stock in rows:
                answer += (
                    f"{name}: {stock} units available\n"
                )

        else:
            answer = "Product not found in inventory."


    # 2. Total Revenue
    elif "revenue" in q or "આવક" in q:

        cursor.execute("""
            SELECT SUM(order_amount)
            FROM orders
            WHERE status = 'Delivered'
        """)

        result = cursor.fetchone()[0] or 0

        answer = f"Total delivered revenue: ₹{result:,.2f}"

    # 3. Top Selling Products
    elif "top" in q or "selling" in q:

        cursor.execute("""
            SELECT p.product_name,
                   SUM(o.quantity) AS total_sold
            FROM orders o
            JOIN products p
            ON o.product_id = p.product_id
            WHERE o.status = 'Delivered'
            GROUP BY p.product_id
            ORDER BY total_sold DESC
            LIMIT 5
        """)

        rows = cursor.fetchall()

        answer = "Top 5 Selling Products:\n"

        for name, quantity in rows:
            answer += f"{name}: {quantity} units sold\n"

    # 4. Total Orders
    elif "order" in q:

        cursor.execute("""
            SELECT COUNT(*) FROM orders
        """)

        answer = f"Total orders: {cursor.fetchone()[0]}"

    # 5. Total Customers
    elif "customer" in q:

        cursor.execute("""
            SELECT COUNT(*) FROM customers
        """)

        answer = f"Total customers: {cursor.fetchone()[0]}"

    else:
        answer = "This business query is not supported yet."

    conn.close()

    return answer



# =====================================
# 6. RAG RETRIEVAL
# =====================================

def create_embedding(question):

    response = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={
            "model": EMBEDDING_MODEL,
            "input": question
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["embeddings"][0]


def retrieve_policy(question):

    embedding = create_embedding(question)

    results = collection.query(
        query_embeddings=[embedding],
        n_results=min(3, collection.count()),
        include=["documents", "metadatas"]
    )

    documents = []

    for doc, metadata in zip(
        results["documents"][0],
        results["metadatas"][0]
    ):

        documents.append({
            "text": doc,
            "source": metadata["source"],
            "page": metadata["page"]
        })

    return documents


# =====================================
# 7. GENERATE AI ANSWER
# =====================================

def generate_ai_answer(question, context):

    prompt = f"""
You are ShopSmart's AI business assistant.

Answer the user's question using ONLY the
provided information.

Rules:
1. Do not invent information.
2. If information is missing, say so.
3. Answer in the same language as the question.
4. Explain clearly and simply.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()["response"]





# =====================================
# 8. COMPLETE HYBRID PIPELINE
# =====================================

def ask_shopsmart(question):

    route = route_question(question)

    # CUSTOMER ANALYTICS
    if route == "customer":

        answer = customer_order_analytics(question)

        return {
            "answer": answer,
            "route": "CUSTOMER",
            "sources": []
        }

    # SQL ROUTE
    elif route == "sql":

        answer = sql_analytics(question)

        return {
            "answer": answer,
            "route": "SQL",
            "sources": []
        }

    # RAG ROUTE
    elif route == "rag":

        documents = retrieve_policy(question)

        if not documents:
            return {
                "answer": "No relevant policy information found.",
                "route": "RAG",
                "sources": []
            }

        context = "\n".join(
            doc["text"] for doc in documents
        )

        answer = generate_ai_answer(
            question,
            context
        )

        sources = [
            f"{doc['source']} | Page {doc['page']}"
            for doc in documents
        ]

        return {
            "answer": answer,
            "route": "RAG",
            "sources": sources
        }

    # HYBRID ROUTE
    elif route == "hybrid":

        sql_answer = sql_analytics(question)

        documents = retrieve_policy(question)

        policy_context = "\n".join(
            doc["text"] for doc in documents
        )

        context = f"""
BUSINESS DATA:
{sql_answer}

POLICY DATA:
{policy_context}
"""

        answer = generate_ai_answer(
            question,
            context
        )

        sources = [
            f"{doc['source']} | Page {doc['page']}"
            for doc in documents
        ]

        return {
            "answer": answer,
            "route": "HYBRID",
            "sources": sources
        }

    return {
        "answer": "Please ask about sales, orders, products, customers or company policies.",
        "route": "UNKNOWN",
        "sources": []
    }




# =====================================
# 9. TERMINAL CHATBOT INTERFACE
# =====================================

if __name__ == "__main__":

    print("\n================================")
    print("      SHOPSMART HYBRID AI")
    print("================================")

    print("Ask about business data and policies.")
    print("Type exit to stop.\n")

    while True:

        question = input("You: ").strip()

        if question.lower() in ["exit", "quit", "bye"]:
            print("Goodbye!")
            break

        if not question:
            continue

        try:

            result = ask_shopsmart(question)

            print("\nDetected Route:", result["route"])

            print("\nAI BUSINESS ANSWER:")
            print(result["answer"])

            if result["sources"]:
                print("\nSOURCES:")

                for source in result["sources"]:
                    print(source)

        except requests.RequestException as error:
            print("Ollama API error:", error)

        except Exception as error:
            print("System error:", error)
