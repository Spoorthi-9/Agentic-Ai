"""
BaseAgent - the contract every specialized agent implements.

Per the architecture spec, every agent has an explicit Goal, Memory,
Input, Output, Tools, and Decision logic. This base class makes that
structure enforceable in code rather than just documentation.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict

from loguru import logger


class BaseAgent(ABC):
    """
    Common contract for all CareerPilot agents.

    Subclasses declare `name` and `goal` as class attributes and
    implement `run()`. `memory` is a per-instance dict agents can use
    to cache intermediate reasoning within a single workflow run
    (LangGraph carries the authoritative cross-agent state - this
    memory is for an agent's own scratch work, e.g. retries or
    partial extraction results).
    """

    name: str = "BaseAgent"
    goal: str = "Describe this agent's objective."

    def __init__(self) -> None:
        self.memory: Dict[str, Any] = {}

    @abstractmethod
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent against the shared LangGraph workflow state.

        Args:
            state: the shared CareerPilotState dict (see agents/graph_state.py)

        Returns:
            A dict of the fields this agent updates in the shared state.
            LangGraph merges this back into the overall state.
        """
        raise NotImplementedError

    def log_start(self, state: Dict[str, Any]) -> None:
        logger.info(f"[{self.name}] starting | goal='{self.goal}'")

    def log_end(self, result: Dict[str, Any]) -> None:
        logger.info(f"[{self.name}] completed | output_keys={list(result.keys())}")
