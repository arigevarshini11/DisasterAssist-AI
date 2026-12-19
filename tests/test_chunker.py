from chunker import chunk_document, create_chunks


def test_chunk_document_preserves_heading_source_and_content():
    document = {
        "source": "flood_sop.md",
        "content": "# Flood SOP\nintro\n## FLOOD-1: Preparedness\nDo this.\n## FLOOD-2: Response\nDo that."
    }

    chunks = chunk_document(document)

    assert len(chunks) == 3
    assert chunks[0]["section"] == "Flood SOP"
    assert chunks[1]["section"] == "FLOOD-1: Preparedness"
    assert chunks[1]["source"] == "flood_sop.md"
    assert "Do this." in chunks[1]["content"]


def test_create_chunks_keeps_only_supported_operational_section_ids():
    documents = [{
        "source": "guide.md",
        "content": "# Guide\nintro\n## FLOOD-1: Preparedness\nA\n"
                   "## OTHER-2: Other heading\nB\n## HEAT-5: Shade\nC"
    }]

    chunks = create_chunks(documents)

    assert [chunk["section"] for chunk in chunks] == [
        "FLOOD-1: Preparedness",
        "HEAT-5: Shade"
    ]
