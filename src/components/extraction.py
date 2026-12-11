from typing import Literal
from pydantic import BaseModel, Field, field_validator, model_validator
from langchain_core.prompts import ChatPromptTemplate


# Task 1: structured extraction
class ComplaintInfo(BaseModel):
    customer_name: str = Field(description="Full name of the customer. Use 'Not provided' if missing")
    email: str = Field(description="Customer email address. Use 'Not provided' if missing")
    phone_number: str = Field(description="Customer phone number. Use 'Not provided' if missing")
    product_or_service: str = Field(description="Product or service the case is about. Use 'Not provided' if missing")
    complaint_category: Literal[
        "Billing", "Product Quality", "Delivery", "Customer Service",
        "Technical Issue", "Refund", "Other"
    ] = Field(description="Best matching category of the complaint")
    issue_description: str = Field(description="Short factual description of the issue (1-3 sentences)")
    resolution_provided: str = Field(description="Resolution already given to the customer. Use 'Not provided' if nothing was provided")
    is_complaint: Literal["Yes", "No"] = Field(description="Yes if the customer is complaining about a problem, No for feedback/enquiries/praise")
    escalation_required: Literal["Yes", "No"] = Field(description="Yes if the document says the case is escalated or clearly needs escalation")
    supporting_document_available: Literal["Yes", "No"] = Field(description="Yes if invoices, photos, screenshots, receipts or similar proof are attached or referenced")
    case_status: Literal["Open", "In Progress", "Escalated", "Resolved", "Closed"] = Field(description="Overall status of the case")

    # the model sometimes writes 'N/A', 'None', 'Not given' etc. -> keep one value for missing data
    @field_validator("customer_name", "email", "phone_number", "product_or_service", "resolution_provided")
    @classmethod
    def normalise_missing(cls, value: str) -> str:
        value = value.strip()
        if value.lower() in ("", "none", "n/a", "na", "null", "not given", "not mentioned", "unknown", "not provided"):
            return "Not provided"
        return value

    # an escalated case must always be marked as escalation required
    @model_validator(mode="after")
    def check_escalation(self):
        if self.case_status == "Escalated":
            self.escalation_required = "Yes"
        return self


EXTRACTION_SYSTEM_PROMPT = """You are an information extraction assistant for a customer support team.
Read the customer case document and fill every field of the schema.

Rules:
- Use ONLY the information present in the document. Never guess or invent values.
- If a text field is missing, blank or says 'Not given' in the document, write exactly 'Not provided'.
- 'is_complaint' is 'No' when the document is only praise, feedback or a general enquiry.
- 'case_status' guide: Resolved/Closed -> the issue is fixed or the case is formally closed, Escalated -> handed to a senior team/manager, In Progress -> being worked on, Open -> nothing done yet."""

EXTRACTION_HUMAN_PROMPT = """Document:
{document_text}"""


def get_extraction_chain(llm):
    prompt = ChatPromptTemplate.from_messages([
        ("system", EXTRACTION_SYSTEM_PROMPT),
        ("human", EXTRACTION_HUMAN_PROMPT)
    ])
    structured_llm = llm.with_structured_output(ComplaintInfo)
    extraction_chain = prompt | structured_llm
    return extraction_chain
