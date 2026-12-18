
from typing import TypedDict, Optional, Any


class SupervisorAgentState(TypedDict):
    student_id: int
    user_query: str

    detected_intent: Optional[str]
    selected_agent: Optional[str]

    agent_input: Optional[dict]
    agent_response: Optional[Any]

    evaluation: Optional[str]
    retry_count: int

    final_response: Optional[str]
