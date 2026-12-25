import asyncio
import os
import certifi
from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_tavily import TavilyExtract, TavilyMap
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b")
vectorstore = PineconeVectorStore(index_name="documentation-helper", embedding=embeddings)

tavily_extract = TavilyExtract(extract_depth="advanced", format="markdown")
tavily_map = TavilyMap(max_depth=5, max_breadth=20, max_pages=1000)

START_URL = "https://docs.langchain.com/oss/python/deepagents/overview"


def get_documentation_urls():
    result = tavily_map.invoke({"url": START_URL})
    if "error" in result:
        raise RuntimeError("Tavily map failed: " + str(result["error"]))

    urls = []
    for url in result["results"]:
        if url not in urls:
            urls.append(url)
    return urls


def chunk_urls(urls, chunk_size=20):
    batches = []
    for start in range(0, len(urls), chunk_size):
        batches.append(urls[start:start + chunk_size])
    return batches


async def extract_batch(urls):
    try:
        result = await tavily_extract.ainvoke({"urls": urls})
    except Exception as e:
        print("Extract failed:", e)
        return []

    if "error" in result:
        print("Extract failed:", result["error"])
        return []

    return result["results"]


async def async_extract(url_batches):
    tasks = []
    for batch in url_batches:
        tasks.append(extract_batch(batch))
    all_results = await asyncio.gather(*tasks)

    documents = []
    for batch_result in all_results:
        for page in batch_result:
            if page["raw_content"]:
                doc = Document(
                    page_content=page["raw_content"],
                    metadata={"source": page["url"]},
                )
                documents.append(doc)
    return documents


NAV_MARKERS = ('"sidebarTitle"', '"href":"/')


def is_navigation_noise(text):
    """Detect the site's sidebar navigation JSON that gets embedded in every page."""
    return any(marker in text for marker in NAV_MARKERS)


async def index_documents_async(chunks, batch_size=100):
    total = len(chunks)
    for start in range(0, total, batch_size):
        batch = chunks[start:start + batch_size]
        try:
            await vectorstore.aadd_documents(batch)
        except Exception as e:
            print(f"Batch starting at {start} failed:", e)
            continue
        print(f"Indexed {min(start + batch_size, total)}/{total} chunks")


async def main():
    urls = get_documentation_urls()
    print("Found", len(urls), "URLs")

    documents = await async_extract(chunk_urls(urls))
    print("Extracted", len(documents), "documents")

    splitter = RecursiveCharacterTextSplitter(chunk_size=4000, chunk_overlap=200)
    chunks = splitter.split_documents(documents)
    chunks = [c for c in chunks if not is_navigation_noise(c.page_content)]
    print("Kept", len(chunks), "chunks after removing navigation noise")

    await index_documents_async(chunks)


if __name__ == "__main__":
    asyncio.run(main())
