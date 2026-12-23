from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import db_manager
from app.middleware.logging_middleware import RequestLoggingMiddleware
from app.middleware.error_handler import register_exception_handlers
from app.utils.response import success_response

from app.routers import (
    auth,
    project,
    papers,
    datasets,
    roadmap,
    architecture,
    implementation,
    llm,
    embedding,
    rag,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup database connection
    await db_manager.connect_to_database()
    yield
    # Shutdown database connection
    await db_manager.close_database_connection()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Central Communication Layer API for AI Innovation Mentor Platform",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS configuration
if settings.CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Request logging middleware
app.add_middleware(RequestLoggingMiddleware)

# Exception handlers
register_exception_handlers(app)

# Register feature routers with API prefix
v1_prefix = settings.API_V1_STR
app.include_router(auth.router, prefix=v1_prefix)
app.include_router(project.router, prefix=v1_prefix)
app.include_router(papers.router, prefix=v1_prefix)
app.include_router(datasets.router, prefix=v1_prefix)
app.include_router(roadmap.router, prefix=v1_prefix)
app.include_router(architecture.router, prefix=v1_prefix)
app.include_router(implementation.router, prefix=v1_prefix)
app.include_router(llm.router, prefix=v1_prefix)
app.include_router(embedding.router, prefix=v1_prefix)
app.include_router(rag.router, prefix=v1_prefix)
app.include_router(rag.router)


@app.get("/", tags=["Health"])
@app.get("/health", tags=["Health"])
@app.get(f"{v1_prefix}/health", tags=["Health"])
async def health_check():
    """Health check endpoint to verify backend status."""
    return success_response(
        data={
            "service": settings.PROJECT_NAME,
            "status": "healthy",
            "version": settings.VERSION,
            "database_connected": db_manager.db is not None,
        },
        message="Backend is operating normally",
    )
