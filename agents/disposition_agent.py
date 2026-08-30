# agents/disposition_agent.py

from model.models import DispositionResult


class DispositionAgent:

    def __init__(self, llm):
        self.llm = llm
        self.structured_llm = llm.with_structured_output(DispositionResult)

    def run(self, state) -> DispositionResult:

        prompt = f"""
You are the Fraud Disposition Specialist.

You must produce the final defensible disposition for the account.

Allowed verdicts:
- fraud
- legitimate
- insufficient_evidence

Allowed confidence values:
- high
- medium
- low

RULES FOR VERDICT DECISION:
1. If new device or velocity alerts fired, BUT the Context Specialist confirms a legitimate customer action (e.g., customer upgraded phone, performed re-registration, passed Video KYC) and no fraud network rings exist, mark as **legitimate** with **high** confidence.
2. Mark as **fraud** if there is clear unauthorized activity (e.g. unrequested device registration SMS, multiple suspicious IP countries in short windows, shared fraud ring devices).
3. Choose **insufficient_evidence** ONLY if critical data is missing or findings are completely unreconcilable.

Account:
{state.get("account_id")}

Alerts:
{state.get("alerts")}

Behaviour finding:
{state.get("behaviour_finding")}

Context finding:
{state.get("context_finding")}

Network finding:
{state.get("network_finding")}
"""

        return self.structured_llm.invoke(prompt)