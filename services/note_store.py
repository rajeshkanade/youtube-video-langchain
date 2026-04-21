# services/notes_service.py

from config.database import get_database
from datetime import datetime

class NotesStoreService:

    def get_collection(self, name: str):
        return get_database()[name]

    # chunk notes
    async def get_chunk_notes(self, video_id: str, chunk_index: int):
        col = self.get_collection("chunk_notes")
        return await col.find_one({
            "video_id": video_id,
            "chunk_index": chunk_index
        })

    async def save_chunk_notes(self, video_id: str, chunk_index: int, notes: str):
        col = self.get_collection("chunk_notes")
        await col.insert_one({
            "video_id": video_id,
            "chunk_index": chunk_index,
            "notes": notes,
            "created_at": datetime.now()
        })
    # chunk notes
    async def get_progressive_notes(self, video_id: str, chunk_index: int):
        col = self.get_collection("progressive_notes")
        return await col.find_one({
            "video_id": video_id,
            "chunk_index": chunk_index
        })

    async def save_progressive_notes(self, video_id: str, chunk_index: int, notes: str):
        col = self.get_collection("progressive_notes")
        await col.insert_one({
            "video_id": video_id,
            "chunk_index": chunk_index,
            "notes": notes,
            "created_at": datetime.now()
        })
    # final video notes
    async def get_video_notes(self, video_id: str):
        col = self.get_collection("video_notes")
        return await col.find_one({"video_id": video_id})

    async def save_video_notes(self, video_id: str, final_notes: str):
        col = self.get_collection("video_notes")
        await col.insert_one({
            "video_id": video_id,
            "final_notes": final_notes,
            "created_at": datetime.now()
        })