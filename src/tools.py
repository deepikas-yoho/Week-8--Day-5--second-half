"""Safe, explicitly registered tools available to the agent."""
import ast
import operator

SALES = {"March": 482000, "April": 510000, "May": 495000}

def get_sales(month: str) -> int:
    """Return total sales for a supported month."""
    if month not in SALES:
        raise ValueError(f"No sales data available for {month!r}")
    return SALES[month]

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}

def calculate(expression: str) -> float:
    """Evaluate arithmetic expressions without eval() or arbitrary code."""
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Exponent is too large")
            return _ALLOWED_BINOPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        raise ValueError("Only basic arithmetic is allowed")

    result = visit(tree)
    if not isinstance(result, (int, float)):
        raise ValueError("Expression did not produce a number")
    return result

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_sales",
            "description": "Get total sales for a month.",
            "parameters": {
                "type": "object",
                "properties": {"month": {"type": "string"}},
                "required": ["month"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Calculate a basic arithmetic expression.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
                "additionalProperties": False,
            },
        },
    },
]

TOOL_FUNCTIONS = {"get_sales": get_sales, "calculate": calculate}

def execute_tool(name: str, arguments: dict):
    if name not in TOOL_FUNCTIONS:
        raise ValueError(f"Unknown tool: {name}")
    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object")
    return TOOL_FUNCTIONS[name](**arguments)
