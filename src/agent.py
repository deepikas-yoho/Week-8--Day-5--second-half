"""Agent loop, state tracking, token budget, and persistence."""
import json
import time
from pathlib import Path
from .model import OfflineModel
from .tools import TOOL_SCHEMAS, execute_tool

def estimate_tokens(value) -> int:
    """Small deterministic approximation for demos; not provider billing usage."""
    return max(1, (len(json.dumps(value, ensure_ascii=False)) + 3) // 4)

def new_state(goal: str) -> dict:
    return {
        "goal": goal,
        "messages": [{"role": "user", "content": goal}],
        "steps": [],
        "tokens_used": 0,
        "status": "running",
        "final_answer": None,
        "error": None,
    }

def save_state(state: dict, path="run_state.json"):
    Path(path).write_text(json.dumps(state, indent=2), encoding="utf-8")

def load_state(path="run_state.json") -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))

def run_agent(goal, model=None, max_iterations=5, token_budget=2000, state=None, verbose=True):
    model = model or OfflineModel()
    state = state or new_state(goal)
    if state.get("status") != "running":
        return state

    while state["status"] == "running" and len(state["steps"]) < max_iterations:
        try:
            result = model.complete(state["messages"], TOOL_SCHEMAS, state["goal"], state)
            used = estimate_tokens(result)
            if state["tokens_used"] + used > token_budget:
                state["status"] = "budget_exceeded"
                state["error"] = f"Token budget of {token_budget} would be exceeded."
                break
            state["tokens_used"] += used

            if not isinstance(result, dict) or "type" not in result:
                raise ValueError("Model response must be a JSON object with a type field.")

            if result["type"] == "final":
                state["final_answer"] = str(result.get("answer", ""))
                state["status"] = "completed"
                if verbose:
                    print(f"Final answer: {state['final_answer']}")
                break

            if result["type"] != "tool_call":
                raise ValueError(f"Unsupported response type: {result['type']}")

            tool = result.get("tool")
            arguments = result.get("arguments", {})
            thought = result.get("thought", "")
            if verbose:
                print(f"Thought: {thought}")
                print(f"Action: {tool}({json.dumps(arguments)})")
            started = time.perf_counter()
            observation = execute_tool(tool, arguments)
            duration = time.perf_counter() - started
            step = {
                "step": len(state["steps"]) + 1,
                "thought": thought,
                "tool": tool,
                "arguments": arguments,
                "observation": observation,
                "duration_seconds": round(duration, 6),
                "tokens": used,
            }
            state["steps"].append(step)
            state["messages"].append({
                "role": "assistant",
                "content": json.dumps({"tool": tool, "arguments": arguments}),
            })
            state["messages"].append({
                "role": "tool",
                "name": tool,
                "content": str(observation),
            })
            if verbose:
                print(f"Observation: {observation}")
        except Exception as exc:
            state["status"] = "error"
            state["error"] = str(exc)
            if verbose:
                print(f"Error: {exc}")
            break

    if state["status"] == "running":
        state["status"] = "iteration_limit"
        state["error"] = f"Stopped: reached the iteration limit ({max_iterations})."
        if verbose:
            print(state["error"])
    return state

def print_summary(state):
    print("\nStep summary")
    print(f"{'Step':<8}{'Tool':<18}{'Duration (s)':<18}{'Tokens':<8}")
    print("-" * 50)
    for step in state["steps"]:
        print(f"{step['step']:<8}{step['tool']:<18}{step['duration_seconds']:<18}{step['tokens']:<8}")
