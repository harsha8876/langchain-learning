import os
from dotenv import load_dotenv
load_dotenv()

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_pinecone import PineconeVectorStore



def format_docs(docs):
    """Format retrieved documents into a single string."""
    return "\n\n".join(document.page_content for document in docs)


def main(question:str):
    
    llm = ChatOllama(model="qwen3.5:9b")
    embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b")
    vector_store = PineconeVectorStore.from_existing_index(
        index_name=os.environ["INDEX_NAME"],
        embedding=embeddings
    )
    retriever = vector_store.as_retriever(search_kwargs={"k":3})
    prompt_template = ChatPromptTemplate.from_template(
        """Answer the question based only on the following context:
            {context}
            Question:{question}
            Provide a detailed answer"""
    )
    chain = (
        {"context" : retriever|format_docs,"question":RunnablePassthrough()}
        | prompt_template
        | llm
        | StrOutputParser()
    )
    return chain.invoke(question)

    
if __name__ == "__main__":
    print("Retrieval augmented generation: RAG")
    query = "what is pinecone in machine learning?"
    result = main(query)
    print(result)
