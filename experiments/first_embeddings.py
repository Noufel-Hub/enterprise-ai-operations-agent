import numpy as np

from src.rag.embeddings import get_embedding_model


def main():
    embedding_model = get_embedding_model()

    query = "Why is my gas analyzer overheating?"

    documents = [
        "Potential causes of abnormal temperature.",
        "Insufficient ventilation can cause overheating.",
        "Pressure regulator malfunction.",
        "Monthly maintenance and calibration records."
    ]

    query_vector = np.array(
        embedding_model.embed_query(query)
    )

    document_vectors = np.array(
        embedding_model.embed_documents(documents)
    )

    print("QUERY:", query)

    print("\nEMBEDDING INFORMATION")
    print("Query shape:", query_vector.shape)
    print("Document embeddings shape:", document_vectors.shape)
    print("Query vector norm:", np.linalg.norm(query_vector))

    print("\nFIRST 10 EMBEDDING VALUES")
    print(query_vector[:10])

    similarities = document_vectors @ query_vector

    ranked_indices = np.argsort(similarities)[::-1]

    print("\nSEMANTIC SIMILARITY RESULTS")

    for rank, index in enumerate(ranked_indices, start=1):
        print(f"\nRank: {rank}")
        print(f"Similarity: {similarities[index]:.4f}")
        print(f"Document: {documents[index]}")


if __name__ == "__main__":
    main()