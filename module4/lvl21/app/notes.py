from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.auth import CurrentUser


router = APIRouter(prefix="/notes", tags=["notes"])


class NoteCreate(BaseModel):
    text: str = Field(min_length=1, max_length=100)
     
    
class NoteRead(NoteCreate):
    id: int
    owner: str
    
    
notes: dict[int, NoteRead] = {
    1: NoteRead(id=1, text="Купити молоко", owner="vitalik"),
    2: NoteRead(id=2, text="Винести сміття", owner="taras"),
}


@router.get("")
async def list_notes(user: CurrentUser) -> list[NoteRead]:
    return [note for note in notes.values() if note.owner == user]


@router.post("")
async def create_note(data: NoteCreate, user: CurrentUser) -> NoteRead:
    note = NoteRead(id=len(notes)+1, text=data.text, owner=user)
    notes[note.id] = note
    return note


@router.delete("/{note_id}")
async def delete_note(note_id: int, user: CurrentUser):
    note = notes.get(note_id)
    
    if not note or (note.owner != user):
        raise HTTPException(status_code=404, detail="Нотатку не знайдено")
    
    notes.pop(note_id)
    
    return {"success": True}