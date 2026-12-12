"""Application entrypoint: wires routers, CORS and error handling."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import database
from .errors import AppError
from .routers import auth, bookings, events


@asynccontextmanager
async def lifespan(_: FastAPI):
    database.Base.metadata.create_all(database.engine)
    yield


app = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)
