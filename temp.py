# import os
# from supabase import create_client, Client
# import pinecone

# SUPABASE_URL = os.getenv("SUPABASE_URL")
# SUPABASE_KEY = os.getenv("SUPABASE_KEY")
# PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
# PINECONE_ENV = os.getenv("PINECONE_ENV")

# # Supabase client
# supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# # Pinecone init
# pinecone.init(api_key=PINECONE_API_KEY, environment=PINECONE_ENV)



# from pydantic import BaseModel
# from typing import List
# from fastapi import UploadFile

# class CreateAgentRequest(BaseModel):
#     name: str
#     description: str
#     examples: List[str]

# class QueryRequest(BaseModel):
#     query: str


# import fitz  # PyMuPDF

# def extract_text_from_pdf(file_path: str) -> List[str]:
#     doc = fitz.open(file_path)
#     text_chunks = []
#     for page in doc:
#         text = page.get_text()
#         # Simple chunking by paragraphs or fixed size
#         paragraphs = text.split("\n\n")
#         text_chunks.extend(paragraphs)
#     return text_chunks



# from langchain.vectorstores import Pinecone
# from langchain.embeddings.openai import OpenAIEmbeddings

# def create_pinecone_index(namespace: str, texts: List[str]):
#     embeddings = OpenAIEmbeddings()
#     index = Pinecone.from_texts(texts, embeddings, namespace=namespace)
#     return index




# from typing import Dict
# from langchain.chains import RetrievalQA
# from langchain.chat_models import ChatOpenAI

# class AgentRegistry:
#     def __init__(self):
#         self.agents: Dict[str, RetrievalQA] = {}
#         self.embedding_model = OpenAIEmbeddings()
#         self.llm = ChatOpenAI(model="gpt-4")

#     def register_agent(self, course_name: str):
#         namespace = f"course-{course_name.lower()}"
#         retriever = Pinecone.from_existing_index(namespace=namespace).as_retriever()
#         qa_chain = RetrievalQA.from_chain_type(llm=self.llm, retriever=retriever)
#         self.agents[course_name] = qa_chain

#     def get_answer(self, course_name: str, query: str) -> str:
#         if course_name not in self.agents:
#             raise ValueError(f"Agent for {course_name} not found.")
#         return self.agents[course_name].run(query)








# import numpy as np
# from sentence_transformers import SentenceTransformer
# from numpy.linalg import norm

# class CourseClassifier:
#     def __init__(self):
#         self.model = SentenceTransformer('all-MiniLM-L6-v2')
#         self.course_embeddings = {}  # course_name -> embedding vector

#     def load_courses(self, courses):
#         for course in courses:
#             examples = course['example_queries']
#             emb = self.model.encode(examples)
#             centroid = np.mean(emb, axis=0)
#             self.course_embeddings[course['course_name']] = centroid / norm(centroid)

#     def classify(self, query: str) -> str:
#         q_emb = self.model.encode([query])[0]
#         q_emb = q_emb / norm(q_emb)
#         similarities = {
#             course: np.dot(q_emb, centroid)
#             for course, centroid in self.course_embeddings.items()
#         }
#         return max(similarities, key=similarities.get)





# from fastapi import FastAPI, UploadFile, File, Form
# from typing import List
# from clients import supabase
# from models import CreateAgentRequest, QueryRequest
# from agent_registry import AgentRegistry
# from classifier import CourseClassifier
# import uuid
# import shutil
# import os

# app = FastAPI()
# registry = AgentRegistry()
# classifier = CourseClassifier()

# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# @app.on_event("startup")
# def startup_event():
#     courses = supabase.table("agents").select("*").execute().data
#     classifier.load_courses(courses)
#     for c in courses:
#         registry.register_agent(c['course_name'])

# @app.post("/admin/create_agent")
# async def create_agent(name: str = Form(...), description: str = Form(...), examples: List[str] = Form(...), files: List[UploadFile] = File(...)):
#     # Save files locally
#     texts = []
#     for file in files:
#         file_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}_{file.filename}")
#         with open(file_path, "wb") as buffer:
#             shutil.copyfileobj(file.file, buffer)
#         texts.extend(extract_text_from_pdf(file_path))

#     # Store metadata to Supabase
#     agent_id = str(uuid.uuid4())
#     supabase.table("agents").insert({
#         "id": agent_id,
#         "course_name": name,
#         "namespace": f"course-{name.lower()}",
#         "description": description,
#         "example_queries": examples
#     }).execute()

#     # Upload text chunks to Pinecone
#     create_pinecone_index(f"course-{name.lower()}", texts)

#     # Register new agent
#     registry.register_agent(name)
#     classifier.load_courses([{"course_name": name, "example_queries": examples}])

#     return {"status": "agent created"}

# @app.post("/ask")
# async def ask(request: QueryRequest):
#     course = classifier.classify(request.query)
#     answer = registry.get_answer(course, request.query)
#     return {"course": course, "answer": answer}
