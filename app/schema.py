from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["refund", "payment", "delivery", "account", "technical", "other"]


class Triage(BaseModel):
    category: Category = Field(description="What the customer mainly wants help with")
    urgent: bool = Field(description="True if money is lost, access is lost, or the customer has a deadline or is threatening to leave")
    language: Literal["english", "hindi", "hinglish"] = Field(description="hinglish means Hindi written in Latin letters")
    summary: str = Field(max_length=300, description="One plain English sentence for the support agent")
    reply: str = Field(max_length=1000, description="A short, polite first reply in the customer's language. Promise nothing.")
