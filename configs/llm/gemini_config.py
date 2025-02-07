from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv
# Load environment variables from .env file
load_dotenv()

# Supabase configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

embedding_model = GoogleGenerativeAIEmbeddings(
    model="models/embedding-001", google_api_key=GEMINI_API_KEY
)
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash", google_api_key=GEMINI_API_KEY
)

def preprocess_query_with_llm(query: str) -> str:
    """
    Use Gemini LLM to extract the core question from a user query, removing meta-phrases like 'did this question come previously', etc.
    """
    prompt = f"""
You are a helpful assistant. Given the following user query, extract and return only the core question or statement that should be checked for recurrence or classification. Remove any meta-questions like 'did this question come previously', 'did this question come earlier', or similar phrases. Only return the cleaned question, nothing else.

User Query:
{query}

Core Question:"""
    response = llm.invoke(prompt)
    return response.content.strip()
