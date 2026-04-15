from pydantic import BaseModel, Field 

class RequestAsk(BaseModel): 
    question: str = Field(
        ...,
        title="Question",
        description="Ask a question",
        example="What is said in video?"
    )