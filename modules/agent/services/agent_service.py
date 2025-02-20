import re
import uuid
import os
import shutil
import logging
from fastapi import UploadFile
from typing import List
from pinecone import ServerlessSpec
from configs.client.client import pinecone_client, supabase
from configs.llm.gemini_config import embedding_model
from utils.extract_and_chunk import (
    clean_text,
    create_chunked_output,
    extract_header,
    extract_questions,
    extract_text_from_pdf,
)
from modules.agent.singletons import registry, classifier

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

logger = logging.getLogger("create_agent")

async def create_agent_service(name: str, description: str, examples: List[str], files: List[UploadFile]):
    try:
        agent_id = str(uuid.uuid4())
        sanitized_name = re.sub(r"[^a-z0-9]+", "-", name.lower())
        namespace = f"course-{sanitized_name.strip('-')}"
        all_chunks = []
        logger.info(f"Starting agent creation for course '{name}' with namespace '{namespace}'")
        for file in files:
            file_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}_{file.filename}")
            try:
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
                logger.info(f"Saved uploaded file to {file_path}")
                with open(file_path, "rb") as f:
                    text = extract_text_from_pdf(f)
                logger.info(f"Extracted text from {file.filename}")
                header = extract_header(text)
                cleaned = clean_text(text)
                questions = extract_questions(cleaned)
                chunks = create_chunked_output(header, questions)
                logger.info(f"Created {len(chunks)} chunks from {file.filename}")
                for chunk in chunks:
                    chunk["course_name"] = name
                    chunk["agent_id"] = agent_id
                    all_chunks.append(chunk)
            except Exception as e:
                logger.error(f"Failed processing file {file.filename}: {e}")
                raise
        try:
            supabase.table("agents").insert(
                {
                    "id": agent_id,
                    "course_name": name,
                    "namespace": namespace,
                    "description": description,
                    "example_queries": examples,
                }
            ).execute()
            logger.info(f"Inserted agent metadata into Supabase for '{name}'")
        except Exception as e:
            logger.error(f"Failed inserting metadata to Supabase: {e}")
            raise
        texts = [c["content"] for c in all_chunks]
        embeddings = []
        try:
            embeddings = embedding_model.embed_documents(texts)
            logger.info(f"Generated embeddings for {len(texts)} chunks")
        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            raise
        embedding_dim = len(embeddings[0]) if embeddings else 768
        try:
            if not pinecone_client.has_index(namespace):
                pinecone_client.create_index(
                    name=namespace,
                    dimension=embedding_dim,
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1",
                    ),
                )
                logger.info(f"Created Pinecone index '{namespace}' with dimension {embedding_dim}")
            else:
                logger.info(f"Pinecone index '{namespace}' already exists")
        except Exception as e:
            logger.error(f"Pinecone index creation/check failed: {e}")
            raise
        try:
            vectors = [
                {
                    "id": f"{chunk['question_id']}_{uuid.uuid4()}",
                    "values": embedding,
                    "metadata": chunk,
                }
                for chunk, embedding in zip(all_chunks, embeddings)
            ]
            index = pinecone_client.Index(namespace)
            index.upsert(vectors)
            logger.info(f"Upserted {len(vectors)} vectors into Pinecone index '{namespace}'")
        except Exception as e:
            logger.error(f"Pinecone upsert failed: {e}")
            raise
        try:
            registry.register_agent(name)
            classifier.load_courses(
                [{"course_name": name, "example_queries": examples}]
            )
            logger.info(f"Registered new agent '{name}' and updated classifier")
        except Exception as e:
            logger.error(f"Agent registry/classifier update failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise
        return {"status": "agent created", "agent_id": agent_id}
    except Exception as e:
        logger.error(f"Agent creation failed: {e}")
        return {"status": "error", "message": str(e)} 