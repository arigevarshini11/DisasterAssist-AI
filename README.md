# DisasterAssist-AI

**Grounded disaster-management question answering using Retrieval-Augmented Generation (RAG).**

DisasterAssist-AI is a Python/Streamlit application that answers questions using a controlled collection of disaster-management guideline documents. It combines section-aware Markdown processing, Sentence Transformer embeddings, FAISS similarity search, relevance filtering, and Gemini-based evidence verification. Unsupported questions are rejected rather than answered from outside knowledge.

> Scope: this is a technical demonstration over the documents in this repository. It is not an official emergency-management system, does not provide real-time alerts, and must not replace directions from competent authorities.

## Features
- Markdown document ingestion with source and section metadata.
- Section-aware chunking that retains operational section identifiers.
- Embeddings using `sentence-transformers/all-MiniLM-L6-v2`.
- FAISS inner-product search over normalized embeddings (cosine similarity).
- Top-3 retrieval and configured similarity threshold of `0.42` in the RAG engine.
- Gemini evidence verification and answer generation.
- Fail-closed handling for unsupported or malformed model responses.
- Source traceability: document, section, and similarity score.
- Streamlit user interface and CSV-based evaluation scripts.

## Architecture
See [docs/architecture.md](docs/architecture.md) for the architecture diagram and module responsibilities.

## Knowledge base
The `docs/` directory contains six Markdown guideline documents covering cyclone preparedness, district incident response, flood SOPs, heatwave action plans, relief shelter management, and risk communication. The section-aware chunker retains operational IDs such as `FLOOD-3`, `HEAT-5`, and `SHELTER-2`. The repository records 30 indexed operational sections; the actual count depends on the current documents and chunking rules.

## Technology
| Area | Technology |
|---|---|
| Language and UI | Python, Streamlit |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 |
| Vector search | FAISS |
| Evidence verification and generation | Google Gemini API |
| Data handling | pandas, NumPy, CSV |
| Configuration | python-dotenv |

## Setup
Recommended starting environment: Python 3.12 with the dependencies in `requirements.txt`. A Gemini API key is needed for live question answering. The embedding model is downloaded on first use.

### Windows PowerShell

```powershell
git clone https://github.com/arigevarshini11/DisasterAssist-AI.git
cd DisasterAssist-AI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set GEMINI_API_KEY to your own key.
streamlit run app.py
```

### Linux/macOS

```bash
git clone https://github.com/arigevarshini11/DisasterAssist-AI.git
cd DisasterAssist-AI
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set GEMINI_API_KEY to your own key.
streamlit run app.py
```

Start the application from the repository root so the relative `docs/` and `data/` paths resolve.

### API key security
Set `GEMINI_API_KEY` in a local `.env` file. The `.env` file is ignored by Git and `.env.example` is a placeholder only. Never commit or paste a real API key into source code, screenshots, issues, or GitHub. For hosted deployments, use the hosting provider's encrypted secrets mechanism.

## Example interactions
**Supported example:** “What low-cost measures reduce heat stress?” The committed evaluation output records an answer about cool roof coating, temporary shade, tree canopy, water stations, and ventilation improvements, citing `heatwave_action_plan.md` and `HEAT-5`.

**Unsupported example:** “Which private telecom vendor should be used for emergency alerts?” The expected response is: `Not found in the provided documents.`

These are examples from the committed evaluation output, not a guarantee for unseen queries or all paraphrases.

## Evaluation
The repository contains `data/test_questions.csv` (20 labelled questions) and `data/final_rag_evaluation.csv` (the recorded final run). The end-to-end evaluation uses `src/evaluate_rag.py`; the retrieval diagnostic uses `src/evaluate_retrieval.py`.

| Measure | Recorded result |
|---|---:|
| Test questions | 20 |
| Expected answerable | 15 |
| Expected unanswerable | 5 |
| Correct answerability classifications | 20 |
| Answerability-classification accuracy | 100% (20/20) |

**Important interpretation:** 100% is the proportion of these 20 questions for which the system's binary `grounded`/answerable decision matched the dataset label. It is not a measure of generated-answer factual accuracy, human-rated faithfulness, retrieval precision/recall, or performance on unseen data. The test set is small and should be expanded and held separate from threshold tuning before making broader reliability claims.

Run the end-to-end evaluation (requires a configured Gemini API key and may consume API quota):

```bash
python src/evaluate_rag.py
```

Run the retrieval-only diagnostic (does not call Gemini):

```bash
python src/evaluate_retrieval.py
```

The end-to-end evaluator saves completed rows incrementally. It skips question IDs already present in the result CSV; inspect or archive that file before deliberately starting a fresh evaluation.

### Evaluation improvements to pursue
- Expand paraphrased, ambiguous, multi-section, and adversarial questions.
- Keep a held-out test set that is not used to choose the `0.42` threshold.
- Report answerability precision, recall, F1, and a confusion matrix on a larger labelled set.
- Separately assess answer faithfulness, completeness, and relevance using a documented human-review rubric.
- Evaluate retrieval using labelled relevant sections (for example Recall@k and MRR). The current retrieval CSV is a diagnostic log, not a labelled retrieval benchmark.

## Automated tests
Install the development test dependency and run the offline unit tests:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The tests cover deterministic document loading, operational section chunking, and fail-closed Gemini response parsing. They do not require a Gemini API key or embedding-model download.

## Repository layout

```text
app.py
src/                 RAG engine, loader, chunker, retriever, vector store, evaluators
docs/                Six Markdown guideline documents and architecture.md
data/                Test questions and recorded evaluation outputs
screenshots/         Application screenshots
requirements.txt
requirements-dev.txt
tests/               Offline unit tests
.env.example
```

## Limitations and responsible use
- The system is limited to the supplied guideline documents.
- It does not provide real-time disaster alerts or replace official authorities.
- Results depend on document quality, retrieval settings, Gemini availability, and API quota.
- A similarity threshold is a configuration value, not a calibrated probability.
- The 20-question answerability result is a small internal evaluation, not a general reliability guarantee.

## Future work
Potential improvements include hybrid lexical/semantic retrieval, a separately evaluated reranker, broader labelled datasets, automated citation checks, multilingual support, deployment with managed secrets, and expanded test coverage.

## Author
Sree Varshini Arige

Repository: https://github.com/arigevarshini11/DisasterAssist-AI
