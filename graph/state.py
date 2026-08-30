from typing import TypedDict, List, Dict, Any, Optional


class FraudState(TypedDict, total=False):

    # Account being investigated
    account_id: str

    # Alerts belonging to this account
    alerts: List[Dict[str, Any]]

    # Supervisor routing
    next_agent: Optional[str]
    current_agent: Optional[str]

    # Specialist findings
    behaviour_finding: Optional[Dict[str, Any]]
    context_finding: Optional[Dict[str, Any]]
    network_finding: Optional[Dict[str, Any]]

    # Agents already executed
    completed_agents: List[str]

    # Final disposition
    disposition: Optional[Dict[str, Any]]

    # Human approval - will be used in next stage
    approval_status: Optional[str]

    # Investigation trail
    investigation_history: List[Dict[str, Any]]