from modules.agent.singletons import registry, classifier
from modules.classifier.intent_classifier import IntentClassifier
from modules.agent.services.langgraph_service import langgraph_agent
from configs.llm.gemini_config import llm
from configs.client.client import supabase

intent_classifier = IntentClassifier(llm)

async def query_service(query: str):
    try:
        intent = intent_classifier.classify_intent(query)
        if intent == "fetch_previous_questions":
            course_name = classifier.classify(query)
            if not course_name or course_name not in registry.agents:
                return {
                    "answer": "Sorry, I couldn't determine the course for your query. Please specify the course name."
                }
            questions = registry.fetch_previous_questions(course_name, query, top_k=10)
            if not questions:
                return {
                    "answer": "Sorry, I couldn't find any previous questions related to that."
                }
            formatted = "\n".join(
                f"Trimester: {q['trimester']}, Question: {q['question']}"
                for q in questions
            )
            return {
                "answer": f"Here are some previous questions related to your query:\n{formatted}"
            }
        elif intent == "check_question_recurrence":
            course_name = classifier.classify(query)
            if not course_name or course_name not in registry.agents:
                return {
                    "answer": "Sorry, I couldn't determine the course for your query. Please specify the course name."
                }
            result = registry.check_question_recurrence(course_name, query)
            if result['found']:
                if result['trimester'] and result['trimester'] != 'N/A':
                    return {"answer": f"Yes, this question came previously in {result['trimester']}."}
                else:
                    return {"answer": "Yes, this question came previously but I don't have enough data about the trimester but I can ensure you this came."}
            else:
                return {"answer": "No, this question didn't come previously as of data I have."}
        elif intent == "course_query":
            result = langgraph_agent.run(query)
            return {
                "answer": result["answer"],
                "course": result["course"],
                "isCourseDetected": result["isCourseDetected"],
            }
        else:
            answer = registry.get_fallback_answer(query)
            return {"answer": answer}
    except Exception as e:
        return {"error": str(e)} 