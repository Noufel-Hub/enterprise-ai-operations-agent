from src.tools.knowledge_tools import retrieve_technical_knowledge


def main():

    queries = [
        "What is the weekly maintenance procedure?",
        "What is the capital of Switzerland?"
    ]

    for query in queries:

        result = retrieve_technical_knowledge.invoke({
            "query": query
        })

        print("\n" + "=" * 60)
        print("QUERY:", query)
        print("STATUS:", result["status"])

        if result["status"] == "success":

            print("DOCUMENT COUNT:", result["document_count"])

            for document in result["documents"]:

                print("\nSOURCE:", document["source"])
                print("CHUNK ID:", document["chunk_id"])
                print(
                    "SIMILARITY:",
                    round(document["similarity"], 4)
                )
                print("CONTENT:")
                print(document["content"])

        else:
            print("MESSAGE:", result["message"])


if __name__ == "__main__":
    main()