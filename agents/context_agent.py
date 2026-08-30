# agents/context_agent.py

from langchain_core.messages import SystemMessage, HumanMessage
from model.models import SpecialistFinding


class ContextAgent:

    def __init__(
        self,
        llm,
        account_repository,
        case_note_repository,
        dispute_repository,
        prior_case_repository,
    ):
        self.llm = llm

        self.account_repository = account_repository
        self.case_note_repository = case_note_repository
        self.dispute_repository = dispute_repository
        self.prior_case_repository = prior_case_repository

        # Use standard native structured output for OpenAI
        self.structured_llm = llm.with_structured_output(SpecialistFinding)

    def run(self, account_id: str, alerts: list) -> SpecialistFinding:

        customer_id = self.account_repository.get_customer_id(account_id)

        notes = self.case_note_repository.get_by_customer_id(customer_id)
        disputes = self.dispute_repository.get_by_account_id(account_id)
        prior_cases = self.prior_case_repository.get_by_customer_id(customer_id)

        evidence = {
            "account_id": account_id,
            "customer_id": customer_id,
            "alerts": alerts,
            "case_notes": notes,
            "disputes": disputes,
            "prior_cases": prior_cases,
        }

        system_prompt = """You are the Context Fraud Specialist.
Determine whether information previously provided by the customer or recorded by fraud operations explains or changes the interpretation of the current alert.

Consider:
- case notes
- customer explanations
- disputes
- prior fraud cases
- previous investigations

Do NOT make the final fraud/legitimate decision.

Fill out the SpecialistFinding response matching these schema fields:
- finding: A short high-level verdict on whether operational/customer context explains the alert.
- confidence: Your confidence level (e.g. "high", "medium", "low").
- evidence: A list of specific key factual observations from the context evidence.
- reasoning: Detailed step-by-step reasoning explaining how case notes/disputes/prior cases relate to the alert."""

        user_prompt = f"""Account context:

{evidence}"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]

        return self.structured_llm.invoke(messages)