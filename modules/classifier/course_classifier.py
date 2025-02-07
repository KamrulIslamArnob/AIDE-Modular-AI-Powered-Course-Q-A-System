from typing import List
from langchain.schema import HumanMessage, SystemMessage
from configs.llm.gemini_config import llm  # or ChatOpenAI if you're using GPT-4

class CourseClassifier:
    def __init__(self):
        self.courses = []

    def load_courses(self, courses: List[dict]):
        """
        courses: List of dicts with keys: 'course_name' and 'example_queries' (List[str])
        """
        self.courses = courses

    def classify(self, query: str) -> str:
        prompt = self._build_prompt(query)
        response = llm([SystemMessage(content="You are a helpful course classifier."), HumanMessage(content=prompt)])
        return response.content.strip()

    def _build_prompt(self, query: str) -> str:
        examples_block = "\n\n".join(
            f"Course: {course['course_name']}\nExamples:\n" +
            "\n".join(f"- {ex}" for ex in course['example_queries'])
            for course in self.courses
        )

        return f"""Given the user query below, identify the most relevant course from the options.

Courses and Example Queries:
{examples_block}

User Query:
{query}

Return only the course name.""" 