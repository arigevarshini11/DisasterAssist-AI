import sys
from pathlib import Path

import streamlit as st


# ---------------------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from rag_engine import DisasterRAG
from document_loader import load_markdown_documents
from chunker import create_chunks

# Derive dashboard counts from the committed knowledge base.
PROJECT_DOCUMENTS = load_markdown_documents(str(PROJECT_ROOT / "docs"))
PROJECT_SECTIONS = create_chunks(PROJECT_DOCUMENTS)


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="DisasterAssist AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ---------------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------------

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1100px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    .hero {
        text-align: center;
        padding: 1rem 0 1.5rem 0;
    }

    .hero-title {
        font-size: 3rem;
        font-weight: 750;
        margin-bottom: 0.25rem;
    }

    .hero-subtitle {
        font-size: 1.1rem;
        opacity: 0.75;
    }

    .status-card {
        border: 1px solid rgba(128,128,128,0.25);
        border-radius: 14px;
        padding: 18px;
        text-align: center;
        min-height: 105px;
    }

    .status-number {
        font-size: 1.65rem;
        font-weight: 700;
    }

    .status-label {
        opacity: 0.70;
        font-size: 0.9rem;
        margin-top: 4px;
    }

    .grounding-box {
        border-left: 4px solid #3b82f6;
        background: rgba(59,130,246,0.08);
        padding: 16px 18px;
        border-radius: 8px;
        margin-top: 1.5rem;
        margin-bottom: 2rem;
    }

    .source-card {
        border: 1px solid rgba(128,128,128,0.25);
        border-radius: 12px;
        padding: 15px 18px;
        margin-bottom: 10px;
    }

    .source-title {
        font-weight: 650;
        margin-bottom: 5px;
    }

    .footer {
        text-align: center;
        opacity: 0.60;
        font-size: 0.85rem;
        padding-top: 2rem;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# HERO SECTION
# ---------------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">🛡️ DisasterAssist AI</div>
        <div class="hero-subtitle">
            Grounded Disaster-Management Intelligence using Retrieval-Augmented Generation
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# SYSTEM INFORMATION CARDS
# ---------------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        f"""
        <div class="status-card">
            <div class="status-number">{len(PROJECT_DOCUMENTS)}</div>
            <div class="status-label">Guideline Documents</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        f"""
        <div class="status-card">
            <div class="status-number">{len(PROJECT_SECTIONS)}</div>
            <div class="status-label">Indexed Sections</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        """
        <div class="status-card">
            <div class="status-number">FAISS</div>
            <div class="status-label">Semantic Retrieval</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col4:
    st.markdown(
        """
        <div class="status-card">
            <div class="status-number">RAG</div>
            <div class="status-label">Grounded Generation</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------------------------------------------------
# GROUNDING NOTICE
# ---------------------------------------------------------

st.markdown(
    """
    <div class="grounding-box">
        <strong>Grounded-answer policy</strong><br>
        DisasterAssist AI answers only from the supplied disaster-management
        guidelines. When the retrieved evidence does not support an answer,
        the system returns <strong>“Not found in the provided documents.”</strong>
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# LOAD RAG SYSTEM
# ---------------------------------------------------------

@st.cache_resource
def load_rag():
    return DisasterRAG()


try:
    rag = load_rag()

except Exception as error:
    st.error("DisasterAssist AI could not be initialized.")
    st.exception(error)
    st.stop()


# ---------------------------------------------------------
# QUESTION AREA
# ---------------------------------------------------------

st.subheader("Ask DisasterAssist")

question = st.text_area(
    "Enter your disaster-management question",
    placeholder=(
        "Example: When should evacuation be considered "
        "during flooding?"
    ),
    height=100
)

button_col, _ = st.columns([1, 4])

with button_col:
    ask_button = st.button(
        "🔎 Get Grounded Answer",
        type="primary",
        use_container_width=True
    )


# ---------------------------------------------------------
# ANSWER GENERATION
# ---------------------------------------------------------

if ask_button:

    if not question.strip():

        st.warning(
            "Please enter a disaster-management question."
        )

    else:

        with st.spinner(
            "Searching the guideline knowledge base..."
        ):

            try:
                result = rag.answer(
                    question.strip()
                )

            except Exception as error:

                error_text = str(error)

                if (
                    "429" in error_text
                    or "RESOURCE_EXHAUSTED" in error_text
                ):

                    st.error(
                        "The Gemini API quota is temporarily exhausted. "
                        "Please try again after the quota becomes available."
                    )

                else:

                    st.error(
                        "An unexpected error occurred while generating "
                        "the answer."
                    )

                    with st.expander("Technical details"):
                        st.exception(error)

            else:

                st.divider()

                st.subheader("Response")

                if result["grounded"]:

                    st.success(
                        "✓ Answer supported by the guideline knowledge base"
                    )

                    st.markdown(result["answer"])

                    sources = result.get(
                        "sources",
                        []
                    )

                    if sources:

                        st.subheader("Retrieved Evidence")

                        # Display the strongest source first.
                        for number, source in enumerate(
                            sources,
                            start=1
                        ):

                            similarity = (
                                source["score"] * 100
                            )

                            st.markdown(
                                f"""
                                <div class="source-card">
                                    <div class="source-title">
                                        📄 Evidence {number}
                                    </div>
                                    <strong>Document:</strong>
                                    {source['document']}<br>
                                    <strong>Section:</strong>
                                    {source['section']}<br>
                                    <strong>Semantic similarity:</strong>
                                    {similarity:.1f}%
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                else:

                    st.warning(
                        "Not found in the provided documents."
                    )

                    st.caption(
                        "The system did not find sufficient evidence "
                        "in the supplied guideline knowledge base."
                    )


# ---------------------------------------------------------
# EXAMPLE QUESTIONS
# ---------------------------------------------------------

st.divider()

st.subheader("Example Questions")

example_col1, example_col2 = st.columns(2)

with example_col1:

    st.markdown(
        """
**Flood**
- When should evacuation be considered during flooding?
- What should be done before monsoon to reduce flood risk?

**Cyclone**
- What should fishermen do during a cyclone warning?
- What should a cyclone shelter contain?
"""
    )

with example_col2:

    st.markdown(
        """
**Heatwave**
- Who are the priority groups during a heatwave?
- What actions are required during an Orange or Red heat alert?

**Response & Communication**
- How should rumours be controlled?
- What factors should be used for resource prioritization?
"""
    )


# ---------------------------------------------------------
# SYSTEM EXPLANATION
# ---------------------------------------------------------

with st.expander(
    "⚙️ How DisasterAssist AI works"
):

    st.markdown(
        """
### Retrieval-Augmented Generation Pipeline

**1. Document ingestion**  
Six disaster-management guideline documents are loaded into
the knowledge base.

**2. Section-aware chunking**  
Operational sections such as `FLOOD-3`, `HEAT-2`,
`CYC-3`, and `IRP-5` are preserved as independent chunks.

**3. Embedding generation**  
Each section is converted into a dense semantic vector using
`sentence-transformers/all-MiniLM-L6-v2`.

**4. Vector search**  
Normalized embeddings are indexed using FAISS. User questions
are embedded using the same model and matched using cosine
similarity.

**5. Relevance filtering**  
Weak retrieval results are filtered using a configured
similarity threshold (0.42).

**6. Grounded generation**  
Retrieved evidence is supplied to Gemini with instructions to
answer only from the provided context.

**7. Hallucination control**  
If the retrieved context does not explicitly support the
requested information, the model returns `NOT_FOUND` and the
application displays:

> Not found in the provided documents.
"""
    )


# ---------------------------------------------------------
# TECHNOLOGY STACK
# ---------------------------------------------------------

st.divider()

st.caption(
    "Sentence Transformers • FAISS • Gemini • Streamlit • Python"
)

st.markdown(
    """
    <div class="footer">
        DisasterAssist AI — RAG-based Disaster Guideline Retrieval System
    </div>
    """,
    unsafe_allow_html=True
)