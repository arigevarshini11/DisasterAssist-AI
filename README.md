# DisasterAssist-AI

**Grounded disaster-management question answering with Retrieval-Augmented Generation (RAG).**

DisasterAssist-AI is a Python application that retrieves relevant sections from a controlled collection of disaster-management guidelines, checks whether the retrieved evidence supports a question with the Google Gemini API, and displays an answer with source metadata. When the evidence is insufficient, it returns:

> Not found in the provided documents.

## Project highlights

- Loads Markdown guideline documents from `docs/`.
- Splits documents into operational sections while preserving source filenames and section headings.
- Encodes sections and questions with `sentence-transformers/all-MiniLM-L6-v2`.
- Uses a FAISS inner-product index over normalized embeddings (cosine-similarity retrieval).
- Retrieves up to three sections and applies a similarity threshold of `0.42` in the RAG application.
- Uses Gemini for a second-stage evidence-support decision and concise answer generation.
- Displays source document, section, and retrieval score for supported answers.
- Provides a Streamlit user interface and scripts for retrieval and end-to-end evaluation.

## Architecture

```mermaid
flowchart TD
    A[Markdown guideline documents] --> B[Document loader]
    B --> C[Section-aware chunker]
    C --> D[Sentence Transformer embeddings]
    D --> E[FAISS vector index]
    Q[User question] --> QE[Question embedding]
    QE --> F[Top-K semantic retrieval]
    E --> F
    F --> G[Similarity threshold filtering]
    G --> H{Evidence retrieved?}
    H -->|No| N[Not found in provided documents]
    H -->|Yes| I[Gemini evidence verification and answer generation]
    I --> J{Decision and answer valid?}
    J -->|No| N
    J -->|Yes| K[Grounded answer + source metadata]
```

## Repository layout

```text
DisasterAssist-AI/
├── .env.example
├── .gitignore
├── README.md
├── app.py
├── requirements.txt
├── data/
│   ├── final_rag_evaluation.csv
│   ├── retrieval_results.csv
│   ├── source_metadata.csv
│   └── test_questions.csv
├── docs/                     # Six Markdown guideline documents
├── screenshots/              # Application and result screenshots
├── src/
│   ├── chunker.py
│   ├── document_loader.py
│   ├── evaluate_rag.py
│   ├── evaluate_retrieval.py
│   ├── rag_engine.py
│   ├── retriever.py
│   └── vector_store.py
├── tests/
└── .github/workflows/
```

The current knowledge base contains six supplied guideline documents and 30 operational sections. These counts describe the committed knowledge base; the application dashboard currently displays these counts as fixed labels.

## Technology stack

| Technology | Role |
|---|---|
| Python | Application and pipeline implementation |
| Sentence Transformers | Dense text embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| FAISS | Vector similarity search |
| Google Gemini API | Evidence verification and grounded response generation |
| Streamlit | User interface |
| Pandas / NumPy | Evaluation and numerical processing |
| python-dotenv | Local environment configuration |

## Requirements

- Python 3.10 or later (use a version supported by the pinned packages on your operating system).
- A Google Gemini API key.
- Internet access for the first model download and Gemini API calls.

Install dependencies in a virtual environment.

### Windows PowerShell

```powershell
git clone https://github.com/arigevarshini11/DisasterAssist-AI.git
cd DisasterAssist-AI

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux

```bash
git clone https://github.com/arigevarshini11/DisasterAssist-AI.git
cd DisasterAssist-AI

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configure the Gemini API

Create a file named `.env` in the repository root. Use `.env.example` as the template:

```dotenv
GEMINI_API_KEY=replace_with_your_own_api_key
```

Keep the real key private. The repository's `.gitignore` excludes `.env` and virtual environments. Never commit credentials or paste them into issues, screenshots, or chat messages.

## Run the application

From the repository root with the virtual environment activated:

```bash
streamlit run app.py
```

The first run may download the Sentence Transformer model. Gemini-backed answers require a valid API key and API availability/quota.

## Example interactions

### Supported question

**Question:** What low-cost measures reduce heat stress?

**Recorded example answer:** Cool roof coating, temporary shade, tree canopy, water stations, and ventilation improvements can reduce local heat stress.

**Recorded source:** `heatwave_action_plan.md` — `HEAT-5: Cool Roof and Shade Measures`.

### Unsupported question

**Question:** Which private telecom vendor should be used for emergency alerts?

**Expected behavior:** `Not found in the provided documents.`

These are examples from the supplied knowledge base and recorded evaluation output, not a guarantee for every possible query.

## Evaluation

Two evaluation scripts are included.

### End-to-end answerability evaluation

```bash
python src/evaluate_rag.py
```

Input: `data/test_questions.csv`  
Recorded output: `data/final_rag_evaluation.csv`

The committed evaluation file contains 20 questions: 15 labelled answerable from the supplied documents and 5 labelled unanswerable. The recorded run contains 20 correct answerability classifications out of 20 (100%).

**Metric interpretation:** this is answerability-classification accuracy on this specific 20-question dataset. A prediction is counted correct when the system's `grounded` boolean matches the dataset's expected answerability label. It does **not** independently score factual correctness, completeness, citation entailment, or answer quality. It is not a claim of 100% accuracy on unseen questions.

The evaluator calls the Gemini API, may incur quota/rate limits, and saves results incrementally. It skips question IDs already present in the result CSV. To run a fresh benchmark, back up or remove the existing result file first; do not overwrite the committed result unless you intend to replace it with a new run.

### Retrieval-only evaluation

```bash
python src/evaluate_retrieval.py
```

This records the top retrieved source, section, score, and predicted answerability in `data/retrieval_results.csv`. The current retrieval script reports per-question results; it does not calculate a labelled retrieval precision/recall benchmark.

## Automated tests

The test suite checks document loading and section-aware chunking without requiring a Gemini API key or downloading the embedding model.

Install the development dependency and run:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

A GitHub Actions workflow runs these tests on pushes and pull requests.

## Limitations and responsible use

- The assistant is restricted to the six guideline documents included in this repository.
- It does not provide real-time alerts, location-specific emergency instructions, or official emergency-management decisions.
- Semantic similarity is a retrieval signal, not proof that a passage entails an answer.
- Gemini output and service availability can vary; API quota and network access affect runtime.
- The 20-question evaluation set is small and does not establish generalisation to unseen questions.
- The supplied guideline documents are a demonstration knowledge base and should not replace current official guidance.

## Potential next steps

- Expand the held-out evaluation set and report answerability precision, recall, F1, and a confusion matrix.
- Add human-reviewed faithfulness and answer-relevance scoring.
- Test prompt-injection and misleading-context cases.
- Compare threshold settings and embedding models on a validation set, separate from the final test set.
- Add hybrid keyword/vector retrieval and reranking.
- Add integration tests using mocked model/API boundaries.

## License and dataset notes

No project license or separate dataset license is declared here. Check the source and redistribution terms for any external guideline or data material before reuse.

---
