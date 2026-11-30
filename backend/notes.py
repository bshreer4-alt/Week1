from fastapi import APIRouter, HTTPException
from database import get_db_connection
from models import Note
import datetime

# We use APIRouter to group routes together
router = APIRouter()

@router.get("/notes")
def get_notes():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes")
    rows = cursor.fetchall()
    conn.close()
    
    notes_list = [{"id": row["id"], "text": row["text"], "created_at": row["created_at"]} for row in rows]
    return {"notes": notes_list}

@router.post("/notes")
def create_note(note: Note):
    conn = get_db_connection()
    cursor = conn.cursor()
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("INSERT INTO notes (text, created_at) VALUES (?, ?)", (note.text, current_time))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    
    return {"message": "Note added successfully!", "note": {"id": new_id, "text": note.text, "created_at": current_time}}

@router.put("/notes/{note_id}")
def update_note(note_id: int, updated_note: Note):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
    if cursor.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Note not found")
        
    cursor.execute("UPDATE notes SET text = ? WHERE id = ?", (updated_note.text, note_id))
    conn.commit()
    conn.close()
    
    return {"message": "Note updated successfully!"}

@router.delete("/notes/{note_id}")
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