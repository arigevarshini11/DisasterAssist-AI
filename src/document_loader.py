from pathlib import Path


def load_markdown_documents(folder_path: str):
    """
    Load all Markdown documents from the specified folder.

    Returns:
        A list of dictionaries containing:
        - source: original filename
        - content: full document text
    """

    folder = Path(folder_path)

    if not folder.exists():
        raise FileNotFoundError(f"Document folder not found: {folder}")

    documents = []

    for file_path in sorted(folder.glob("*.md")):
        content = file_path.read_text(encoding="utf-8")

        documents.append({
            "source": file_path.name,
            "content": content
        })

    return documents


if __name__ == "__main__":

    documents = load_markdown_documents("docs")

    print("=" * 60)
    print("DISASTERASSIST AI - DOCUMENT LOADER")
    print("=" * 60)

    print(f"\nTotal documents loaded: {len(documents)}\n")

    for document in documents:
        print(f"Source: {document['source']}")
        print(f"Characters: {len(document['content'])}")
        print("-" * 60)