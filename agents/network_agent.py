# agents/network_agent.py

from model.models import SpecialistFinding


class NetworkAgent:

    def __init__(
        self,
        llm,
        account_repository,
        customer_device_repository,
        device_repository,
        transaction_repository,
    ):
        self.llm = llm

        self.account_repository = account_repository
        self.customer_device_repository = customer_device_repository
        self.device_repository = device_repository
        self.transaction_repository = transaction_repository

        self.structured_llm = llm.with_structured_output(
            SpecialistFinding
        )

    def run(self, account_id: str, alerts: list) -> SpecialistFinding:

        # 1. Resolve customer_id from account_id
        customer_id = self.account_repository.get_customer_id(account_id)

        # 2. Query devices and shared device relationships via customer_id
        devices = []
        shared_devices = []

        if customer_id:
            devices = self.customer_device_repository.get_by_customer_id(customer_id)
            shared_devices = (
                self.customer_device_repository.get_customers_sharing_devices(customer_id)
            )

        evidence = {
            "account_id": account_id,
            "customer_id": customer_id,
            "alerts": alerts,
            "devices": devices,
            "shared_devices": shared_devices,
        }

        prompt = f"""
You are the Network Fraud Specialist.

Determine whether this account has suspicious
relationships with other accounts.

Focus on:
- shared devices
- shared beneficiaries
- suspicious transaction relationships
- other relevant account connections

Do NOT make the final fraud/legitimate decision.

Fill out the SpecialistFinding response matching these schema fields:
- finding: A short high-level verdict on network/relationship risk.
- confidence: Your confidence level (e.g. "high", "medium", "low").
- evidence: A list of specific key factual observations from the network evidence.
- reasoning: Detailed step-by-step reasoning explaining why network connections are normal or suspicious.

Network evidence:

{evidence}
"""

        return self.structured_llm.invoke(prompt)