
import chromadb
import requests

from pypdf import PdfReader
from pathlib import Path

# 1. Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

PDF_PATH = BASE_DIR / "data" / "shopsmart_policies.pdf"

CHROMA_PATH = BASE_DIR / "database" / "chroma_db"

# 2. Extract text from PDF
reader = PdfReader(str(PDF_PATH))

documents = []

for page_number, page in enumerate(reader.pages, start=1):

    text = page.extract_text()

    if text:
        documents.append({
            "text": text,
            "page": page_number
        })

print("PDF text extracted successfully!")


# 3. Chunking function
def create_chunks(text, chunk_size=500, overlap=100):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# 4. Create chunks
all_chunks = []
all_metadata = []
all_ids = []

chunk_counter = 0

for document in documents:

    chunks = create_chunks(document["text"])

    for chunk in chunks:

        all_chunks.append(chunk)

        all_metadata.append({
            "source": "shopsmart_policies.pdf",
            "page": document["page"]
        })

        all_ids.append(f"policy_chunk_{chunk_counter}")

        chunk_counter += 1

print("Total chunks:", len(all_chunks))


# 5. Generate embeddings using Ollama
def generate_embeddings(texts):

    response = requests.post(
        "http://localhost:11434/api/embed",
        json={
            "model": "nomic-embed-text",
            "input": texts
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["embeddings"]


# 6. Create ChromaDB
client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_or_create_collection(
    name="shopsmart_policies"
)


# 7. Generate and store embeddings
if all_chunks:

    embeddings = generate_embeddings(all_chunks)

    collection.upsert(
        ids=all_ids,
        documents=all_chunks,
        embeddings=embeddings,
        metadatas=all_metadata
    )

    print("Embeddings generated successfully!")

    print("Data stored in ChromaDB!")

    print("Total stored documents:", collection.count())

else:
    print("No text chunks found!")

print("RAG Knowledge Base Created!")
