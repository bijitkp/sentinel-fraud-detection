# agents/behaviour_agent.py

from model.models import SpecialistFinding


class BehaviourAgent:

    def __init__(
        self,
        llm,
        account_repository,
        alert_repository,
        transaction_repository,
        customer_device_repository,
        rule_repository,
    ):
        self.llm = llm

        self.account_repository = account_repository
        self.alert_repository = alert_repository
        self.transaction_repository = transaction_repository
        self.customer_device_repository = customer_device_repository
        self.rule_repository = rule_repository

        # Standard structured output for OpenAI (native tool calling)
        self.structured_llm = llm.with_structured_output(SpecialistFinding)

    def run(self, account_id: str, alerts: list) -> SpecialistFinding:

        transactions = (
            self.transaction_repository
            .get_recent_by_account_id(account_id, limit=20)
        )

        customer_id = self.account_repository.get_customer_id(account_id)

        devices = []
        if customer_id:
            devices = self.customer_device_repository.get_by_customer_id(customer_id)

        rules = []
        for alert in alerts:
            rule_id = alert.get("rule_id") if isinstance(alert, dict) else getattr(alert, "rule_id", None)
            if rule_id:
                rule = self.rule_repository.get_by_id(rule_id)
                if rule:
                    rules.append(rule)

        evidence = {
            "account_id": account_id,
            "customer_id": customer_id,
            "alerts": alerts,
            "recent_transactions": transactions,
            "devices": devices,
            "rules": rules,
        }

        prompt = f"""
You are the Behaviour Fraud Specialist.

Determine whether the account's recent activity is consistent with its normal behaviour.

Focus on:
- transaction velocity
- transaction amounts
- transaction timing
- geography / IP country
- devices
- authentication results
- rules that triggered the alert

Do NOT make the final fraud/legitimate decision.

Fill out the SpecialistFinding response matching these schema fields:
- finding: A short high-level verdict on behaviour consistency.
- confidence: Your confidence level (e.g. "high", "medium", "low").
- evidence: A list of specific key factual observations from the account evidence.
- reasoning: Detailed step-by-step reasoning explaining why the behaviour is normal or anomalous.

Account evidence:

{evidence}
"""

        return self.structured_llm.invoke(prompt)