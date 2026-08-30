from typing import List, Literal

from pydantic import BaseModel, Field


class SpecialistFinding(BaseModel):

    finding: str = Field(
        description="The specialist's assessment of the available evidence."
    )

    confidence: Literal["high", "medium", "low"]

    evidence: List[str] = Field(
        description="Specific factual evidence supporting the finding."
    )

    reasoning: str = Field(
        description="Explanation of how the evidence supports the finding."
    )


class SupervisorDecision(BaseModel):

    next_agent: Literal[
        "behaviour",
        "context",
        "network",
        "disposition"
    ]

    reason: str = Field(
        description="Why this agent should be called next."
    )


class DispositionResult(BaseModel):

    verdict: Literal[
        "fraud",
        "legitimate",
        "insufficient_evidence"
    ]

    confidence: Literal[
        "high",
        "medium",
        "low"
    ]

    reasoning: str

    recommended_action: str