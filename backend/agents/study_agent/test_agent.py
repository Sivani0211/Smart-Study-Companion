
from agents.study_agent.workflow import run_study_agent


sample_text = """
Artificial Intelligence is a branch of computer science
that focuses on creating machines capable of performing
tasks that normally require human intelligence.

Machine Learning is a subset of Artificial Intelligence.
It enables computers to learn from data without being
explicitly programmed.
"""

result = run_study_agent(
    student_id=4,
    user_query="Generate study notes from my PDF",
    tool_input={
        "pdf_text": sample_text
    }
)

print("\n========== STUDY AGENT RESULT ==========")

print("Detected Intent:", result["intent"])

print("\nFinal Response:")
print(result["final_response"])

print("========================================")
