from fastapi import FastAPI
from modules.agent.routes.agent_routes import router as agent_router
from modules.agent.routes.query_routes import router as query_router
from modules.agent.singletons import registry, classifier
from modules.agent.services.startup_service import startup_init
import logging

app = FastAPI()

# Include routers
app.include_router(agent_router)
app.include_router(query_router)

# Set up logger
logging.basicConfig(level=logging.INFO)

@app.on_event("startup")
def on_startup():
    startup_init(registry, classifier)
