from langchain.schema import HumanMessage, SystemMessage

class IntentClassifier:
    def __init__(self, llm):
        self.llm = llm

    def classify_intent(self, query: str) -> str:
        prompt = f"""
You are an intent classifier. Given the user query below, classify it into one of the following intents:
- fetch_previous_questions
- course_query
- general_chat
- check_question_recurrence

Return only the intent name.

User query:
{query}
"""
        response = self.llm([
            SystemMessage(content="You are an intent classification assistant."),
            HumanMessage(content=prompt)
        ])
        return response.content.strip() 