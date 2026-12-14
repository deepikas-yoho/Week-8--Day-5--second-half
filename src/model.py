"""Model adapters: deterministic offline demo and optional Groq integration."""
import json
import os


class OfflineModel:
    """Predictable model simulator for local demonstrations."""

    def complete(self, messages, tools, goal, state):
        if "total sales in march" in goal.lower() or "sales in march" in goal.lower():
            tool_calls = sum(1 for s in state["steps"] if s.get("tool"))

            if tool_calls == 0:
                return {
                    "type": "tool_call",
                    "tool": "get_sales",
                    "arguments": {"month": "March"},
                    "thought": "I need March sales before calculating 12%."
                }

            if tool_calls == 1:
                sales = next(
                    s["observation"] for s in state["steps"]
                    if s["tool"] == "get_sales"
                )
                return {
                    "type": "tool_call",
                    "tool": "calculate",
                    "arguments": {"expression": f"{sales}*0.12"},
                    "thought": "Now I can calculate 12% of March sales."
                }

            sales = next(
                s["observation"] for s in state["steps"]
                if s["tool"] == "get_sales"
            )
            amount = next(
                s["observation"] for s in state["steps"]
                if s["tool"] == "calculate"
            )

            return {
                "type": "final",
                "answer": f"March sales were {sales} and 12% of that is {amount:g}."
            }

        # Repeat a valid tool call to demonstrate iteration-limit stopping.
        return {
            "type": "tool_call",
            "tool": "get_sales",
            "arguments": {"month": "March"},
            "thought": "I am continuing the search, but this demo goal has no final answer."
        }


class GroqModel:
    """Optional Groq adapter."""

    def __init__(self, api_key, model):
        from groq import Groq
        self.client = Groq(api_key=api_key)
        self.model = model

    def complete(self, messages, tools, goal, state):
        prompt = (
            "You are an agent. Use only the provided tools. Return exactly one JSON object. "
            'For a tool call use {"type":"tool_call","tool":"NAME","arguments":{},"thought":"..."}. '
            'For completion use {"type":"final","answer":"..."}. '
            "Do not include markdown fences. "
            f"Goal: {goal}\nState summary: {json.dumps(state['steps'])}"
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": prompt}] + messages,
            temperature=0,
        )

        content = response.choices[0].message.content or ""
        return json.loads(content)


def create_model():
    if os.getenv("MOCK_LLM", "true").lower() == "true" or not os.getenv("GROQ_API_KEY"):
        return OfflineModel()

    model_name = os.getenv("GROQ_MODEL")

    if not model_name:
        raise ValueError("Set GROQ_MODEL to a model available to your Groq account.")

    return GroqModel(os.environ["GROQ_API_KEY"], model_name)
