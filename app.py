import os
from dotenv import load_dotenv
import streamlit as st

from document_processor import DocumentProcessor
from document_qa_agent import DocumentQAAgent

load_dotenv()

api_key = os. getenv("GOOGLE_API_KEY")
if not api_key:
    st.error("GOOGLE_API_KEY is missing in your . env file!")
    st.stop()

st.title("📄 Personal Document Q&A Assistant (RAG)")

uploaded_files = st.file_uploader(
    "Upload your documents (PDF, TXT, DOCX):",
    accept_multiple_files=True,
    type=["pdf", "txt", "docx"]
)

if uploaded_files:
    # Show uploaded file info for debugging
    st. write("**Uploaded files:**")
    for f in uploaded_files: 
        st.write(f"- {f.name} ({f.type}, {f.size} bytes)")
    
    if "vectorstore" not in st.session_state:
        processor = DocumentProcessor()
        with st.spinner("Processing documents..."):
            try: 
                st.session_state.vectorstore = processor.process_documents(uploaded_files)
                st.success("Documents indexed successfully!")
            except ValueError as e:
                st.error(f"Document Error: {e}")
                st. stop()
            except Exception as e: 
                st.error(f"Unexpected Error: {type(e).__name__}: {e}")
                st.stop()

    if "agent" not in st.session_state:
        try:
            st.session_state. agent = DocumentQAAgent(st.session_state.vectorstore)
        except Exception as e:
            st.error(f"Error creating QA agent:  {e}")
            st.stop()

    question = st.text_input("Ask a question about your documents:")

    if question: 
        with st.spinner("Generating answer... "):
            try:
                answer, sources = st.session_state.agent.ask_question(question)

                st.markdown(f"### Answer:\n{answer}")

                if sources: 
                    st. markdown("#### Sources:")
                    for i, doc in enumerate(sources):
                        preview = doc.page_content[:300]. replace("\n", " ")
                        st.markdown(f"**Source {i+1}:** {preview}...")
            except Exception as e:
                st.error(f"Error:  {e}")
else:
    st.info("Upload documents to begin.")