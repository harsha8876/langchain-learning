import os

import certifi
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec

load_dotenv()
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

INDEX_NAME = os.environ["INDEX_NAME"]
DIMENSION = 1024  # qwen3-embedding:0.6b output size
METRIC = "cosine"


def main():
    pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])

    if pc.has_index(INDEX_NAME):
        print(f"Index '{INDEX_NAME}' already exists.")
        return

    pc.create_index(
        name=INDEX_NAME,
        dimension=DIMENSION,
        metric=METRIC,
        spec=ServerlessSpec(cloud="aws", region="us-east-1"),
    )
    print(f"Created index '{INDEX_NAME}' (dim={DIMENSION}, metric={METRIC}).")


if __name__ == "__main__":
    main()
