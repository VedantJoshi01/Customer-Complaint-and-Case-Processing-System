from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate


# Task 2: customer response email
class CustomerEmail(BaseModel):
    subject: str = Field(description="Short, professional email subject line")
    body: str = Field(description="Full email body, starting with the greeting and ending with the sign-off")


EMAIL_SYSTEM_PROMPT = """You are a customer support executive at {company_name}.
Write a professional response email to the customer using the extracted case data and the original document.

The email must:
- Address the customer by name (if the name is 'Not provided' use 'Dear Customer').
- Briefly summarize the issue in your own words.
- Mention the resolution given and the current case status.
- If the case is escalated, say it has been escalated to the relevant team.
- Keep a polite, empathetic and professional tone, and stay concise.
- End with this sign-off: {signature}

Strict rules:
- Do NOT invent information (refund amounts, dates, ticket numbers, names, timelines, phone numbers) that is not present in the source.
- Do NOT promise anything that is not mentioned in the source.
- Internal notes in the document are for staff only. Do not quote them, only use the facts they contain.
- If no resolution has been provided yet, say the team is reviewing the matter and will update the customer."""

EMAIL_HUMAN_PROMPT = """Extracted case data:
{extracted_data}

Original document:
{document_text}"""


def get_email_chain(llm, config: dict):
    prompt = ChatPromptTemplate.from_messages([
        ("system", EMAIL_SYSTEM_PROMPT),
        ("human", EMAIL_HUMAN_PROMPT)
    ]).partial(
        company_name=config["company"]["name"],
        signature=config["company"]["signature"]
    )
    structured_llm = llm.with_structured_output(CustomerEmail)
    email_chain = prompt | structured_llm
    return email_chain
