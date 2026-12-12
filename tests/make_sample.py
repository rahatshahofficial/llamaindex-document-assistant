"""Creates docs/sample_policy.pdf: a short FICTIONAL policy document with known facts for testing."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

PAGES = [
    ["Fictional Remote Work Policy (test document)",
     "1. Eligibility. Employees who have completed six months of service may work remotely.",
     "2. Core hours. Remote staff must be online between 10:00 and 15:00 local time.",
     "3. Equipment. The company provides a laptop and a monitor. A headset costs extra."],
    ["4. Expenses. Internet costs are reimbursed up to 40 dollars per month.",
     "5. Travel. Staff must visit the office at least twice per quarter.",
     "6. Security. Work devices must use disk encryption and a password manager."],
    ["7. Leave. Employees receive 25 days of paid annual leave per year.",
     "8. Sick leave. Up to 10 days of paid sick leave are allowed without a doctor note.",
     "9. Contact. Questions go to the people team at people@example.invalid."],
]

os.makedirs("docs", exist_ok=True)
c = canvas.Canvas("docs/sample_policy.pdf", pagesize=A4)
for lines in PAGES:
    y = 780
    for line in lines:
        c.drawString(50, y, line)
        y -= 22
    c.showPage()
c.save()
print("created docs/sample_policy.pdf")
