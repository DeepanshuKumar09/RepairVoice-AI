
from typing import Optional, List
from pydantic import BaseModel, Field


class RepairDetails(BaseModel):
    """Structured information collected from a repair customer."""

    appliance: Optional[str] = Field(
        default=None,
        description="Appliance requiring repair, such as AC or refrigerator."
    )

    problem_description: Optional[str] = Field(
        default=None,
        description="Description of the appliance problem."
    )

    address: Optional[str] = Field(
        default=None,
        description="Customer's complete address."
    )

    landmark: Optional[str] = Field(
        default=None,
        description="Nearby landmark for locating the address."
    )

    preferred_time: Optional[str] = Field(
        default=None,
        description="Customer's preferred appointment time or time slot."
    )

    language: str = Field(
        default="English",
        description="Language used by the customer: Hindi or English."
    )

    missing_fields: List[str] = Field(
        default_factory=list,
        description="Required information that has not yet been provided."
    )

    needs_followup: bool = Field(
        default=True,
        description="Whether the agent needs to ask another question."
    )

    followup_question: Optional[str] = Field(
        default=None,
        description="Next question to ask the customer, in their language."
    )

    urgent: bool = Field(
        default=False,
        description="Whether the customer describes a potentially urgent safety issue."
    )

    handoff_reason: Optional[str] = Field(
        default=None,
        description="Reason for human handoff, if required."
    )
