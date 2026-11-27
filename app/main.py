
from fastapi import FastAPI

from app.llm import ask_assistant
from app.routes import router as product_router
from app.schemas import ChatRequest, ChatResponse

app = FastAPI(
    title="AI Product Catalogue Assistant",
    description="Backend APIs for managing and searching digital gadget products.",
    version="1.0.0",
    docs_url=None,
    redoc_url=None
)

# Register product routes
app.include_router(product_router)


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    return ChatResponse(answer=ask_assistant(request.question))


@app.get("/")
def home():

    return {
        "message": "Welcome to AI Product Catalogue Assistant",
         "status": "Application is running"
    }

@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }