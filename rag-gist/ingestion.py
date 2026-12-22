from dotenv import load_dotenv
import os
load_dotenv()
from langchain_ollama import OllamaEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.document_loaders import TextLoader



def ingestion():
    # 1. Load
    loader = TextLoader("mediumblog1.txt", encoding="utf-8")
    documents = loader.load()
    print(f"Loaded {len(documents)} document(s)")

    #2 . Split
    splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
    chunks = splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks")
    
    # 3. Embed and Store
    embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b")
    PineconeVectorStore.from_documents(
        chunks, embeddings, index_name=os.environ["INDEX_NAME"]
    )
    print("Ingestion complete")

if __name__ == "__main__":
    ingestion()