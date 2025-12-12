# 📄 Doc-QA-RAG

AI-powered Personal Document Q&A Assistant using RAG (Retrieval-Augmented Generation).

## ✨ Features
- 📁 Upload PDF, TXT, DOCX files
- 🔍 Semantic search with ChromaDB
- 🤖 AI-powered answers using LLM
- 💬 Context-aware responses from your documents

## 🛠️ Tech Stack
- **Frontend:** Streamlit
- **LLM Framework:** LangChain
- **Embeddings:** HuggingFace (all-MiniLM-L6-v2)
- **Vector DB:** ChromaDB
- **LLM:** Groq / Google Gemini

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/Shyam-Code-151/rag-document-assistant. git
cd doc-qa-rag
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up environment variables
```bash
cp .env.example .env
```
Edit `.env` and add your API key:
```
GROQ_API_KEY=your_api_key_here
```

### 4. Run the application
```bash
streamlit run app.py
```

## 📁 Project Structure
```
├── app.py                  # Streamlit UI
├── document_processor. py   # Document loading & vector storage
├── document_qa_agent.py    # RAG chain & LLM integration
├── requirements.txt        # Dependencies
└── . env.example            # Environment template
```

## 🏗️ How It Works

1. **Upload Documents** - Drag and drop PDF, TXT, or DOCX files
2. **Processing** - Documents are chunked and stored as vectors in ChromaDB
3. **Ask Questions** - Type your question in natural language
4. **Get Answers** - AI retrieves relevant context and generates answers

## 📜 License
MIT
