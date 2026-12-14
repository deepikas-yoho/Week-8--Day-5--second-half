import json
from src.agent import run_agent, save_state, load_state
from src.model import OfflineModel

def test_successful_agent_goal():
    state = run_agent(
        "What were total sales in March, and what is 12% of that?",
        model=OfflineModel(), max_iterations=5, token_budget=2000, verbose=False
    )
    assert state["status"] == "completed"
    assert state["final_answer"] == "March sales were 482000 and 12% of that is 57840."
    assert [s["tool"] for s in state["steps"]] == ["get_sales", "calculate"]

def test_iteration_limit():
    state = run_agent("An impossible goal", model=OfflineModel(),
                      max_iterations=2, token_budget=2000, verbose=False)
    assert state["status"] == "iteration_limit"
    assert len(state["steps"]) == 2
    assert "iteration limit" in state["error"]

def test_token_budget():
    state = run_agent("An impossible goal", model=OfflineModel(),
                      max_iterations=5, token_budget=1, verbose=False)
    assert state["status"] == "budget_exceeded"
    assert state["steps"] == []

def test_save_and_reload(tmp_path):
    state = run_agent("What were total sales in March, and what is 12% of that?",
                      model=OfflineModel(), verbose=False)
    target = tmp_path / "state.json"
    save_state(state, target)
    restored = load_state(target)
    assert restored == state
