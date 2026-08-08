import csv
import time
from pathlib import Path

import pandas as pd

from rag_engine import DisasterRAG


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

TEST_FILE = Path("data/test_questions.csv")
RESULT_FILE = Path("data/final_rag_evaluation.csv")

REQUEST_DELAY = 15
RATE_LIMIT_WAIT = 65
MAX_RETRIES = 3


# ---------------------------------------------------------
# GEMINI REQUEST WITH RETRY
# ---------------------------------------------------------

def get_response_with_retry(rag, question):
    """
    Send a question to the RAG system.

    If Gemini returns a temporary rate-limit error,
    wait and retry without losing completed evaluation results.
    """

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            return rag.answer(question)

        except Exception as error:

            error_text = str(error)

            is_temporary_error = (
                "429" in error_text
                or "RESOURCE_EXHAUSTED" in error_text
                or "503" in error_text
                or "UNAVAILABLE" in error_text
            )

            if not is_temporary_error:
                raise error

            print("\nGemini rate limit reached.")

            if attempt == MAX_RETRIES:
                print(
                    "Maximum retry attempts reached. "
                    "Stopping safely."
                )
                raise error

            print(
                f"Waiting {RATE_LIMIT_WAIT} seconds "
                f"before retry {attempt + 1}/{MAX_RETRIES}..."
            )

            time.sleep(RATE_LIMIT_WAIT)


# ---------------------------------------------------------
# LOAD COMPLETED QUESTION IDS
# ---------------------------------------------------------

def load_completed_ids():
    """
    Read the existing result CSV and return question IDs
    that have already been evaluated.
    """

    if not RESULT_FILE.exists():
        return set()

    try:
        existing = pd.read_csv(RESULT_FILE)

    except pd.errors.EmptyDataError:
        return set()

    if "question_id" not in existing.columns:
        return set()

    return set(
        existing["question_id"]
        .astype(str)
        .tolist()
    )


# ---------------------------------------------------------
# SAVE ONE RESULT IMMEDIATELY
# ---------------------------------------------------------

def save_result(row):
    """
    Append one completed evaluation result immediately.

    This prevents progress from being lost if API quota
    is exhausted later in the run.
    """

    file_exists = RESULT_FILE.exists()

    fieldnames = [
        "question_id",
        "question",
        "expected_answerable",
        "predicted_answerable",
        "correct",
        "answer",
        "sources"
    ]

    with RESULT_FILE.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(row)


# ---------------------------------------------------------
# PRINT CURRENT SUMMARY
# ---------------------------------------------------------

def print_summary():
    """
    Print accuracy for all results saved so far.
    """

    if not RESULT_FILE.exists():
        return

    results = pd.read_csv(RESULT_FILE)

    if results.empty:
        return

    correct_values = (
        results["correct"]
        .astype(str)
        .str.lower()
        .isin(["true", "1", "yes"])
    )

    correct_count = int(
        correct_values.sum()
    )

    total_count = len(results)

    accuracy = (
        correct_count / total_count
    ) * 100

    print("\n" + "=" * 80)
    print("CURRENT SAVED EVALUATION")
    print("=" * 80)

    print(
        f"Completed: {total_count}/20"
    )

    print(
        f"Correct: {correct_count}/{total_count}"
    )

    print(
        f"Accuracy: {accuracy:.2f}%"
    )

    print(
        f"Results file: {RESULT_FILE}"
    )


# ---------------------------------------------------------
# MAIN EVALUATION
# ---------------------------------------------------------

def main():

    print("=" * 80)
    print(
        "DISASTERASSIST AI - FINAL RESUME-SAFE RAG EVALUATION"
    )
    print("=" * 80)

    if not TEST_FILE.exists():
        raise FileNotFoundError(
            f"Test file not found: {TEST_FILE}"
        )

    test_data = pd.read_csv(
        TEST_FILE
    )

    print(
        f"\nTotal supplied questions: {len(test_data)}"
    )

    completed_ids = load_completed_ids()

    if completed_ids:

        print(
            f"Previously completed: {len(completed_ids)}"
        )

        print(
            "Already completed questions will be skipped."
        )

    remaining = test_data[
        ~test_data["question_id"]
        .astype(str)
        .isin(completed_ids)
    ]

    print(
        f"Questions remaining: {len(remaining)}"
    )

    # Everything already completed
    if remaining.empty:

        print(
            "\nAll supplied questions have already "
            "been evaluated."
        )

        print_summary()
        return

    # Initialize RAG once
    rag = DisasterRAG()

    try:

        for position, (_, row) in enumerate(
            remaining.iterrows(),
            start=1
        ):

            question_id = str(
                row["question_id"]
            )

            question = str(
                row["question"]
            )

            expected_text = str(
                row["answer_present_in_documents"]
            ).strip().lower()

            expected_answerable = (
                expected_text
                in ["true", "yes", "1"]
            )

            print(
                "\n" + "-" * 80
            )

            print(
                f"Question ID: {question_id}"
            )

            print(
                f"Question: {question}"
            )

            print(
                f"Progress this run: "
                f"{position}/{len(remaining)}"
            )

            # ---------------------------------------------
            # CALL FINAL RAG SYSTEM
            # ---------------------------------------------

            result = get_response_with_retry(
                rag,
                question
            )

            predicted_answerable = bool(
                result["grounded"]
            )

            is_correct = (
                predicted_answerable
                == expected_answerable
            )

            # ---------------------------------------------
            # SOURCE METADATA
            # ---------------------------------------------

            sources = result.get(
                "sources",
                []
            )

            if sources:

                source_text = "; ".join(
                    (
                        f"{source['document']} | "
                        f"{source['section']} | "
                        f"{source['score']:.4f}"
                    )
                    for source in sources
                )

            else:
                source_text = "NONE"

            # ---------------------------------------------
            # SAVE IMMEDIATELY
            # ---------------------------------------------

            saved_row = {
                "question_id": question_id,
                "question": question,
                "expected_answerable":
                    expected_answerable,
                "predicted_answerable":
                    predicted_answerable,
                "correct": is_correct,
                "answer": result["answer"],
                "sources": source_text
            }

            save_result(
                saved_row
            )

            # ---------------------------------------------
            # DISPLAY RESULT
            # ---------------------------------------------

            print(
                f"Expected answerable : "
                f"{expected_answerable}"
            )

            print(
                f"Predicted answerable: "
                f"{predicted_answerable}"
            )

            print(
                f"Correct             : "
                f"{is_correct}"
            )

            print("\nAnswer:")
            print(
                result["answer"]
            )

            print(
                "\nResult saved successfully."
            )

            # ---------------------------------------------
            # RATE-LIMIT PROTECTION
            # ---------------------------------------------

            if position < len(remaining):

                print(
                    f"\nWaiting {REQUEST_DELAY} seconds "
                    f"before the next question..."
                )

                time.sleep(
                    REQUEST_DELAY
                )

    except KeyboardInterrupt:

        print(
            "\n\nEvaluation stopped manually."
        )

        print(
            "Completed results have already been saved."
        )

    except Exception as error:

        print(
            "\n\nEvaluation stopped because of an error:"
        )

        print(error)

        print(
            "\nCompleted results have already been saved."
        )

    finally:

        print_summary()


# ---------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------

if __name__ == "__main__":
    main()