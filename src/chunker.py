import re

from document_loader import load_markdown_documents


def chunk_document(document):
    """
    Split a Markdown document into section-aware chunks.

    Each chunk preserves:
    - source filename
    - section heading
    - section content
    """

    source = document["source"]
    content = document["content"]

    # Split whenever a Markdown heading begins.
    sections = re.split(r"(?=^#{1,6}\s+)", content, flags=re.MULTILINE)

    chunks = []

    for section in sections:
        section = section.strip()

        if not section:
            continue

        lines = section.splitlines()

        # If this block starts with a Markdown heading,
        # preserve that heading as section metadata.
        if lines[0].startswith("#"):
            section_title = lines[0].lstrip("#").strip()
        else:
            section_title = "Document Introduction"

        chunks.append({
            "source": source,
            "section": section_title,
            "content": section
        })

    return chunks


def create_chunks(documents):
    """
    Create section-aware chunks from all documents.

    Only operational sections with section IDs are retained.
    Document-title chunks are excluded from retrieval.
    """

    all_chunks = []

    for document in documents:
        chunks = chunk_document(document)

        for chunk in chunks:

            # Keep actual operational sections such as:
            # CYC-1, FLOOD-3, HEAT-5, SHELTER-2, etc.
            if re.match(
                r"^(CYC|IRP|FLOOD|HEAT|SHELTER|COMMS)-\d+",
                chunk["section"]
            ):
                all_chunks.append(chunk)

    return all_chunks


if __name__ == "__main__":

    documents = load_markdown_documents("docs")
    chunks = create_chunks(documents)

    print("=" * 70)
    print("DISASTERASSIST AI - SECTION-AWARE CHUNKER")
    print("=" * 70)

    print(f"\nDocuments loaded: {len(documents)}")
    print(f"Total chunks created: {len(chunks)}")

    print("\nCHUNKS:\n")

    for index, chunk in enumerate(chunks, start=1):

        print(f"Chunk {index}")
        print(f"Source  : {chunk['source']}")
        print(f"Section : {chunk['section']}")

        preview = chunk["content"].replace("\n", " ")[:120]

        print(f"Preview : {preview}...")
        print("-" * 70)