from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .routers import workflows, executions, incidents, recovery, database, dashboard, notifications, audit
from .routers import settings as settings_router
from .utils.error_handlers import APIException, api_exception_handler, global_exception_handler
from .utils.logger import get_logger
from .database import init_db

logger = get_logger(__name__)

app = FastAPI(title=settings.PROJECT_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(APIException, api_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

app.include_router(workflows.router, prefix="/api/workflows", tags=["workflows"])
app.include_router(executions.router, prefix="/api/executions", tags=["executions"])
app.include_router(incidents.router, prefix="/api/incidents", tags=["incidents"])
app.include_router(recovery.router, prefix="/api/recovery", tags=["recovery"])
app.include_router(database.router, prefix="/api/database", tags=["database"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])
app.include_router(audit.router, prefix="/api/audit", tags=["audit"])
app.include_router(settings_router.router, prefix="/api/settings", tags=["settings"])

@app.on_event("startup")
async def startup_event():
    logger.info(f"Starting {settings.PROJECT_NAME} backend...")
    init_db()
    logger.info("Database initialized.")

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "WorkflowX"
    }

@app.get("/")
def read_root():
    return {"message": "Welcome to WorkflowX Backend API"}
