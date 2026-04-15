from fastapi import APIRouter 
from models.summary import RequestSummary
from services.transcript import Transcript
from models.ask import RequestAsk
from services.llm import LLM
from services.vector_store import VectorService


router = APIRouter() 
vector_service = VectorService() 
llm = LLM()

@router.get("/")
def say_hello() : 
    return {'message' : "hello"} 


@router.post("/summary") 
def generate_summary(request : RequestSummary) : 
    print("request1",request)
    t = Transcript() 
    transcript = t.generate_transcript(request.videoId)
    
    vector_store = vector_service.create_vector_store(transcript)
    
    vector_service.save_vector_store(vector_store)
    return True
    
    
@router.post('/ask')
def ask(request: RequestAsk) : 
    print("hello")
    question = request.question 
    result = llm.answer_question(question)
    print("result",result)
    
    return result
    


    
    
    
    
    