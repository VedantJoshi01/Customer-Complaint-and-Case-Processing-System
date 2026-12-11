# creates 5 sample documents (3 PDF, 1 TXT, 1 DOCX) inside the data/ folder
# run: python generate_sample_data.py
import os
import textwrap
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from docx import Document

os.makedirs("data", exist_ok=True)

documents = {
    "complaint_001": """CUSTOMER COMPLAINT FORM
Case Reference: CC-1001

Customer Name: Rahul Sharma
Email: rahul.sharma@example.com
Phone: +91 98765 43210

Product / Service: BrightCart Smart Blender X200
Date of Purchase: 2 November

Complaint Description:
I received the blender with a cracked jar. The base also makes a loud grinding noise.
I ordered it as a gift and it is unusable.

Supporting Information:
Photos of the cracked jar and the order invoice are attached to this form.

Resolution Provided:
The support team apologised and arranged a free replacement. The replacement unit has been shipped
and the customer will return the damaged item using the prepaid label.

Escalation: Not required.
Case Status: Resolved""",

    "complaint_002": """CUSTOMER COMPLAINT FORM
Case Reference: CC-1002

Customer Name: Priya Nair
Email: priya.nair@example.com
Phone: Not given

Product / Service: BrightCart Prime Membership (annual plan)

Complaint Description:
I was charged twice for my annual Prime membership renewal. Both charges appear on my card statement
for the same day. I have contacted support twice on chat but nobody has fixed it.

Supporting Information:
No bank statement or screenshot has been submitted yet.

Resolution Provided:
None so far. The agent said the billing team would look into it.

Escalation: The customer has asked for a manager. Escalated to the Billing Team Lead.
Case Status: Escalated""",

    "complaint_003": """From: arjun.mehta@example.com
Subject: Order delayed for more than two weeks

Hello,

My name is Arjun Mehta and my phone number is 9123456780.

I placed an order for a standing desk (order ID BC-77821) three weeks ago. The website promised delivery
within 7 days, but it still has not arrived. The tracking page has not changed in 10 days.
Nobody has replied to my previous email. I want an update or a refund.

I do not have any documents apart from the order confirmation email, which I have forwarded below.

Regards,
Arjun Mehta

--- Internal note ---
Agent has contacted the courier partner. Courier has promised an update within 48 hours.
Case is being tracked. Not escalated yet.""",

    "complaint_004": """Customer Feedback Note

Customer: Sneha Kulkarni
Email: sneha.k@example.com
Phone: +91 90000 11122

Service: Home Installation of BrightCart Air Purifier

Feedback:
The installation technician arrived on time, was very polite and explained how to use the purifier.
The installation was completed in 30 minutes. I just wanted to say thank you and share that I am
very happy with the service.

No issue to report. No action required.""",

    "complaint_005": """CUSTOMER COMPLAINT RECORD
Case Reference: CC-1005

Customer Name: Mohammed Iqbal
Email: m.iqbal@example.com
Phone: +91 99887 76655

Product / Service: BrightCart Laptop Pro 14 - Technical Support

Complaint Description:
My laptop shuts down randomly after the latest software update. This is the third time I have
complained about the same problem. I work from home and lost important work yesterday.

Supporting Information:
Screenshots of the error screen and the diagnostic log are attached.

Resolution Provided:
First two visits: driver reinstalled, no improvement. Hardware inspection has now been scheduled
by the senior technical team.

Escalation: Yes - escalated to the Senior Technical Support team because of repeated failure.
Case Status: In Progress"""
}


def save_pdf(name: str, text: str) -> None:
    c = canvas.Canvas(f"data/{name}.pdf", pagesize=A4)
    y = 800
    for line in text.split("\n"):
        # long lines are wrapped so they stay inside the page
        for part in textwrap.wrap(line, 90) or [""]:
            c.drawString(50, y, part)
            y -= 16
    c.save()


def save_docx(name: str, text: str) -> None:
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    doc.save(f"data/{name}.docx")


def save_txt(name: str, text: str) -> None:
    with open(f"data/{name}.txt", "w", encoding="utf-8") as f:
        f.write(text)


save_pdf("complaint_001", documents["complaint_001"])
save_pdf("complaint_002", documents["complaint_002"])
save_txt("complaint_003", documents["complaint_003"])
save_docx("complaint_004", documents["complaint_004"])
save_pdf("complaint_005", documents["complaint_005"])

print("Sample documents created inside the data/ folder")
