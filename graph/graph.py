from langgraph.graph import StateGraph, START, END

from graph.state import FraudState


def build_graph(
    supervisor_agent,
    behaviour_agent,
    context_agent,
    network_agent,
    disposition_agent,
):

    workflow = StateGraph(FraudState)

    # --------------------------------
    # Supervisor
    # --------------------------------

    def supervisor_node(state):

        result = supervisor_agent.run(state)

        history = state.get(
            "investigation_history",
            []
        )

        history.append({
            "agent": "supervisor",
            "next_agent": result.next_agent,
            "reason": result.reason
        })

        return {
            "next_agent": result.next_agent,
            "current_agent": "supervisor",
            "investigation_history": history
        }

    # --------------------------------
    # Behaviour
    # --------------------------------

    def behaviour_node(state):

        result = behaviour_agent.run(
            state["account_id"],
            state["alerts"]
        )

        history = state.get(
            "investigation_history",
            []
        )

        history.append({
            "agent": "behaviour",
            "finding": result.model_dump()
        })

        completed = list(
            state.get("completed_agents", [])
        )

        if "behaviour" not in completed:
            completed.append("behaviour")

        return {
            "behaviour_finding": result.model_dump(),
            "current_agent": "behaviour",
            "completed_agents": completed,
            "investigation_history": history
        }

    # --------------------------------
    # Context
    # --------------------------------

    def context_node(state):

        result = context_agent.run(
            state["account_id"],
            state["alerts"]
        )

        history = state.get(
            "investigation_history",
            []
        )

        history.append({
            "agent": "context",
            "finding": result.model_dump()
        })

        completed = list(
            state.get("completed_agents", [])
        )

        if "context" not in completed:
            completed.append("context")

        return {
            "context_finding": result.model_dump(),
            "current_agent": "context",
            "completed_agents": completed,
            "investigation_history": history
        }

    # --------------------------------
    # Network
    # --------------------------------

    def network_node(state):

        result = network_agent.run(
            state["account_id"],
            state["alerts"]
        )

        history = state.get(
            "investigation_history",
            []
        )

        history.append({
            "agent": "network",
            "finding": result.model_dump()
        })

        completed = list(
            state.get("completed_agents", [])
        )

        if "network" not in completed:
            completed.append("network")

        return {
            "network_finding": result.model_dump(),
            "current_agent": "network",
            "completed_agents": completed,
            "investigation_history": history
        }

    # --------------------------------
    # Disposition
    # --------------------------------

    def disposition_node(state):

        result = disposition_agent.run(state)

        history = state.get(
            "investigation_history",
            []
        )

        history.append({
            "agent": "disposition",
            "result": result.model_dump()
        })

        return {
            "disposition": result.model_dump(),
            "current_agent": "disposition",
            "investigation_history": history
        }

    # --------------------------------
    # Add nodes
    # --------------------------------

    workflow.add_node(
        "supervisor",
        supervisor_node
    )

    workflow.add_node(
        "behaviour",
        behaviour_node
    )

    workflow.add_node(
        "context",
        context_node
    )

    workflow.add_node(
        "network",
        network_node
    )

    workflow.add_node(
        "disposition",
        disposition_node
    )

    # --------------------------------
    # Start
    # --------------------------------

    workflow.add_edge(
        START,
        "supervisor"
    )

    # --------------------------------
    # Supervisor routing
    # --------------------------------

    def route_supervisor(state):

        return state["next_agent"]

    workflow.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "behaviour": "behaviour",
            "context": "context",
            "network": "network",
            "disposition": "disposition"
        }
    )

    # --------------------------------
    # Specialists return to Supervisor
    # --------------------------------

    workflow.add_edge(
        "behaviour",
        "supervisor"
    )

    workflow.add_edge(
        "context",
        "supervisor"
    )

    workflow.add_edge(
        "network",
        "supervisor"
    )

    # --------------------------------
    # Disposition ends the graph
    # --------------------------------

    workflow.add_edge(
        "disposition",
        END
    )

    return workflow.compile()