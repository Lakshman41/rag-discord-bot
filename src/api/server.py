"""
FastAPI server for health checks and monitoring
"""
import asyncio
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from src.api.health import health_checker
from src.api.faq_manager import router as faq_router

app = FastAPI(
    title="RAG Discord Bot API",
    description="Health monitoring and FAQ management API for the RAG Discord Bot",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include FAQ management routes
app.include_router(faq_router)

# Mount static files
app.mount("/static", StaticFiles(directory="src/api/static"), name="static")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    status = health_checker.get_health_status()
    status_code = 200 if status["status"] == "healthy" else 503
    return JSONResponse(content=status, status_code=status_code)

@app.get("/")
async def root():
    """Root endpoint - redirect to FAQ management interface"""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/index.html")

@app.get("/api")
async def api_info():
    """API information endpoint"""
    return {
        "message": "RAG Discord Bot API",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "faq_management": "/static/index.html",
            "faq_api": "/api/faq/"
        }
    }

@app.get("/status")
async def status():
    """Simple status check"""
    return {
        "status": "healthy" if health_checker.is_healthy() else "unhealthy",
        "service": "rag-discord-bot"
    }

@app.post("/reload-rag")
async def reload_rag_system():
    """Reload the RAG system with current FAQ file"""
    try:
        # This would need to be implemented in the bot manager
        # For now, return a message that restart is needed
        return {
            "success": True,
            "message": "RAG system reload requested. Bot restart required to apply changes.",
            "note": "Use 'docker-compose restart' to apply FAQ changes"
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )

async def start_server(port: int = 8001):
    """Start the FastAPI server"""
    import uvicorn
    config = uvicorn.Config(
        app=app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
    server = uvicorn.Server(config)
    await server.serve()
