from collections import Counter

from src.rag.document_loader import load_documents
from src.rag.chunking import chunk_documents


def main():
    documents = load_documents()

    chunks = chunk_documents(
        documents,
        chunk_size=600,
        chunk_overlap=100
    )

    print(f"Original documents: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")

    lengths = [len(chunk.page_content) for chunk in chunks]

    print(f"\nMinimum chunk size: {min(lengths)}")
    print(f"Maximum chunk size: {max(lengths)}")
    print(f"Average chunk size: {sum(lengths) / len(lengths):.2f}")

    print("\nCHUNKS PER DOCUMENT")

    source_counts = Counter(
        chunk.metadata["source"] for chunk in chunks
    )

    for source, count in source_counts.items():
        print(f"{source}: {count}")

    print("\nFIRST THREE CHUNKS")

    for chunk in chunks[:3]:
        print("\n" + "=" * 60)
        print("METADATA:", chunk.metadata)
        print("CHARACTERS:", len(chunk.page_content))
        print("CONTENT:")
        print(chunk.page_content)


if __name__ == "__main__":
    main()