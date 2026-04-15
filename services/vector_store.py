from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma as ChromaDB
from config.setting import settings 
from utils.text_splitter import split_text 


class VectorService : 
    def __init__(self) :
        self.embeddings = OpenAIEmbeddings(
            api_key=settings.OPENAI_API_KEY 
        )
        
    def create_vector_store(self, text: str) : 
        chunks = split_text(text) 
        vector_store = ChromaDB.from_texts(
            chunks,
            embedding = self.embeddings
        )
        
        return vector_store
    
    def save_vector_store(self, vector_store, path="vector_db") : 
        vector_store.save_local(path)
    
    def load_vector_store(self, path="vector_db") : 
        return ChromaDB.load_local(
            path, 
            self.embeddings,
            allow_dangerous_deserialization=True
        )