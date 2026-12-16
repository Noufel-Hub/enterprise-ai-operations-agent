from src.rag.document_loader import load_documents


def main():
    documents = load_documents()

    print(f"Total documents loaded: {len(documents)}")

    for document in documents:
        print("\nSOURCE:", document.metadata["source"])
        print("CHARACTERS:", len(document.page_content))
        print("PREVIEW:", document.page_content[:200])


if __name__ == "__main__":
    main()
