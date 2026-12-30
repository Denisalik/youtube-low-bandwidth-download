import os
from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv
from fastapi import FastAPI

from src.db import create_db_and_tables, db_cleanup_task, file_cleanup_task, download_n_files
from src.router import ai_router, cleanup_router, disk_router, file_router

load_dotenv()
file_cleanup_hour: int = int(os.getenv("FILE_CLEANUP_HOUR", "1"))
db_cleanup_hour: int = int(os.getenv("DB_CLEANUP_HOUR", "0"))
cleanup_minute: int = int(os.getenv("CLEANUP_MINUTE", "0"))
file_day_of_week: str = os.getenv("FILE_DAY_OF_WEEK", "sun")
night_scheduler_str: str = os.getenv("ENABLE_SCHEDULER", "false")
night_scheduler: bool = night_scheduler_str.strip().lower() in {"true", "1", "yes", "on"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # on startup
    create_db_and_tables()

    scheduler = AsyncIOScheduler(executors={"default": ThreadPoolExecutor(3)})
    # time is used is UTC, to get MSC time you need to add +3
    scheduler.add_job(
        file_cleanup_task,
        CronTrigger(day_of_week=file_day_of_week, hour=file_cleanup_hour, minute=cleanup_minute),
        id="file_cleanup",
    )
    scheduler.add_job(
        db_cleanup_task,
        CronTrigger(hour=db_cleanup_hour, minute=cleanup_minute),
        id="db_cleanup",
    )
    if night_scheduler:
        scheduler.add_job(
            download_n_files,
            CronTrigger(hour=file_cleanup_hour+1, minute=cleanup_minute),
            id="download_3_last_videos",
            args=[3, 60*60],
        )
    scheduler.start()
    yield
    # on exit
    scheduler.shutdown()


app = FastAPI(title="youtube-download-app", lifespan=lifespan)


app.include_router(file_router)
app.include_router(disk_router)
app.include_router(cleanup_router)
app.include_router(ai_router)
