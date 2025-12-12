import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser


def get_google_api_key():
    api_key = os. getenv("GOOGLE_API_KEY")
    if not api_key:
        return None

    api_key = api_key.strip()
    if api_key.startswith(("'", '"')) and api_key. endswith(("'", '"')):
        api_key = api_key[1:-1]

    return api_key


def format_docs(docs):
    """Format retrieved documents into a single string."""
    return "\n\n".join(doc. page_content for doc in docs)


class DocumentQAAgent: 
    def __init__(self, vectorstore):
        api_key = get_google_api_key()
        if not api_key: 
            raise ValueError("GOOGLE_API_KEY not set in environment.")

        # Initialize LLM with updated model name
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",  # Updated from gemini-1.5-flash
            google_api_key=api_key,
            temperature=0
        )

        # Vectorstore retriever
        self. retriever = vectorstore. as_retriever(search_kwargs={"k": 3})

        # Chat history memory
        self.memory = ChatMessageHistory()

        # Prompt template
        prompt = ChatPromptTemplate.from_template("""
You are an intelligent assistant.  Answer ONLY using the provided context. 
If the answer is not in the context, reply with: 
"I don't know based on the provided documents."

Context: 
{context}

Question:
{question}

Answer:
""")

        # Build RAG chain using LCEL (LangChain Expression Language)
        self. rag_chain = (
            {
                "context":  self.retriever | format_docs,
                "question": RunnablePassthrough()
            }
            | prompt
            | self. llm
            | StrOutputParser()
        )

    def ask_question(self, question:  str):
        # Get answer from RAG chain
        answer = self. rag_chain. invoke(question)
        
        # Get source documents separately for display
        source_docs = self.retriever.invoke(question)
        
        return answer, source_docs