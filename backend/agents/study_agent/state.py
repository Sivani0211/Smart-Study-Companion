
from typing import TypedDict, Optional, Any


class StudyAgentState(TypedDict):
    student_id: int
    user_query: str
    intent: Optional[str]
    tool_input: Optional[dict]
    tool_result: Optional[str]
    final_response: Optional[str]

    # Evaluation Agent fields
    evaluation: Optional[str]
    retry_count: int

    # Database session
    db: Any
