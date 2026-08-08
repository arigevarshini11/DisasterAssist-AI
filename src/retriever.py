from document_loader import load_markdown_documents
from chunker import create_chunks
from vector_store import VectorStore


class DisasterRetriever:

    def __init__(self, threshold=0.45, top_k=3):
        """
        Initialize the grounded disaster-information retriever.

        threshold:
            Minimum similarity score required before
            retrieved information is considered relevant.

        top_k:
            Number of relevant chunks to retrieve.
        """

        self.threshold = threshold
        self.top_k = top_k

        print("Initializing DisasterAssist Retriever...")

        documents = load_markdown_documents("docs")
        chunks = create_chunks(documents)

        self.vector_store = VectorStore()
        self.vector_store.build_index(chunks)

    def retrieve(self, question):
        """
        Retrieve relevant document sections for a question.
        """

        results = self.vector_store.search(
            question,
            top_k=self.top_k
        )

        if not results:
            return {
                "answerable": False,
                "reason": "No documents were retrieved.",
                "results": []
            }

        best_score = results[0]["score"]

        if best_score < self.threshold:
            return {
                "answerable": False,
                "reason": "Insufficient evidence in the provided documents.",
                "best_score": best_score,
                "results": results
            }

        relevant_results = [
            result
            for result in results
            if result["score"] >= self.threshold
        ]

        return {
            "answerable": True,
            "best_score": best_score,
            "results": relevant_results
        }


if __name__ == "__main__":

    retriever = DisasterRetriever(
        threshold=0.42,
        top_k=3
    )

    test_questions = [
        "What is the exact compensation amount for damaged crops?",
        "Which private telecom vendor should be used for emergency alerts?",
        "What is the mayor's personal phone number?",
        "Which satellite model is approved for landslide prediction?",
        "What is the flood return period of Nirmala river?"
    ]

    for question in test_questions:

        print("\n" + "=" * 70)
        print(f"QUESTION: {question}")

        response = retriever.retrieve(question)

        print(f"ANSWERABLE: {response['answerable']}")

        if response["answerable"]:

            print(
                f"BEST SCORE: "
                f"{response['best_score']:.4f}"
            )

            print("\nRELEVANT SOURCES:")

            for result in response["results"]:

                print(
                    f"- {result['source']} | "
                    f"{result['section']} | "
                    f"{result['score']:.4f}"
                )

        else:

            print(
                "RESPONSE: Not found in the provided documents."
            )

            if "best_score" in response:
                print(
                    f"BEST SCORE: "
                    f"{response['best_score']:.4f}"
                )