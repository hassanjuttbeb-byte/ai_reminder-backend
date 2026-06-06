from sqlalchemy.orm import Session
from typing import Dict, Optional
from app.models.memory import Memory

class MemoryService:
    @staticmethod
    def get_memory(db: Session, key: str, user_id: int | None = None) -> Optional[str]:
        """Retrieves the value of a key from user memory."""
        query = db.query(Memory).filter(Memory.key == key)
        if user_id is not None:
            query = query.filter(Memory.user_id == user_id)
        record = query.first()
        return record.value if record else None

    @staticmethod
    def store_memory(db: Session, key: str, value: str, user_id: int | None = None) -> Memory:
        """Stores or updates a key-value pair in user memory."""
        # Standardize key (lowercase, stripped)
        clean_key = key.strip().lower()
        
        query = db.query(Memory).filter(Memory.key == clean_key)
        if user_id is not None:
            query = query.filter(Memory.user_id == user_id)
        record = query.first()
        
        if record:
            record.value = value
        else:
            record = Memory(key=clean_key, value=value, user_id=user_id)
            db.add(record)
            
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def get_all_memories(db: Session, user_id: int | None = None) -> Dict[str, str]:
        """Retrieves all stored facts from user memory as a dictionary."""
        query = db.query(Memory)
        if user_id is not None:
            query = query.filter(Memory.user_id == user_id)
        records = query.all()
        return {record.key: record.value for record in records}
