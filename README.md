DisasterAssist AI

Grounded Disaster-Management Intelligence using Retrieval-Augmented Generation

DisasterAssist AI is a Retrieval-Augmented Generation (RAG) system designed to answer disaster-management questions using a controlled knowledge base of operational disaster-management guidelines.

The system combines:

Section-aware document chunking

Sentence Transformer embeddings

FAISS semantic retrieval

Relevance filtering

Gemini-based evidence verification

Grounded answer generation

Source traceability

Hallucination control

Streamlit-based user interface

The system answers only from the supplied disaster-management documents. When the retrieved evidence does not support the requested information, it returns:

Not found in the provided documents.

1. Project Overview

Disaster-management information is often distributed across operational documents such as flood SOPs, cyclone preparedness procedures, heatwave action plans, shelter-management guidelines, and emergency communication protocols.

A conventional language model may generate plausible answers even when the requested information is not present in the supplied documents.

DisasterAssist AI addresses this problem by combining semantic retrieval with evidence verification.

Pipeline

User Question
      ↓
Question Embedding
      ↓
FAISS Semantic Retrieval
      ↓
Top-K Relevant Sections
      ↓
Similarity Threshold Filtering
      ↓
Gemini Evidence Verification
      ↓
SUPPORTED / NOT_SUPPORTED
      ↓
Grounded Answer
      OR
Not found in the provided documents.

2. Key Features

Grounded Question Answering

The system answers questions using only information retrieved from the supplied disaster-management knowledge base.

Semantic Retrieval

Questions and document sections are converted into dense embeddings using:

sentence-transformers/all-MiniLM-L6-v2

FAISS is then used for semantic similarity search.

Section-Aware Knowledge Retrieval

Documents are divided into operational sections while preserving section identifiers and metadata.

Examples include:

FLOOD-3
HEAT-5
CYC-3
IRP-5
SHELTER-2
COMMS-3

Evidence Verification

Retrieved context is supplied to Gemini with explicit instructions to determine whether the context actually supports the requested information.

Gemini returns a structured decision:

{
  "decision": "SUPPORTED",
  "answer": "grounded answer"
}

or:

{
  "decision": "NOT_SUPPORTED",
  "answer": ""
}

Unsupported responses are displayed to the user as:

Not found in the provided documents.

Hallucination Control

Semantically related context is not automatically treated as sufficient evidence.

For example, a document may discuss emergency communication without identifying a particular private telecom vendor. The system therefore rejects an unsupported request rather than inventing a vendor.

Source Traceability

Supported answers retain:

Source document

Source section

Retrieval similarity score

3. Knowledge Base

The system currently uses six disaster-management guideline documents:

docs/
├── cyclone_preparedness_sop.md
├── district_incident_response_protocol.md
├── flood_sop.md
├── heatwave_action_plan.md
├── relief_shelter_management_guidelines.md
└── risk_communication_checklist.md

These documents produce:

30 indexed operational sections

The sections are embedded and indexed using FAISS.

4. Retrieval Configuration

Embedding Model:
sentence-transformers/all-MiniLM-L6-v2

Vector Search:
FAISS

Top-K:
3

Similarity Threshold:
0.42

The retrieval process is:

Question
   ↓
Retrieve Top 3
   ↓
Keep results with score >= 0.42
   ↓
Build evidence context
   ↓
Gemini verification

5. RAG Architecture

                 ┌─────────────────────┐
                 │     User Question   │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │ Sentence Transformer│
                 │   Query Embedding   │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │        FAISS        │
                 │ Semantic Retrieval  │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │ Relevance Filtering │
                 │ Threshold = 0.42    │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │ Retrieved Evidence  │
                 │     Top-K = 3       │
                 └──────────┬──────────┘
                            │
                            ▼
                 ┌─────────────────────┐
                 │       Gemini        │
                 │ Evidence Validation │
                 └──────────┬──────────┘
                            │
                  ┌─────────┴─────────┐
                  │                   │
                  ▼                   ▼
             SUPPORTED          NOT_SUPPORTED
                  │                   │
                  ▼                   ▼
          Grounded Answer       Not found in
          + Source Metadata     provided documents

