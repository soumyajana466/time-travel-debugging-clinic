import pytest
from langgraph.checkpoint.memory import MemorySaver
from app.graph.workflow import build_graph

@pytest.fixture
def graph():
    return build_graph(MemorySaver())
