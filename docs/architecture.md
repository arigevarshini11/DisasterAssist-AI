# DisasterAssist-AI architecture

The diagram below represents the application flow implemented in the current source tree.

```mermaid
flowchart TD
    A[Six Markdown guideline documents] --> B[Document loader]
    B --> C[Section-aware chunker]
    C --> D[Sentence Transformer embeddings]
    D --> E[FAISS index]
    F[User question] --> G[Query embedding]
    G --> H[FAISS top-3 similarity search]
    E --> H
    H --> I[Similarity threshold filter: 0.42]
    I --> J{Evidence retrieved?}
    J -->|No| K[Not found in provided documents]
    J -->|Yes| L[Build source-labelled context]
    L --> M[Gemini evidence verification and answer generation]
    M --> N{Valid SUPPORTED response?}
    N -->|Yes| O[Grounded answer plus source metadata]
    N -->|No / invalid response| K
```

## Component responsibilities

| Component | Responsibility |
|---|---|
| `src/document_loader.py` | Reads Markdown documents and retains filenames. |
| `src/chunker.py` | Splits documents at Markdown headings and keeps operational sections with recognised identifiers. |
| `src/vector_store.py` | Encodes sections and queries; indexes normalised vectors in FAISS using inner product. |
| `src/retriever.py` | Retrieves top-k sections and applies the similarity threshold. |
| `src/rag_engine.py` | Builds source-labelled context, verifies support with Gemini, and returns an answer or not-found response. |
| `app.py` | Provides the Streamlit interface. |
| `src/evaluate_rag.py` | Compares binary answerability decisions with supplied labels. |
| `src/evaluate_retrieval.py` | Produces diagnostic retrieval scores and top source sections. |

## Evaluation interpretation
The threshold is a configuration parameter, not a calibrated probability. The current 20-question result measures agreement with expected answerability labels; it does not independently establish factual correctness of generated prose or retrieval recall.
