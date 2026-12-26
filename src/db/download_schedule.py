import random
import time

from sqlmodel import Session, asc, select

from .engine import engine
from .download_file import download_file
from src.entity import File, FileState


def download_n_files(n: int, wait_time_in_seconds: int):
    with Session(engine) as session:
        statement = select(File).where(File.state == FileState.start).order_by(asc(File.id)).limit(n)
        files = session.exec(statement).all()
        for file in files:
            format = "720" if "/shorts/" in file.url or "/clip" in file.url else "audio"
            if file.id is not None:
                download_file(file.id, format)
                time.sleep(max(wait_time_in_seconds*0.5, random.gauss(mu=wait_time_in_seconds, sigma=60)))