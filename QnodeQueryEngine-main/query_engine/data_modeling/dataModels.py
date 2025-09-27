from pydantic import BaseModel

class Answer(BaseModel):
    response: str
    rationale: str