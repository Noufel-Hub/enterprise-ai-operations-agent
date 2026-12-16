from pathlib import Path

from langchain_core.documents import Document


PROJECT_ROOT = Path(__file__).resolve().parents[2]

KNOWLEDGE_BASE_PATH = PROJECT_ROOT / "data" / "knowledge_base"


def load_documents(
    directory: Path = KNOWLEDGE_BASE_PATH
) -> list[Document]:
    """Load Markdown documents from the technical knowledge base."""

    if not directory.is_dir():
        raise FileNotFoundError(
            f"Knowledge base directory not found: {directory}"
        )

    documents = []

    for file_path in sorted(directory.glob("*.md")):

        content = file_path.read_text(encoding="utf-8")

        if not content.strip():
            continue

        document = Document(
            page_content=content,
            metadata={
                "source": file_path.name
            }
        )

        documents.append(document)

    if not documents:
        raise ValueError("No non-empty Markdown documents found.")

    return documents