from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine
from app.models import Base
from app.api.router import api_router
from app.services.scheduler_service import SchedulerService

# Configure logging format
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("main")

def _ensure_task_email_column() -> None:
    """Ensure the tasks table has an email column when the application starts."""
    with engine.connect() as conn:
        existing_columns = conn.execute(text("PRAGMA table_info('tasks')")).fetchall()
        if not any(row[1] == 'email' for row in existing_columns):
            logger.info("Adding missing 'email' column to tasks table.")
            conn.execute(text("ALTER TABLE tasks ADD COLUMN email VARCHAR"))
            conn.commit()

def _ensure_user_id_columns() -> None:
    """Ensure Task, Goal, and Memory tables have user_id columns for multi-user support."""
    with engine.connect() as conn:
        for table_name in ['tasks', 'goals', 'memory']:
            existing_columns = conn.execute(text(f"PRAGMA table_info('{table_name}')")).fetchall()
            if not any(row[1] == 'user_id' for row in existing_columns):
                logger.info(f"Adding missing 'user_id' column to {table_name} table.")
                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN user_id INTEGER"))
                conn.commit()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan events to manage resources.
    Triggers DB schema creation and APScheduler initialization on startup.
    """
    logger.info("Initializing Database Tables...")
    Base.metadata.create_all(bind=engine)
    _ensure_task_email_column()
    _ensure_user_id_columns()
    
    logger.info("Starting background reminder scheduler...")
    SchedulerService.start()
    SchedulerService.load_pending_reminders()
    
    yield
    
    logger.info("Stopping background reminder scheduler...")
    SchedulerService.shutdown()


app = FastAPI(
    title="⚡ AI Productivity Agent",
    description="A complete, production-ready AI Productivity Agent backend. "
                "Provides task management, goal tracking, persistent user memories, "
                "and an autonomous LangGraph agent powered by Groq and APScheduler.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Router containing all endpoints
app.include_router(api_router)


@app.get("/", response_class=HTMLResponse, tags=["Home"])
def home_page():
    """
    A stunning, premium landing page for the AI Productivity Agent backend.
    Showcases system status and capabilities using modern dark-mode glassmorphism.
    """
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>AI Productivity Agent Dashboard</title>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap" rel="stylesheet">
        <style>
            :root {
                --bg-primary: #0a0b10;
                --bg-secondary: rgba(255, 255, 255, 0.03);
                --border-color: rgba(255, 255, 255, 0.08);
                --glow-color: rgba(99, 102, 241, 0.15);
                --text-primary: #f3f4f6;
                --text-secondary: #9ca3af;
                --accent-gradient: linear-gradient(135deg, #818cf8 0%, #c084fc 100%);
                --accent-green: #34d399;
            }

            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }

            body {
                font-family: 'Plus Jakarta Sans', sans-serif;
                background-color: var(--bg-primary);
                color: var(--text-primary);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                overflow-x: hidden;
                position: relative;
            }

            /* Decorative Background Glows */
            body::before, body::after {
                content: '';
                position: absolute;
                width: 400px;
                height: 400px;
                border-radius: 50%;
                filter: blur(100px);
                z-index: 0;
                pointer-events: none;
            }

            body::before {
                top: 10%;
                left: 10%;
                background: rgba(99, 102, 241, 0.12);
            }

            body::after {
                bottom: 10%;
                right: 10%;
                background: rgba(192, 132, 252, 0.12);
            }

            .container {
                max-width: 800px;
                width: 90%;
                background: rgba(255, 255, 255, 0.02);
                backdrop-filter: blur(16px);
                -webkit-backdrop-filter: blur(16px);
                border: 1px solid var(--border-color);
                border-radius: 24px;
                padding: 48px;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5), 0 0 40px var(--glow-color);
                z-index: 10;
                text-align: center;
                animation: fadeIn 0.8s ease-out;
            }

            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(20px); }
                to { opacity: 1; transform: translateY(0); }
            }

            h1 {
                font-family: 'Outfit', sans-serif;
                font-size: 3rem;
                font-weight: 800;
                background: var(--accent-gradient);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 12px;
                letter-spacing: -0.5px;
            }

            .subtitle {
                font-size: 1.1rem;
                color: var(--text-secondary);
                margin-bottom: 40px;
                font-weight: 300;
            }

            .status-badge {
                display: inline-flex;
                align-items: center;
                background: rgba(52, 211, 153, 0.1);
                border: 1px solid rgba(52, 211, 153, 0.2);
                color: var(--accent-green);
                padding: 8px 16px;
                border-radius: 30px;
                font-size: 0.9rem;
                font-weight: 600;
                margin-bottom: 40px;
                gap: 8px;
            }

            .status-dot {
                width: 8px;
                height: 8px;
                background-color: var(--accent-green);
                border-radius: 50%;
                animation: pulse 1.8s infinite;
            }

            @keyframes pulse {
                0% { transform: scale(0.9); opacity: 0.6; }
                50% { transform: scale(1.2); opacity: 1; }
                100% { transform: scale(0.9); opacity: 0.6; }
            }

            .grid {
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 20px;
                margin-bottom: 40px;
                text-align: left;
            }

            .card {
                background: var(--bg-secondary);
                border: 1px solid var(--border-color);
                border-radius: 16px;
                padding: 24px;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }

            .card:hover {
                transform: translateY(-4px);
                border-color: rgba(129, 140, 248, 0.4);
                box-shadow: 0 10px 20px -5px rgba(99, 102, 241, 0.1);
            }

            .card h3 {
                font-family: 'Outfit', sans-serif;
                font-size: 1.2rem;
                margin-bottom: 8px;
                color: var(--text-primary);
                font-weight: 600;
            }

            .card p {
                font-size: 0.9rem;
                color: var(--text-secondary);
                line-height: 1.5;
            }

            .btn-group {
                display: flex;
                justify-content: center;
                gap: 16px;
            }

            .btn {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                font-family: 'Outfit', sans-serif;
                font-weight: 600;
                font-size: 1rem;
                padding: 14px 28px;
                border-radius: 12px;
                text-decoration: none;
                transition: all 0.2s ease;
                cursor: pointer;
            }

            .btn-primary {
                background: var(--accent-gradient);
                color: #fff;
                border: none;
                box-shadow: 0 4px 15px rgba(129, 140, 248, 0.4);
            }

            .btn-primary:hover {
                box-shadow: 0 6px 20px rgba(129, 140, 248, 0.6);
                transform: translateY(-1px);
            }

            .btn-secondary {
                background: rgba(255, 255, 255, 0.05);
                color: var(--text-primary);
                border: 1px solid var(--border-color);
            }

            .btn-secondary:hover {
                background: rgba(255, 255, 255, 0.08);
                border-color: rgba(255, 255, 255, 0.2);
            }

            footer {
                margin-top: 40px;
                font-size: 0.8rem;
                color: rgba(255, 255, 255, 0.3);
                z-index: 10;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="status-badge">
                <span class="status-dot"></span>
                API Engine Operational
            </div>
            <h1>AI Productivity Agent</h1>
            <p class="subtitle">FastAPI Backend is running successfully. Powering schedules, goals, memories, and conversational intelligence.</p>
            
            <div class="grid">
                <div class="card">
                    <h3>💬 LangGraph Workflow</h3>
                    <p>Natural language task creation, query, completion, goal scheduling, and custom memory updates in a single agent step.</p>
                </div>
                <div class="card">
                    <h3>⏰ Dynamic Reminders</h3>
                    <p>Powered by APScheduler. Tracks and runs scheduled email notifications, recovering future tasks automatically on restart.</p>
                </div>
                <div class="card">
                    <h3>🗄️ Relational Persistence</h3>
                    <p>Robust storage for tasks, reminders, goals, and user details using SQLAlchemy and SQLite.</p>
                </div>
                <div class="card">
                    <h3>🛠️ Modular REST API</h3>
                    <p>Separate endpoints for CRUD actions, allowing complete programmatic access alongside natural language chat.</p>
                </div>
            </div>

            <div class="btn-group">
                <a href="/docs" class="btn btn-primary">Open Swagger OpenAPI Docs</a>
                <a href="/redoc" class="btn btn-secondary">Alternative ReDoc</a>
            </div>
        </div>
        <footer>AI Productivity Agent Backend &copy; 2026. Made with Google Gemini.</footer>
    </body>
    </html>
    """
