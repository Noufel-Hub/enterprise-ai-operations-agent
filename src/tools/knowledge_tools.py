from langchain_core.tools import tool

from src.rag.retriever import retrieve_documents


@tool
def retrieve_technical_knowledge(query: str) -> dict:
    """Search the industrial technical knowledge base.

    Use this tool for questions about:
    - Nominal equipment operating conditions.
    - Temperature and pressure troubleshooting.
    - Preventive maintenance procedures.
    - Incident classification and escalation.
    - Technical procedures and documentation.

    This tool retrieves documentation, not live equipment
    measurements or current equipment status.

    The knowledge base contains synthetic demonstration
    documentation.

    Args:
        query: A focused natural-language search query.
    """

    documents = retrieve_documents(
        query=query,
        k=3,
        min_similarity=0.30
    )

    if not documents:
        return {
            "status": "no_relevant_documents",
            "query": query,
            "message": (
                "No sufficiently relevant technical "
                "documentation was found."
            ),
            "documents": []
        }

    return {
        "status": "success",
        "query": query,
        "document_count": len(documents),
        "documents": documents
    }