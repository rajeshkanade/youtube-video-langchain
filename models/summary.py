from pydantic import BaseModel , Field


class RequestSummary(BaseModel) : 
    videoId : str = Field(
        ..., 
        title='Youtube Video Id',
        description='Unique Identifier of Youtube Video',
        example="W8kg8h-uIC8",
        min_length=5,
        
    )
    