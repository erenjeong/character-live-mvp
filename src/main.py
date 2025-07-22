from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from typing import Optional
import logging
import structlog

from src.core.config import settings
from src.core.database import db
from src.integrations.github_client import github_client
from src.integrations.langchain_client import langchain_client

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer() if settings.log_format == "json" else structlog.dev.ConsoleRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

# Get logger
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting application", env=settings.app_env)
    
    # Connect to databases
    await db.connect_all()
    
    # Initialize GitHub client
    if settings.github_token:
        try:
            github_client.connect()
            logger.info("GitHub client connected")
        except Exception as e:
            logger.warning("Failed to connect GitHub client", error=str(e))
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")
    await db.disconnect_all()


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
    debug=settings.debug,
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "environment": settings.app_env,
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    health_status = {
        "status": "healthy",
        "services": {}
    }
    
    # Check MongoDB
    try:
        if db.mongodb:
            await db.mongodb.command("ping")
            health_status["services"]["mongodb"] = "connected"
    except Exception as e:
        health_status["services"]["mongodb"] = f"error: {str(e)}"
        health_status["status"] = "unhealthy"
    
    # Check Redis
    try:
        if db.redis:
            await db.redis.ping()
            health_status["services"]["redis"] = "connected"
    except Exception as e:
        health_status["services"]["redis"] = f"error: {str(e)}"
        health_status["status"] = "unhealthy"
    
    # Check GitHub
    health_status["services"]["github"] = "configured" if settings.github_token else "not configured"
    
    # Check Linear
    health_status["services"]["linear"] = "configured" if settings.linear_api_key else "not configured"
    
    # Check Context7
    health_status["services"]["context7"] = "configured" if settings.context7_api_key else "not configured"
    
    # Check TaskmasterAI
    health_status["services"]["taskmasterai"] = "configured" if settings.taskmasterai_api_key else "not configured"
    
    # Check Supabase
    health_status["services"]["supabase"] = "configured" if settings.supabase_url and settings.supabase_key else "not configured"
    
    # Check LangChain/OpenAI
    health_status["services"]["langchain"] = "configured" if settings.openai_api_key else "not configured"
    health_status["services"]["langsmith"] = "configured" if settings.langchain_api_key and settings.langchain_tracing_v2 else "not configured"
    
    if health_status["status"] == "unhealthy":
        raise HTTPException(status_code=503, detail=health_status)
    
    return health_status


# Example endpoint for GitHub integration
@app.get("/github/issues")
async def list_github_issues(state: str = "open"):
    """List GitHub issues"""
    if not settings.github_token:
        raise HTTPException(status_code=503, detail="GitHub not configured")
    
    try:
        issues = github_client.list_issues(state=state)
        return {
            "count": len(issues),
            "issues": [
                {
                    "number": issue.number,
                    "title": issue.title,
                    "state": issue.state,
                    "created_at": issue.created_at.isoformat(),
                    "url": issue.html_url,
                }
                for issue in issues
            ]
        }
    except Exception as e:
        logger.error("Failed to list GitHub issues", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


# Example endpoint for LangChain
@app.post("/chat")
async def chat_endpoint(message: str, context: Optional[str] = None):
    """Chat with AI using LangChain"""
    if not settings.openai_api_key:
        raise HTTPException(status_code=503, detail="OpenAI not configured")
    
    try:
        response = await langchain_client.generate_response(message, context)
        
        # Log to LangSmith if configured
        if langchain_client.langsmith_client:
            await langchain_client.log_to_langsmith(
                run_name="chat_endpoint",
                inputs={"message": message, "context": context},
                outputs={"response": response}
            )
        
        return {
            "message": message,
            "response": response,
            "context_used": bool(context)
        }
    except Exception as e:
        logger.error("Failed to generate chat response", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
    )