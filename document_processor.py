import os
import tempfile
from typing import List

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


def get_google_api_key():
    """Return sanitized GOOGLE_API_KEY."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None
    
    api_key = api_key.strip()
    if api_key.startswith(("'", '"')) and api_key. endswith(("'", '"')):
        api_key = api_key[1:-1]. strip()
    return api_key


class DocumentProcessor:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

    def _persist_streamlit_upload(self, file) -> tuple:
        """Save Streamlit UploadedFile to a temporary file."""
        # Get original file extension from the uploaded file name
        original_name = file.name
        suffix = os.path. splitext(original_name)[1].lower() or ". bin"
        
        fd, path = tempfile.mkstemp(suffix=suffix)

        with os.fdopen(fd, "wb") as tmp: 
            tmp.write(file. read())

        file.seek(0)
        return path, suffix  # Return both path and original extension

    def process_documents(self, uploaded_files: List):
        """Load files, split text, create vector DB."""
        all_docs = []
        temp_paths = []
        errors = []

        try:
            for file in uploaded_files: 
                path, extension = self._persist_streamlit_upload(file)
                temp_paths.append(path)

                print(f"Processing file: {file.name}, Extension: {extension}, Temp path: {path}")

                try:
                    if extension == ".pdf":
                        loader = PyPDFLoader(path)
                    elif extension == ".txt": 
                        loader = TextLoader(path, encoding="utf-8")
                    elif extension == ".docx":
                        loader = Docx2txtLoader(path)
                    else: 
                        errors.append(f"Unsupported file type: {file.name} ({extension})")
                        continue

                    docs = loader.load()
                    
                    if docs: 
                        all_docs.extend(docs)
                        print(f"Loaded {len(docs)} document(s) from {file.name}")
                    else: 
                        errors.append(f"No content extracted from:  {file.name}")
                        
                except Exception as e: 
                    errors. append(f"Error loading {file.name}: {str(e)}")
                    print(f"Error loading {file.name}:  {str(e)}")

            if not all_docs: 
                error_msg = "No valid documents loaded."
                if errors: 
                    error_msg += " Errors: " + "; ".join(errors)
                raise ValueError(error_msg)

            chunks = self.text_splitter.split_documents(all_docs)
            print(f"Created {len(chunks)} chunks from documents")

            vectorstore = Chroma. from_documents(
                documents=chunks,
                embedding=self.embeddings,
                persist_directory="./chroma_db"
            )

            vectorstore.persist()
            return vectorstore

        finally:
            for p in temp_paths: 
                try: 
                    os.remove(p)
                except:
                    pass