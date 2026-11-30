from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from notes import router as notes_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Run database setup
init_db()

# Include the routes from notes.py
app.include_router(notes_router)