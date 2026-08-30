import sys
import os

from config.configuration import Configuration

from repositories.database import Database
from repositories.alert_repository import AlertRepository
from repositories.account_repository import AccountRepository
from repositories.transaction_repository import TransactionRepository
from repositories.case_note_repository import CaseNoteRepository
from repositories.dispute_repository import DisputeRepository
from repositories.prior_case_repository import PriorCaseRepository
from repositories.customer_device_repository import CustomerDeviceRepository
from repositories.device_repository import DeviceRepository
from repositories.rule_repository import RuleRepository

from agents.behaviour_agent import BehaviourAgent
from agents.context_agent import ContextAgent
from agents.network_agent import NetworkAgent
from agents.supervisor_agent import SupervisorAgent
from agents.disposition_agent import DispositionAgent

from graph.graph import build_graph


def create_application(config):

    db = Database(config)

    # --------------------------------
    # Repositories
    # --------------------------------

    alert_repo = AlertRepository(db)
    account_repo = AccountRepository(db)
    transaction_repo = TransactionRepository(db)
    case_note_repo = CaseNoteRepository(db)
    dispute_repo = DisputeRepository(db)
    prior_case_repo = PriorCaseRepository(db)
    customer_device_repo = CustomerDeviceRepository(db)
    device_repo = DeviceRepository(db)
    rule_repo = RuleRepository(db)

    # --------------------------------
    # LLM
    # --------------------------------

    llm = config.get_llm()

    # --------------------------------
    # Agents
    # --------------------------------

    behaviour_agent = BehaviourAgent(
        llm,
        account_repo,
        alert_repo,
        transaction_repo,
        customer_device_repo,
        rule_repo
    )

    context_agent = ContextAgent(
        llm,
        account_repo,
        case_note_repo,
        dispute_repo,
        prior_case_repo
    )

    network_agent = NetworkAgent(
        llm,
        account_repo,
        customer_device_repo,
        device_repo,
        transaction_repo
    )

    supervisor_agent = SupervisorAgent(llm)

    disposition_agent = DispositionAgent(llm)

    # --------------------------------
    # Graph
    # --------------------------------

    graph = build_graph(
        supervisor_agent,
        behaviour_agent,
        context_agent,
        network_agent,
        disposition_agent
    )

    return {
        "alert_repo": alert_repo,
        "account_repo": account_repo,
        "graph": graph
    }


def append_disposition(account_id: str, disposition: dict, filepath: str = "DISPOSITIONS.md"):
    """
    Appends a single disposition record to DISPOSITIONS.md as a Markdown table row.
    Creates the header automatically if the file doesn't exist.
    """
    if not disposition:
        return

    # Create file header if it does not exist
    if not os.path.exists(filepath):
        with open(filepath, "w") as f:
            f.write("| account_id | verdict | confidence | reasoning |\n")
            f.write("| --- | --- | --- | --- |\n")

    verdict = disposition.get("verdict", "")
    confidence = disposition.get("confidence", "")
    # Clean up line breaks in reasoning to maintain valid Markdown table structure
    reasoning = str(disposition.get("reasoning", "")).replace("\n", " ").strip()

    row = f"| {account_id} | {verdict} | {confidence} | {reasoning} |\n"

    with open(filepath, "a") as f:
        f.write(row)


def run_single_case(account_id, application):

    print("\n========================================")
    print("SINGLE CASE")
    print("========================================")

    print("Account:", account_id)

    alert_repo = application["alert_repo"]
    account_repo = application["account_repo"]

    alerts = alert_repo.get_by_account_id(account_id)
    account = account_repo.get_by_id(account_id)

    if account is None:
        print("Account not found:", account_id)
        return

    print("Alerts:", len(alerts))

    initial_state = {
        "account_id": account_id,
        "alerts": alerts,
        "completed_agents": [],
        "investigation_history": []
    }

    print("\nStarting investigation...\n")

    final_state = application["graph"].invoke(initial_state)

    disposition = final_state.get("disposition")

    print("\n========================================")
    print("FINAL DISPOSITION")
    print("========================================")
    print(disposition)

    # Export disposition to DISPOSITIONS.md
    if disposition:
        append_disposition(account_id, disposition)
        print(f"\n[+] Saved disposition for {account_id} to DISPOSITIONS.md")

    print("\n========================================")
    print("INVESTIGATION TRAIL")
    print("========================================")

    for item in final_state.get("investigation_history", []):
        print(item)


def run_queue_sweep(application):

    print("\n========================================")
    print("QUEUE SWEEP")
    print("========================================")

    alert_repo = application["alert_repo"]

    # Retrieve all unique account IDs with alerts from the database
    # (Adjust this query call depending on your alert_repo method signature)
    if hasattr(alert_repo, "get_all_account_ids"):
        all_account_ids = alert_repo.get_all_account_ids()
    elif hasattr(alert_repo, "get_all"):
        alerts = alert_repo.get_all()
        all_account_ids = sorted(list({a["account_id"] if isinstance(a, dict) else getattr(a, "account_id") for a in alerts}))
    else:
        # Fallback raw fetch directly from db
        query = "SELECT DISTINCT account_id FROM alerts"
        all_account_ids = [row["account_id"] for row in alert_repo.db.fetch_all(query)]

    total_cases = len(all_account_ids)
    print(f"Found {total_cases} account(s) to process in sweep queue.\n")

    for index, account_id in enumerate(all_account_ids, start=1):
        print(f"[{index}/{total_cases}] Processing Account: {account_id}...")

        alerts = alert_repo.get_by_account_id(account_id)
        
        initial_state = {
            "account_id": account_id,
            "alerts": alerts,
            "completed_agents": [],
            "investigation_history": []
        }

        try:
            final_state = application["graph"].invoke(initial_state)
            disposition = final_state.get("disposition")

            if disposition:
                append_disposition(account_id, disposition)
                print(f"  └─ Completed. Verdict: {disposition.get('verdict')} ({disposition.get('confidence')})")
            else:
                print(f"  └─ Warning: No disposition produced for {account_id}")

        except Exception as e:
            print(f"  └─ Error processing {account_id}: {str(e)}")

    print("\n========================================")
    print(f"SWEEP COMPLETE: Processed {total_cases} accounts.")
    print("All dispositions written to DISPOSITIONS.md")
    print("========================================")


def main():

    if len(sys.argv) != 2:

        print("Usage:")
        print("  python main.py <account_id>")
        print("  python main.py --sweep")

        return

    command = sys.argv[1]

    config = Configuration()

    print("Database:", config.db_path)
    print("LLM Provider:", config.llm_provider)

    application = create_application(
        config
    )

    if command == "--sweep":

        run_queue_sweep(
            application
        )

    else:

        run_single_case(
            command,
            application
        )


if __name__ == "__main__":
    main()