import pandas as pd

from retriever import DisasterRetriever


def main():

    # Load the supplied evaluation dataset
    test_data = pd.read_csv("data/test_questions.csv")

    print("=" * 80)
    print("DISASTERASSIST AI - RETRIEVAL EVALUATION")
    print("=" * 80)

    print("\nColumns found:")
    print(test_data.columns.tolist())

    print(f"\nTotal test questions: {len(test_data)}")

    # Build retriever
    retriever = DisasterRetriever(
        threshold=0.42,
        top_k=3
    )

    print("\n" + "=" * 80)
    print("TEST RESULTS")
    print("=" * 80)

    # Automatically locate the question column
    possible_question_columns = [
        "question",
        "Question",
        "query",
        "Query"
    ]

    question_column = None

    for column in possible_question_columns:
        if column in test_data.columns:
            question_column = column
            break

    if question_column is None:
        raise ValueError(
            "Could not find a question column. "
            f"Available columns: {test_data.columns.tolist()}"
        )

    results = []

    for index, row in test_data.iterrows():

        question = str(row[question_column])

        response = retriever.retrieve(question)

        best_score = response.get("best_score", 0.0)

        if response["answerable"] and response["results"]:
            top_result = response["results"][0]

            source = top_result["source"]
            section = top_result["section"]

        else:
            source = "NONE"
            section = "NONE"

        results.append({
            "question": question,
            "predicted_answerable": response["answerable"],
            "best_score": round(best_score, 4),
            "retrieved_source": source,
            "retrieved_section": section
        })

        print(f"\nTest {index + 1}")
        print(f"Question   : {question}")
        print(f"Answerable : {response['answerable']}")
        print(f"Score      : {best_score:.4f}")
        print(f"Source     : {source}")
        print(f"Section    : {section}")

        print("-" * 80)

    # Save results for later analysis
    results_df = pd.DataFrame(results)

    results_df.to_csv(
        "data/retrieval_results.csv",
        index=False
    )

    print("\nEvaluation completed.")
    print(
        "Results saved to: "
        "data/retrieval_results.csv"
    )


if __name__ == "__main__":
    main()