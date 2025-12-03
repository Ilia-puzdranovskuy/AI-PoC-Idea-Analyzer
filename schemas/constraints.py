from pydantic import BaseModel, Field


class ConstraintsSchema(BaseModel):
    budget: int = Field(..., description="Amount of budget in USD")
    team: int = Field(..., description="Team members quantity")
