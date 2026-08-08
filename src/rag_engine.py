import json
import os

from dotenv import load_dotenv
from google import genai

from retriever import DisasterRetriever


# ---------------------------------------------------------
# ENVIRONMENT CONFIGURATION
# ---------------------------------------------------------

load_dotenv()


class DisasterRAG:
    """
    Retrieval-Augmented Generation engine for DisasterAssist AI.

    Pipeline:
        Question
            ↓
        FAISS Retrieval
            ↓
        Relevance Filtering
            ↓
        Gemini Evidence Verification + Grounded Generation
            ↓
        Grounded Answer / NOT_FOUND
    """

    def __init__(self):
        """Initialize Gemini and the DisasterAssist retriever."""

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY was not found. "
                "Check the .env file in the project root."
            )

        self.client = genai.Client(api_key=api_key)

        self.retriever = DisasterRetriever(
            threshold=0.42,
            top_k=3
        )

    # -----------------------------------------------------
    # CONTEXT BUILDER
    # -----------------------------------------------------

    def build_context(self, results):
        """Convert retrieved chunks into structured context."""

        context_parts = []

        for result in results:
            context_parts.append(
                f"""
SOURCE DOCUMENT: {result['source']}
SOURCE SECTION: {result['section']}

{result['content']}
""".strip()
            )

        return "\n\n---\n\n".join(context_parts)

    # -----------------------------------------------------
    # ANSWER GENERATION
    # -----------------------------------------------------

    def answer(self, question):
        """
        Answer a question using only the supplied
        disaster-management knowledge base.
        """

        question = question.strip()

        if not question:
            return {
                "answer": "Please provide a question.",
                "sources": [],
                "grounded": False
            }

        # -------------------------------------------------
        # STAGE 1: SEMANTIC RETRIEVAL
        # -------------------------------------------------

        retrieval = self.retriever.retrieve(question)

        if not retrieval["answerable"]:
            return {
                "answer": "Not found in the provided documents.",
                "sources": [],
                "grounded": False
            }

        results = retrieval.get("results", [])

        if not results:
            return {
                "answer": "Not found in the provided documents.",
                "sources": [],
                "grounded": False
            }

        # -------------------------------------------------
        # STAGE 2: BUILD CONTEXT
        # -------------------------------------------------

        context = self.build_context(results)

        # -------------------------------------------------
        # STAGE 3: EVIDENCE VERIFICATION + GENERATION
        # -------------------------------------------------

        prompt = f"""
You are DisasterAssist AI.

You must determine whether the supplied CONTEXT contains enough
explicit evidence to answer the QUESTION.

IMPORTANT:

Semantic retrieval has already selected context related to the
question. However, related context does NOT automatically mean
that the specific requested information is present.

For example, a document may discuss emergency communication
without naming a specific telecom vendor. In that case, a question
asking WHICH telecom vendor should be used is NOT_SUPPORTED.

At the same time, do not reject evidence merely because the wording
of the question differs from the wording of the context.

For example:

Question:
What low-cost measures reduce heat stress?

Context:
Cool roof coating, temporary shade, tree canopy, water stations,
and ventilation improvements can reduce local heat stress.

Decision:
SUPPORTED

Similarly, if the context says shelter managers must register every
household and record special needs, that supports a question asking
what records shelter managers should maintain.

RULES:

1. Use ONLY the supplied CONTEXT.
2. Do not use outside knowledge.
3. Decide SUPPORTED when the context explicitly provides the
   information needed to answer the question.
4. Equivalent wording counts as support.
5. Decide NOT_SUPPORTED when the context is merely related to the
   topic but does not provide the specific requested fact.
6. Never invent names, vendors, phone numbers, amounts, dates,
   policies, technical specifications, procedures, or other facts.
7. If SUPPORTED, provide a concise answer using only the context.
8. If NOT_SUPPORTED, the answer must be an empty string.

Return ONLY valid JSON in exactly this structure:

{{
  "decision": "SUPPORTED or NOT_SUPPORTED",
  "answer": "grounded answer or empty string"
}}

QUESTION:
{question}

CONTEXT:
{context}
"""

        response = self.client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt,
            config={
                "temperature": 0.0,
                "response_mime_type": "application/json"
            }
        )

        # -------------------------------------------------
        # STAGE 4: VALIDATE MODEL RESPONSE
        # -------------------------------------------------

        if response is None or response.text is None:
            return {
                "answer": "Not found in the provided documents.",
                "sources": [],
                "grounded": False
            }

        try:
            model_output = json.loads(response.text)
        except (json.JSONDecodeError, TypeError):
            return {
                "answer": "Not found in the provided documents.",
                "sources": [],
                "grounded": False
            }

        decision = str(
            model_output.get("decision", "")
        ).strip().upper()

        answer_text = str(
            model_output.get("answer", "")
        ).strip()

        if decision != "SUPPORTED" or not answer_text:
            return {
                "answer": "Not found in the provided documents.",
                "sources": [],
                "grounded": False
            }

        # -------------------------------------------------
        # STAGE 5: SOURCE METADATA
        # -------------------------------------------------

        sources = []

        for result in results:
            sources.append(
                {
                    "document": result["source"],
                    "section": result["section"],
                    "score": float(result["score"])
                }
            )

        return {
            "answer": answer_text,
            "sources": sources,
            "grounded": True
        }


# ---------------------------------------------------------
# LOCAL REGRESSION TEST
# ---------------------------------------------------------

if __name__ == "__main__":

    rag = DisasterRAG()

    questions = [
        "Which private telecom vendor should be used for emergency alerts?"
        
    ]

    for question in questions:

        print("\n" + "=" * 80)
        print(f"QUESTION: {question}")
        print("=" * 80)

        try:
            result = rag.answer(question)
        except Exception as error:
            print("\nERROR:")
            print(error)
            continue

        print("\nANSWER:")
        print(result["answer"])

        print(
            f"\nGROUNDED: "
            f"{result['grounded']}"
        )

        if result["sources"]:
            print("\nSOURCES:")

            for source in result["sources"]:
                print(
                    f"- {source['document']} | "
                    f"{source['section']} | "
                    f"score={source['score']:.4f}"
                )