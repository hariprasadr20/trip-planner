"""
models.py

Contains all Pydantic models used by the chatbot.

This file acts as the contract between:
- Streamlit UI
- Gemini
- Conversation Manager
"""

from typing import Optional

from pydantic import BaseModel, Field


class TravelState(BaseModel):
    """
    Permanent travel information collected during
    the conversation.

    This object is maintained by Python throughout
    the chat session.
    """

    source: Optional[str] = Field(
        default=None,
        description="Departure city."
    )

    destination: Optional[str] = Field(
        default=None,
        description="Destination city."
    )

    departure_date: Optional[str] = Field(
        default=None,
        description="Departure date."
    )

    return_date: Optional[str] = Field(
        default=None,
        description="Return date."
    )

    duration: Optional[str] = Field(
        default=None,
        description="Trip duration if return date is unknown."
    )

    budget: Optional[str] = Field(
        default=None,
        description="Trip budget."
    )

    travellers: Optional[str] = Field(
        default=None,
        description="Number or type of travellers."
    )

    hotel_preference: Optional[str] = Field(
        default=None,
        description="Preferred hotel type."
    )

    interests: list[str] = Field(
        default_factory=list,
        description="Places or activities the user enjoys."
    )

    def to_prompt(self) -> str:
        """
        Convert the current state into an easy-to-read
        format for Gemini.
        """

        return f"""
Current Travel Information

Departure City : {self.source or "Not provided"}

Destination    : {self.destination or "Not provided"}

Departure Date : {self.departure_date or "Not provided"}

Return Date    : {self.return_date or "Not provided"}

Duration       : {self.duration or "Not provided"}

Budget         : {self.budget or "Not provided"}

Travellers     : {self.travellers or "Not provided"}

Hotel Preference : {self.hotel_preference or "Not provided"}

Interests      : {", ".join(self.interests) if self.interests else "Not provided"}
"""


class TravelUpdate(BaseModel):
    """
    Information extracted ONLY from the latest user message.

    Every field is optional because Gemini should only
    return newly discovered or corrected information.
    """

    source: Optional[str] = None

    destination: Optional[str] = None

    departure_date: Optional[str] = None

    return_date: Optional[str] = None

    duration: Optional[str] = None

    budget: Optional[str] = None

    travellers: Optional[str] = None

    hotel_preference: Optional[str] = None

    interests: Optional[list[str]] = None


class ChatResponse(BaseModel):
    """
    Structured response returned by Gemini.
    """

    reply: str = Field(
        ...,
        description="Reply displayed to the user."
    )

    updates: TravelUpdate = Field(
        default_factory=TravelUpdate,
        description="Information extracted from the latest user message."
    )


class ChatResult(BaseModel):
    """
    Returned by VoyageAI.chat().

    The Streamlit UI only interacts with this object.
    """

    reply: str

    itinerary_generated: bool = False

    pdf_path: Optional[str] = None

    markdown_path: Optional[str] = None