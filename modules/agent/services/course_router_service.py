from modules.agent.singletons import registry, classifier

class CourseRouterNode:
    REFUSAL_PHRASE_TEMPLATE = "I can only answer questions about the '{}' course."

    def __init__(self, classifier, registry):
        self.classifier = classifier
        self.registry = registry

    def run(self, query: str) -> dict:
        course_name = self.classifier.classify(query)
        is_course_detected = course_name in self.registry.agents
        if is_course_detected:
            answer = self.registry.get_answer(course_name, query)
            refusal_phrase = self.REFUSAL_PHRASE_TEMPLATE.format(course_name)
            if refusal_phrase in answer:
                # Course agent refused - fallback to chit-chat/general fallback agent
                answer = self.registry.get_fallback_answer(query)
                return {
                    "answer": answer,
                    "course": None,
                    "isCourseDetected": False
                }
            return {
                "answer": answer,
                "course": course_name,
                "isCourseDetected": True
            }
        else:
            # No course matched, fallback agent
            answer = self.registry.get_fallback_answer(query)
            return {
                "answer": answer,
                "course": None,
                "isCourseDetected": False
            }

# Singleton instance for use in services
course_router_service = CourseRouterNode(classifier=classifier, registry=registry) 