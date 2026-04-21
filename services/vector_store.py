from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma as ChromaDB
from config.setting import settings
from utils.text_splitter import split_text
from utils.token_usage import RequestTokenUsage, count_tokens
import os

class VectorService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key=settings.OPENAI_API_KEY
        )
        self.base_path = "vector_db"
    
    def _get_path(self, video_id: str) -> str:
        # har video ka alag folder
        return os.path.join(self.base_path, video_id)
    
    def is_embedding_exists(self, video_id: str) -> bool:
        # check karo folder exist karta hai ya nahi
        path = self._get_path(video_id)
        return os.path.exists(path)
    
    def create_vector_store(
        self,
        text: str,
        video_id: str,
        language: str = "english",
        token_usage: RequestTokenUsage | None = None,
    ):
        # pehle check karo
        if self.is_embedding_exists(video_id):
            print(f"Embedding already exists for {video_id} — loading...")
            return self.load_vector_store(video_id)
        
        # nahi hai toh banao
        chunks = split_text(text, language)
        path = self._get_path(video_id)

        if token_usage:
            embedding_tokens = sum(
                count_tokens(chunk, self.embeddings.model) for chunk in chunks
            )
            token_usage.add_embedding_tokens(embedding_tokens)
            print(f"[notes] text-embedding-3-small tokens: {embedding_tokens}")
        
        vector_store = ChromaDB.from_texts(
            chunks,
            embedding=self.embeddings,
            persist_directory=path
        )
        print(f"Embedding created for {video_id} ✅")
        return vector_store
    
    def load_vector_store(self, video_id: str):
        path = self._get_path(video_id)
        return ChromaDB(
            persist_directory=path,
            embedding_function=self.embeddings
        )
    
    def get_retriever(self, vector_store):
        return vector_store.as_retriever(
            search_kwargs={"k": 3}
        )