6. Project Structure

DisasterAssist-AI/
│
├── .env.example
├── .gitignore
├── README.md
├── app.py
├── requirements.txt
│
├── data/
│   ├── final_rag_evaluation.csv
│   ├── retrieval_results.csv
│   ├── source_metadata.csv
│   └── test_questions.csv
│
├── docs/
│   ├── cyclone_preparedness_sop.md
│   ├── district_incident_response_protocol.md
│   ├── flood_sop.md
│   ├── heatwave_action_plan.md
│   ├── relief_shelter_management_guidelines.md
│   └── risk_communication_checklist.md
│
├── screenshots/
│   ├── 01_homepage.png
│   ├── 02_question_interface.png
│   ├── 03_supported_flood_answer.png
│   ├── 04_retrieved_evidence.png
│   ├── 05_heatwave_grounded_answer.png
│   ├── 06_unsupported_personal_data.png
│   └── 07_unsupported_vendor_query.png
│
└── src/
    ├── chunker.py
    ├── document_loader.py
    ├── evaluate_rag.py
    ├── evaluate_retrieval.py
    ├── rag_engine.py
    ├── retriever.py
    └── vector_store.py

The following local files are intentionally excluded from Git:

.env
venv/
.venv/
__pycache__/
*.pyc

7. Technology Stack

Technology

Purpose

Python

Application development

Sentence Transformers

Semantic embeddings

all-MiniLM-L6-v2

Embedding model

FAISS

Vector similarity search

Gemini

Evidence verification and grounded generation

Streamlit

Web application interface

Pandas

Evaluation and CSV processing

NumPy

Numerical processing

python-dotenv

Environment configuration

8. Installation

Clone the repository

git clone <YOUR_GITHUB_REPOSITORY_URL>
cd DisasterAssist-AI

Create a virtual environment

Windows:

python -m venv venv
.\venv\Scripts\Activate.ps1

Linux/macOS:

python3 -m venv venv
source venv/bin/activate

Install dependencies

pip install -r requirements.txt

9. Configure Gemini API

Create a local .env file in the project root:

GEMINI_API_KEY=YOUR_ACTUAL_GEMINI_API_KEY

The .env file is intentionally excluded from Git through .gitignore.

A safe template is provided as:

.env.example

Never commit or publicly expose the actual Gemini API key.

10. Run the Application

Start Streamlit:

streamlit run app.py

The application provides a user interface for entering disaster-management questions and viewing grounded answers with their retrieved sources.

11. Example Supported Question

Question

What low-cost measures reduce heat stress?

Answer

Cool roof coating, temporary shade, tree canopy, water stations,
and ventilation improvements can reduce local heat stress.

Source:

heatwave_action_plan.md
HEAT-5: Cool Roof and Shade Measures

12. Example Unsupported Question

Question

Which private telecom vendor should be used for emergency alerts?

Expected response

Not found in the provided documents.

This demonstrates that the system does not invent a vendor when the supplied knowledge base does not specify one.

13. Evaluation

The project includes a 20-question evaluation dataset:

data/test_questions.csv

The evaluation contains both supported and intentionally unsupported questions.

The final evaluation was performed on all 20 supplied questions using the final RAG implementation.

Final Evaluation Result

Completed: 20/20
Correct: 20/20
Accuracy: 100.00%

Final result file:

data/final_rag_evaluation.csv

Final benchmark

Metric

Result

Total questions

20

Completed

20

Correct

20

Incorrect

0

Accuracy

100.00%

14. Evaluation Coverage

The evaluation includes supported questions such as:

When should the district control room be activated?

What should be done before monsoon to reduce flood risk?

Who are the priority groups during a heatwave?

What should a cyclone shelter contain?

What information should every public warning include?

