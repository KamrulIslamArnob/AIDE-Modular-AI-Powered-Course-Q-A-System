from modules.agent.services.course_router_service import course_router_service

class LangGraphAgent:
    def __init__(self, router_node):
        self.router_node = router_node

    def run(self, query: str) -> dict:
        # Here you could extend to more complex orchestration or multi-hop logic
        return self.router_node.run(query)

# Singleton instance for use in services
langgraph_agent = LangGraphAgent(router_node=course_router_service) 