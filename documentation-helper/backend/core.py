import os
from typing import Any,Dict

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.messages import ToolMessage
from langchain.tools import tool
from langchain_pinecone import PineconeVectorStore
from langchain_ollama import OllamaEmbeddings

load_dotenv()

embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b")

vectorstore = PineconeVectorStore(
    index_name="documentation-helper",embedding=embeddings
)

llm = init_chat_model("qwen3.5:9b", model_provider="ollama", temperature=0)

@tool(response_format="content_and_artifact")
def retrieve_context(query: str):
    """Retrieve relevant documentation chunks to help answer a user query."""
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    retrieved_docs = retriever.invoke(query)

    serialized = "\n\n".join(
        f"Source: {doc.metadata.get('source', 'Unknown')}\n\nContent: {doc.page_content}"
        for doc in retrieved_docs
    )

    # content goes to the model; the raw documents are kept as the artifact
    return serialized, retrieved_docs

def run_llm(query:str)->Dict[str,Any]:
    """
    Run the documentation agent on a query.

    Returns a dict with the final "answer" and the list of retrieved "context" documents.
    """
    system_prompt = (
        "You are a helpful AI assistant that answers questions about the documentation. "
        "You have access to a tool that retrieves relevant documentation chunks. "
        "Use it to ground your answers, and say so if the documentation doesn't contain the answer."
    )

    agent = create_agent(model=llm, tools=[retrieve_context], system_prompt=system_prompt)

    result = agent.invoke({"messages": [{"role": "user", "content": query}]})

    answer = result["messages"][-1].content

    # Collect the retrieved documents from the tool messages' artifacts
    context_docs = []
    for message in result["messages"]:
        if isinstance(message, ToolMessage) and hasattr(message, "artifact"):
            if isinstance(message.artifact, list):
                context_docs.extend(message.artifact)

    return {"answer": answer, "context": context_docs}

if __name__ == '__main__':
    result = run_llm(query="what are deep agents?")
    print(result)