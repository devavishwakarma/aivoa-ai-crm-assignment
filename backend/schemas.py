from pydantic import BaseModel

class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str
    discussion: str
    sentiment: str
    follow_up: str


class InteractionResponse(InteractionCreate):
    id: int

    class Config:
        from_attributes = True


class TextInput(BaseModel):
    text: str

class CorrectionInput(BaseModel):
    form: dict
    instruction: str    