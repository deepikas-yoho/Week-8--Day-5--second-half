import pytest
from src.tools import get_sales, calculate, execute_tool

def test_march_sales():
    assert get_sales("March") == 482000

def test_calculation():
    assert calculate("482000*0.12") == 57840

def test_rejects_unsafe_expression():
    with pytest.raises(ValueError):
        calculate("__import__('os').system('whoami')")

def test_unknown_tool():
    with pytest.raises(ValueError):
        execute_tool("delete_everything", {})
