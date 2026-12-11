from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate


# Task 3: internal case summary
class CaseSummary(BaseModel):
    case_overview: str = Field(description="2-3 sentence overview of the case")
    key_issue: str = Field(description="The core issue in one sentence")
    action_taken: str = Field(description="Actions already taken by the company. 'No action recorded' if none")
    current_status: str = Field(description="Current status of the case in one sentence")
    recommended_next_action: str = Field(description="One clear, practical next step for the support team")


SUMMARY_SYSTEM_PROMPT = """You are a support operations analyst writing an internal case summary for management.
Use the extracted case data and the original document to write a concise, factual summary.

Rules:
- Write for internal readers (managers), not for the customer.
- Be concise and specific.
- Use ONLY facts present in the source. Do not invent details.
- The recommended next action must be practical and follow from the case status
  (e.g. follow up with the customer, close the case, chase the escalated team, collect missing proof)."""

SUMMARY_HUMAN_PROMPT = """Extracted case data:
{extracted_data}

Original document:
{document_text}"""


def get_summary_chain(llm):
    prompt = ChatPromptTemplate.from_messages([
        ("system", SUMMARY_SYSTEM_PROMPT),
        ("human", SUMMARY_HUMAN_PROMPT)
    ])
    structured_llm = llm.with_structured_output(CaseSummary)
    summary_chain = prompt | structured_llm
    return summary_chain
