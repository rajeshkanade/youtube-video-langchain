from fastapi import APIRouter 
from models.summary import RequestSummary
from services.transcript import Transcript
from models.ask import RequestAsk
from services.llm import LLM
from services.vector_store import VectorService
from utils.text_splitter import split_text
from utils.token_usage import RequestTokenUsage

router = APIRouter() 
vector_service = VectorService() 
llm = LLM()

@router.get("/")
def say_hello() : 
    return {'message' : "hello"} 


@router.post("/notes") 
async def generate_notes(request : RequestSummary) : 
    print("request1",request)
    t = Transcript() 
    result = t.generate_transcript(request.videoId)

    if result.get("error"):
        return result

    chunks = split_text(result["transcript"], result["language"])
    # return chunks
    token_usage = RequestTokenUsage()

   
    final_notes = await llm.generate_notes(
        chunks,
        request.videoId,
        token_usage=token_usage,
    )
    token_usage.print_summary("/notes")

    return {
        "videoId": request.videoId,
        "language": result["language"],
        "chunks": len(chunks),
        "notes": final_notes,
        "token_usage": {
            "embedding_tokens": token_usage.embedding_tokens,
            "gpt_4o_mini_prompt_tokens": token_usage.llm_prompt_tokens,
            "gpt_4o_mini_completion_tokens": token_usage.llm_completion_tokens,
            "gpt_4o_mini_total_tokens": token_usage.llm_total_tokens,
            "final_total_tokens": token_usage.final_total_tokens,
        },
    }
    
    
@router.post('/ask')
def ask(request: RequestAsk) : 
    print("hello")
    question = request.question 
    result = llm.answer_question(question)
    print("result",result)
    vector_service.create_vector_store(
        result["transcript"],
        request.videoId,
        result["language"],
        token_usage=token_usage,
    )
    
    vector_service.save_vector_store(vector_store)
    return True
    
    return result
    


    
    
    
    
    
