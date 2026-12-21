from pydantic import BaseModel, Field
from typing import Literal


class TicketCreate(BaseModel):

    customer_name: str = Field(min_length=2, max_length=100)

    customer_email: str

    subject: str = Field(min_length=5, max_length=200)

    description: str = Field(min_length=10)

    priority: Literal["Low", "Medium", "High"] = "Medium"