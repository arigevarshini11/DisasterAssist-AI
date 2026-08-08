import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

from document_loader import load_markdown_documents
from chunker import create_chunks


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class VectorStore:

    def __init__(self):
        print("Loading embedding model...")

        self.model = SentenceTransformer(MODEL_NAME)

        self.index = None
        self.chunks = []

    def build_index(self, chunks):
        """
        Convert document chunks into embeddings and
        store them in a FAISS vector index.
        """

        self.chunks = chunks

        texts = [
    f"Document: {chunk['source']}\n"
    f"Section: {chunk['section']}\n"
    f"{chunk['content']}"
    for chunk in chunks
]

        print(f"Creating embeddings for {len(texts)} chunks...")

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        embeddings = np.asarray(embeddings, dtype="float32")

        dimension = embeddings.shape[1]

        # Inner product + normalized vectors = cosine similarity
        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

        print(f"FAISS index created with {self.index.ntotal} vectors.")

    def search(self, query, top_k=3):
        """
        Retrieve the most semantically relevant chunks
        for a user question.
        """

        if self.index is None:
            raise ValueError("FAISS index has not been built.")

        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype="float32"
        )

        scores, indices = self.index.search(
            query_embedding,
            top_k
        )

        results = []

        for score, index in zip(scores[0], indices[0]):

            if index == -1:
                continue

            chunk = self.chunks[index]

            results.append({
                "score": float(score),
                "source": chunk["source"],
                "section": chunk["section"],
                "content": chunk["content"]
            })

        return results


if __name__ == "__main__":

    documents = load_markdown_documents("docs")
    chunks = create_chunks(documents)

    vector_store = VectorStore()

    vector_store.build_index(chunks)

    question = "What is the mayor's personal phone number?"

    print("\nQUESTION:")
    print(question)

    results = vector_store.search(
        question,
        top_k=3
    )

    print("\nTOP RETRIEVED CHUNKS:\n")

    for rank, result in enumerate(results, start=1):

        print(f"Rank    : {rank}")
        print(f"Score   : {result['score']:.4f}")
        print(f"Source  : {result['source']}")
        print(f"Section : {result['section']}")

        preview = result["content"].replace("\n", " ")[:250]

        print(f"Content : {preview}...")
        print("-" * 70)