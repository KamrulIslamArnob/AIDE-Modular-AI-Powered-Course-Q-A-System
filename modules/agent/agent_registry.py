import re
from typing import Dict
from langchain.chains import RetrievalQA
from langchain_pinecone import Pinecone as VectorstorePinecone
from configs.pinecone.pinecone_config import pinecone
from configs.llm.gemini_config import llm, embedding_model, preprocess_query_with_llm
from langchain.prompts import PromptTemplate
from configs.client.client import pinecone_client
import logging


class AgentRegistry:
    def __init__(self):
        self.agents: Dict[str, RetrievalQA] = {}
        self.embedding_model = embedding_model
        self.llm = llm

    def register_agent(self, course_name: str):
        sanitized_name = re.sub(r"[^a-z0-9]+", "-", course_name.lower())
        index_name = f"course-{sanitized_name.strip('-')}"

        vectorstore = VectorstorePinecone.from_existing_index(
            index_name=index_name, embedding=embedding_model, namespace=index_name
        )

        retriever = vectorstore.as_retriever()
        qa_prompt = PromptTemplate(
    template="""
Your name is AIDE, an expert assistant for the course '{course_name}'.

You must ONLY answer questions related to the course content using the provided context.

If the question is chit-chat, greetings, or personal inquiries, or if it is unrelated to the course content, DO NOT answer it here. Instead, respond exactly with:

"I can only answer questions about the '{course_name}' course."

Context:
{context}

Question: {question}

Answer:
""",
    input_variables=["context", "question"],
    partial_variables={"course_name": course_name},
)


        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            retriever=retriever,
            return_source_documents=False,
            chain_type_kwargs={"prompt": qa_prompt},
        )
        self.agents[course_name] = qa_chain

    def get_answer(self, course_name: str, query: str) -> str:
        if course_name not in self.agents:
            raise ValueError(f"Agent for {course_name} not found.")
        return self.agents[course_name].run(query)

    def register_fallback_agent(self):
        fallback_prompt = PromptTemplate(
            template="""
You are AIDE, a helpful assistant.

- You can respond to greetings, personal questions, and casual conversation naturally.
- If a question asks for factual information outside any known course context, politely respond:
  "I'm here to help you with questions about specific courses only. Sorry, I can't answer that."

Do NOT attempt to answer any questions outside course scope or make up answers.

Question: {question}

Answer:
""",
            input_variables=["question"],
        )

        # fallback agent is a simple LLM chain (no retrieval, just chat/refusal)
        from langchain.chains import LLMChain

        fallback_chain = LLMChain(llm=self.llm, prompt=fallback_prompt)
        self.agents["fallback"] = fallback_chain

    def get_fallback_answer(self, query: str) -> str:
        return self.agents["fallback"].run(query)

    def fetch_previous_questions(self, course_name: str, query: str, top_k=5) -> list:
        """
        Search the course Pinecone index with the query and return previous questions with metadata.
        """
        results = []
        try:
            sanitized_name = re.sub(r"[^a-z0-9]+", "-", course_name.lower())
            index_name = f"course-{sanitized_name.strip('-')}"

            # Get Pinecone index
            index = pinecone_client.Index(index_name)

            # Preprocess the query using Gemini LLM
            processed_query = preprocess_query_with_llm(query)
            query_embedding = self.embedding_model.embed_query(processed_query)

            # Query Pinecone for top_k nearest vectors
            response = index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )

            # Extract questions and metadata from results
            for match in response['matches']:
                metadata = match.get('metadata', {})
                question_text = metadata.get('content', '')
                trimester = metadata.get('trimester', 'N/A')
                course_name = metadata.get('course_name', course_name)
                question_id = metadata.get('question_id', 'N/A')
                course_title = metadata.get('course_title', 'N/A')
                # Add more metadata if available
                results.append({
                    'question': question_text,
                    'trimester': trimester,
                    'course_name': course_name,
                    'question_id': question_id,
                    'course_title': course_title,
                })
        except Exception as e:
            logging.error(f"Error fetching previous questions: {e}")
        return results

    def check_question_recurrence(self, course_name: str, query: str, threshold=0.8) -> dict:
        """
        Check if a question has appeared previously in the course's Pinecone index.
        Returns {'found': bool, 'trimester': str or None}.
        """
        try:
            sanitized_name = re.sub(r"[^a-z0-9]+", "-", course_name.lower())
            index_name = f"course-{sanitized_name.strip('-')}"
            index = pinecone_client.Index(index_name)
            # Preprocess the query using Gemini LLM
            processed_query = preprocess_query_with_llm(query)
            query_embedding = self.embedding_model.embed_query(processed_query)
            response = index.query(
                vector=query_embedding,
                top_k=5,
                include_metadata=True
            )
            normalized_query = processed_query.strip().lower()
            for match in response['matches']:
                score = match.get('score', 0)
                metadata = match.get('metadata', {})
                trimester = metadata.get('trimester', 'N/A')
                candidate_question = metadata.get('content', '').strip().lower()
                # Accept if above threshold or exact match
                if score >= threshold or candidate_question == normalized_query:
                    return {'found': True, 'trimester': trimester}
            return {'found': False, 'trimester': None}
        except Exception as e:
            logging.error(f"Error checking question recurrence: {e}")
            return {'found': False, 'trimester': None} 