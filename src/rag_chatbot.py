
import chromadb
import requests
from pathlib import Path

# ==================================
# 1. PROJECT CONFIGURATION
# ==================================

BASE_DIR = Path(__file__).resolve().parent.parent

CHROMA_PATH = BASE_DIR / "database" / "chroma_db"

EMBEDDING_MODEL = "nomic-embed-text"
LLM_MODEL = "qwen2.5:3b"

OLLAMA_URL = "http://localhost:11434"


# ==================================
# 2. CONNECT TO CHROMADB
# ==================================

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_collection(
    name="shopsmart_policies"
)

print("Connected to ChromaDB!")
print("Available policy chunks:", collection.count())


# ==================================
# 3. GENERATE QUESTION EMBEDDING
# ==================================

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


# ==================================
# 4. RETRIEVE RELEVANT DOCUMENTS
# ==================================

def retrieve_documents(question):

    question_embedding = create_embedding(question)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3,
        include=["documents", "metadatas", "distances"]
    )

    retrieved_docs = []

    if results["documents"]:

        for doc, metadata, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):

            retrieved_docs.append({
                "text": doc,
                "source": metadata["source"],
                "page": metadata["page"],
                "distance": distance
            })

    return retrieved_docs


# ==================================
# 5. GENERATE ANSWER USING OLLAMA
# ==================================

def generate_answer(question, retrieved_docs):

    if not retrieved_docs:
        return "I could not find relevant information."

    context = ""

    for i, doc in enumerate(retrieved_docs, start=1):

        context += f"""
        Document {i}:
        {doc['text']}

        Source: {doc['source']}
        Page: {doc['page']}
        """

    prompt = f"""
You are ShopSmart's AI Customer Support Assistant.

Answer the user's question using ONLY the
provided company policy context.

Instructions:
1. Give clear and simple answers.
2. Do not invent company policies.
3. If the answer is not available in the context,
   clearly say that the information is not available.
4. Answer in the same language as the user's question.

CONTEXT:
{context}

USER QUESTION:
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


# ==================================
# 6. COMPLETE RAG PIPELINE
# ==================================

def ask_question(question):

    print("\nSearching company policies...")

    documents = retrieve_documents(question)

    print("\nGenerating answer...")

    answer = generate_answer(
        question,
        documents
    )

    print("\n========== AI ANSWER ==========")
    print(answer)

    print("\n========== SOURCES ==========")

    for doc in documents:

        print(
            f"File: {doc['source']} | "
            f"Page: {doc['page']}"
        )


# ==================================
# 7. CHATBOT INTERFACE
# ==================================

print("\n================================")
print("       SHOPSMART AI CHATBOT")
print("================================")

print("Ask questions about company policies.")
print("Type 'exit' to stop.\n")

while True:

    question = input("You: ").strip()

    if question.lower() in ["exit", "quit", "bye"]:
        print("ShopSmart AI: Goodbye!")
        break

    if not question:
        continue

    try:
        ask_question(question)

    except requests.RequestException as error:
        print("Ollama connection/API error:", error)

    except Exception as error:
        print("Error:", error)
