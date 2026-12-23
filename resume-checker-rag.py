import requests
import numpy as np
from pathlib import Path
from docx import Document
from pypdf import PdfReader

OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3:4b-instruct"


def embed(texts):
    r = requests.post(f"{OLLAMA}/api/embed", json={"model": EMBED_MODEL, "input": texts})
    return np.array(r.json()["embeddings"])


# streaming is not supported yet, so we just return the final answer
def ask_llm(prompt):
    r = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": CHAT_MODEL,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        },
    )
    return r.json()["message"]["content"]


def extract_text(file: Path) -> str:
    suffix = file.suffix.lower()
    if suffix == ".docx":
        doc = Document(file)
        parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return "\n".join(parts)
    if suffix == ".pdf":
        reader = PdfReader(file)
        return "\n".join((page.extract_text() or "").strip() for page in reader.pages).strip()
    return ""


chunks = []
for file in sorted(Path("docs").iterdir()):
    if file.is_file() and file.suffix.lower() in {".docx", ".pdf"}:
        text = extract_text(file)
        if text:
            chunks.append(f"[{file.name}]\n{text}")

chunk_vectors = embed(chunks)
print(f"Indexed {len(chunks)} resumes \n")


# cosine similarity retrieval
# k is the number of chunks to retrieve
def retrieve(question, k=3):
    q = embed([question])[0]
    scores = chunk_vectors @ q / (np.linalg.norm(chunk_vectors, axis=1) * np.linalg.norm(q))
    return [chunks[i] for i in np.argsort(scores)[::-1][:k]]


while True:
    question = input("Ask: ")
    context = "\n\n".join(retrieve(question))
    prompt = f"""Answer the question using ONLY the context below. If the answer isn't in the context, say "I don't know".

Context:
{context}

Question: {question}"""
    print("\n" + ask_llm(prompt) + "\n")
