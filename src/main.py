"""Run the Week 8 Day 1 demonstrations."""
import json
import os
from .agent import run_agent, save_state, load_state, print_summary
from .model import create_model

def main():
    max_iterations = int(os.getenv("MAX_ITERATIONS", "5"))
    token_budget = int(os.getenv("TOKEN_BUDGET", "2000"))
    model = create_model()

    print("=== RUN 1: Successful agent loop ===")
    first = run_agent(
        "What were total sales in March, and what is 12% of that?",
        model=model, max_iterations=max_iterations, token_budget=token_budget
    )
    save_state(first, "successful_run.json")
    reloaded = load_state("successful_run.json")
    print("\nSaved and reloaded completed run:", reloaded["status"])
    print_summary(first)

    print("\n=== RUN 2: Goal that cannot be completed ===")
    second = run_agent(
        "Find the sales for a month that is not in the dataset.",
        model=model, max_iterations=2, token_budget=token_budget
    )
    print("\nFinal state of run 2:")
    print(json.dumps(second, indent=2))
    save_state(second, "limited_run.json")
    print_summary(second)

if __name__ == "__main__":
    main()
