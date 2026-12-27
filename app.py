import streamlit as st
import rag

st.title("Private curriculum assistant")
st.caption(f"Runs on this laptop. Model: {rag.LLM}. Retrieval: {rag.MODE}.")
question = st.text_input("Ask about the document")
if question:
    with st.spinner("Reading..."):
        text, passages, secs = rag.answer(question)
    st.write(text)
    st.caption(f"{secs:.1f} seconds")
    st.subheader("Passages used")
    for p in passages:
        with st.expander(f"Page {p['page']}"):
            st.write(p["text"])
