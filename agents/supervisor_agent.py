# agents/supervisor_agent.py

from model.models import SupervisorDecision


class SupervisorAgent:

    def __init__(self, llm):
        self.llm = llm

        self.structured_llm = llm.with_structured_output(
            SupervisorDecision
        )

    def run(self, state) -> SupervisorDecision:

        prompt = f"""
You are the Fraud Investigation Supervisor.

Your ONLY responsibility is to decide which specialist
should investigate the account next.

You do NOT query the database.

Available specialists:

- behaviour
- context
- network
- disposition

Behaviour investigates:
transaction behaviour, velocity, amounts, geography,
devices and authentication.

Context investigates:
case notes, customer explanations, disputes and prior cases.

Network investigates:
shared devices, beneficiaries and suspicious relationships.

Disposition produces the final verdict after sufficient
evidence has been collected.

Current investigation state:

{state}

Already completed:
- Behaviour: {state.get("behaviour_finding")}
- Context: {state.get("context_finding")}
- Network: {state.get("network_finding")}

Choose the most appropriate next specialist.

Do not choose a specialist that has already produced a
sufficient finding unless additional investigation is
clearly necessary.

Choose disposition when sufficient evidence has been
collected.
"""

        return self.structured_llm.invoke(prompt)