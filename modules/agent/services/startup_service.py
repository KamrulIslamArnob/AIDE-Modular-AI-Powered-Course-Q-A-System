from modules.agent.agent_registry import AgentRegistry
from modules.classifier.course_classifier import CourseClassifier
from configs.client.client import supabase
import logging

def startup_init(registry: AgentRegistry, classifier: CourseClassifier):
    courses = supabase.table("agents").select("*").execute().data
    classifier.load_courses(courses)
    for c in courses:
        try:
            registry.register_agent(c["course_name"])
        except Exception as e:
            logging.error(f"Failed to register agent '{c['course_name']}': {e}")
    # Register fallback agent on startup
    registry.register_fallback_agent() 