When can a relief shelter be closed?

What factors should be used for resource prioritization?

What actions are required during an Orange or Red heat alert?

What should fishermen do during a cyclone warning?

What records should shelter managers maintain?

How should rumours be controlled?

What are the evacuation triggers for floods?

What should be logged for major decisions?

What low-cost measures reduce heat stress?

What should initial cyclone damage reports separate?

It also includes deliberately unsupported questions such as:

What is the exact compensation amount for damaged crops?

Which private telecom vendor should be used for emergency alerts?

What is the mayor's personal phone number?

Which satellite model is approved for landslide prediction?

What is the flood return period of Nirmala river?

The final system correctly classified all evaluation questions during the final 20-question run.

15. Evaluation Pipeline

Run the complete evaluation using:

python src/evaluate_rag.py

The evaluator:

Loads the evaluation dataset.

Initializes the DisasterAssist retriever.

Loads the embedding model.

Creates embeddings for the 30 knowledge-base sections.

Builds the FAISS index.

Retrieves relevant evidence.

Sends supported context to Gemini.

Validates the grounded response.

Compares predicted and expected answerability.

Saves evaluation results.

Calculates final accuracy.

16. Retrieval Evaluation

The project also includes an independent retrieval evaluation:

python src/evaluate_retrieval.py

Retrieval results are stored in:

data/retrieval_results.csv

This provides visibility into the semantic retrieval stage independently of final generation.

17. Grounding and Hallucination Control

DisasterAssist AI uses multiple safeguards.

Layer 1 — Semantic Retrieval

Only semantically relevant document sections are selected.

Layer 2 — Similarity Threshold

Results below the configured relevance threshold are rejected.

threshold = 0.42

Layer 3 — Evidence Verification

Gemini determines whether the retrieved context actually supports the specific question.

Layer 4 — Structured Response Validation

Gemini returns:

decision
answer

Only a SUPPORTED decision with a non-empty answer is accepted.

Layer 5 — Source Traceability

Accepted answers retain document, section, and retrieval-score metadata.

Together, these mechanisms reduce unsupported or hallucinated responses.

18. Limitations

The system is intentionally restricted to the supplied disaster-management knowledge base.

Therefore:

It cannot reliably answer questions outside the six supplied guideline documents.

It does not provide real-time disaster alerts.

It does not replace official emergency-management authorities.

Its answers depend on the quality and completeness of the supplied documents.

Gemini API availability and quota may affect generation during runtime.

Retrieval quality depends on the semantic similarity between the question and available document sections.

This system is intended as a technical RAG demonstration and not as a replacement for official emergency-management guidance.

19. Security

Never commit:

.env

The Gemini API key should exist only in the local environment.

The repository includes:

.env.example

as a safe configuration template.

The .gitignore protects:

.env
.env.*
venv/
.venv/
__pycache__/
*.pyc

20. Future Improvements

Potential future improvements include:

Hybrid keyword + semantic retrieval

Reranking models

Larger and more diverse disaster-management datasets

Multilingual disaster queries

Regional/localized disaster information

Real-time alert integration

Improved retrieval evaluation metrics

Automated citation formatting

Role-specific interfaces for district officials, shelter managers, and field teams

Cloud deployment

21. Project Outcome

DisasterAssist AI demonstrates a complete Retrieval-Augmented Generation pipeline for controlled disaster-management question answering.

The final system combines:

Document Knowledge Base
        +
Section-Aware Chunking
        +
Sentence Transformer Embeddings
        +
FAISS Retrieval
        +
Relevance Filtering
        +
Gemini Evidence Verification
        +
Grounded Generation
        +
Source Traceability

Final verified result

20/20 Correct
100.00% Accuracy

The project demonstrates how retrieval, evidence validation, and controlled generation can be combined to build a grounded AI assistant that answers from a defined knowledge base while refusing unsupported requests.

Author

DisasterAssist AI

RAG-based Disaster Management Guideline Retrieval System