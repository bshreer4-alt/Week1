from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import datetime # NEW: We need this for the timestamp

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    # NEW: Added a 'created_at' column that automatically gets the current time
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# We need two models now: one for creating, one for updating
class Note(BaseModel):
    text: str

@app.get("/notes")
def get_notes():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes")
    rows = cursor.fetchall()
    conn.close()
    
    # NEW: Include the created_at time in the response
    notes_list = [{"id": row["id"], "text": row["text"], "created_at": row["created_at"]} for row in rows]
    return {"notes": notes_list}

@app.post("/notes")
def create_note(note: Note):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # NEW: Generate the current date and time
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("INSERT INTO notes (text, created_at) VALUES (?, ?)", (note.text, current_time))
    conn.commit()
    
    new_id = cursor.lastrowid
    conn.close()
    
    return {"message": "Note added successfully!", "note": {"id": new_id, "text": note.text, "created_at": current_time}}

# NEW: PUT Route to update an existing note
@app.put("/notes/{note_id}")
def update_note(note_id: int, updated_note: Note):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if it exists
    cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
    if cursor.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
        
    # Update the text
    cursor.execute("UPDATE notes SET text = ? WHERE id = ?", (updated_note.text, note_id))
    conn.commit()
    conn.close()
    
    return {"message": "Note updated successfully!"}

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
    if cursor.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
        
    cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()
    
    return {"message": "Note deleted successfully!"}