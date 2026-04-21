import os 
from dotenv import load_dotenv 


load_dotenv() 

class Settings : 
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY")
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY")
    MONGODB_URL: str = os.getenv("MONGODB_URL")
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME")
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN")
    
    
settings = Settings() 
