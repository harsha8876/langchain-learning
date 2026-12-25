import streamlit as st

from backend.core import run_llm

st.set_page_config(page_title="Documentation Helper", page_icon="📚")
st.title("📚 Documentation Helper")

with st.sidebar:
    st.header("Session")
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []


def render_sources(sources):
    if not sources:
        return
    with st.expander(f"Sources ({len(sources)})"):
        for src in sources:
            st.markdown(f"- {src}")


def extract_sources(context_docs):
    sources = []
    for doc in context_docs:
        source = doc.metadata.get("source", "Unknown")
        if source not in sources:
            sources.append(source)
    return sources


# Replay history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            render_sources(message.get("sources"))

if prompt := st.chat_input("Ask a question about the documentation..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching the docs..."):
            try:
                result = run_llm(prompt)
                answer = result["answer"]
                sources = extract_sources(result["context"])
            except Exception as e:
                answer = f"Sorry, something went wrong: {e}"
                sources = []
        st.markdown(answer)
        render_sources(sources)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )
