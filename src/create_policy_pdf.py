
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    PageBreak, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch

FILE = "shopsmart_policies.pdf"

doc = SimpleDocTemplate(
    FILE,
    pagesize=A4,
    rightMargin=50,
    leftMargin=50,
    topMargin=65,
    bottomMargin=55
)

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="CoverTitle",
    parent=styles["Title"],
    fontSize=30,
    leading=38,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=20
))

styles.add(ParagraphStyle(
    name="Chapter",
    parent=styles["Heading1"],
    fontSize=19,
    leading=25,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=18
))

styles.add(ParagraphStyle(
    name="PolicyText",
    parent=styles["BodyText"],
    fontSize=10.5,
    leading=17,
    spaceAfter=10
))

styles.add(ParagraphStyle(
    name="SubHeading",
    parent=styles["Heading2"],
    fontSize=12,
    textColor=colors.HexColor("#2874A6"),
    spaceBefore=10,
    spaceAfter=6
))

story = []

def add(text, style="PolicyText"):
    story.append(Paragraph(text, styles[style]))

def bullet_list(items):
    for item in items:
        add("&#8226; " + item)

def new_page(title, intro, sections):
    add(title, "Chapter")
    add(intro)
    for heading, items in sections:
        add(heading, "SubHeading")
        bullet_list(items)
    story.append(PageBreak())


# PAGE 1 - COVER
story.append(Spacer(1, 1.4 * inch))
add("SHOPSMART", "CoverTitle")
add("COMPANY POLICY HANDBOOK", "CoverTitle")
story.append(Spacer(1, 25))
add("Human Resources & Workplace Guidelines", "Heading2")
story.append(Spacer(1, 35))

cover_data = [
    ["Document", "Company Policy Handbook"],
    ["Company", "ShopSmart (Fictional Sample)"],
    ["Version", "1.0 - Sample Edition"],
    ["Date", "13 December 2026"],
    ["Status", "For Demonstration Only"]
]

table = Table(cover_data, colWidths=[140, 270])
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#DCE6F1")),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 10),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
]))
story.append(table)
story.append(Spacer(1, 35))
add("SAMPLE DOCUMENT - NOT AN OFFICIAL COMPANY POLICY")
story.append(PageBreak())


# PAGE 2
new_page("1. Company Introduction",
"Welcome to ShopSmart. This fictional sample handbook describes "
"illustrative workplace standards and employee guidelines.",
[
("1.1 Company Overview", [
"ShopSmart is a fictional retail and online shopping business.",
"The sample organization focuses on customer service, product quality "
"and responsible business practices.",
"Employees are expected to contribute to a respectful workplace."
]),
("1.2 Purpose of Handbook", [
"Explain general workplace expectations.",
"Provide an example of HR policies and procedures.",
"Help employees understand sample organizational standards."
]),
("1.3 Policy Scope", [
"This handbook is an illustrative template.",
"Actual policies must be reviewed and approved by the real organization."
])
])


# PAGE 3
new_page("2. Employee Code of Conduct",
"All employees should maintain professional conduct and respect "
"colleagues, customers and business partners.",
[
("Professional Behaviour", [
"Communicate respectfully with colleagues and customers.",
"Maintain honesty, fairness and professional integrity.",
"Avoid harassment, discrimination and bullying.",
"Respect different opinions and backgrounds."
]),
("Workplace Responsibilities", [
"Complete assigned tasks responsibly.",
"Follow reasonable workplace instructions.",
"Protect company property and resources.",
"Report serious misconduct through appropriate channels."
]),
("Conflict of Interest", [
"Disclose personal interests that may affect business decisions.",
"Do not misuse an organizational position for personal gain."
])
])


# PAGE 4
new_page("3. Working Hours & Attendance",
"Regular attendance and punctuality support effective business operations.",
[
("Working Schedule", [
"Illustrative standard schedule: Monday to Saturday.",
"Sample shift: 9:30 AM to 6:30 PM.",
"Meal and rest breaks should follow applicable law and company arrangements.",
"Actual shifts may vary by department."
]),
("Attendance Rules", [
"Employees should record attendance using the designated system.",
"Employees should notify their supervisor about unexpected absence.",
"Attendance records should be accurate.",
"Any attendance correction should be requested through HR."
]),
("Late Arrival", [
"Repeated lateness may be discussed with the employee.",
"Managers should consider genuine emergencies fairly."
])
])


# PAGE 5
new_page("4. Leave Policy",
"Leave arrangements should support employee wellbeing and business continuity.",
[
("Annual and Casual Leave", [
"Illustrative leave entitlements must be specified in the final company policy.",
"Leave requests should normally be submitted in advance.",
"Approval depends on staffing requirements and applicable law."
]),
("Sick Leave", [
"Employees should inform their supervisor when illness prevents attendance.",
"Supporting documentation may be requested where lawful and appropriate.",
"Medical information should be handled confidentially."
]),
("Public Holidays", [
"Applicable public holidays should be communicated annually.",
"Holiday work and compensatory arrangements must comply with applicable law."
])
])


# PAGE 6
new_page("5. Salary & Payroll Policy",
"Payroll processes should be accurate, transparent and confidential.",
[
("Salary Administration", [
"Salary terms should be stated in the employee's written appointment terms.",
"Payments should follow the agreed payroll schedule.",
"Any applicable statutory deductions should be explained."
]),
("Payroll Records", [
"Employees should verify their salary statements.",
"Discrepancies should be reported to the HR or payroll team.",
"Payroll records should be protected from unauthorized access."
]),
("Salary Confidentiality", [
"Personal payroll information should be accessed only by authorized personnel.",
"Changes to bank details should be submitted securely."
])
])


# PAGE 7
new_page("6. Overtime & Additional Work",
"Additional working hours should be managed fairly and lawfully.",
[
("Prior Approval", [
"Overtime should be authorized by the appropriate manager.",
"Employees should record additional hours accurately.",
"Managers should monitor workloads and avoid unreasonable demands."
]),
("Compensation", [
"Overtime compensation or time off should follow applicable law and written terms.",
"Rates and eligibility should be communicated clearly.",
"No employee should be asked to waive statutory entitlements."
]),
("Record Keeping", [
"Maintain accurate records of hours worked.",
"Raise payroll discrepancies promptly."
])
])


# PAGE 8
new_page("7. Dress Code & Workplace Standards",
"Employees should maintain a clean, safe and professional appearance.",
[
("Dress Expectations", [
"Clothing should be clean and suitable for assigned duties.",
"Uniform requirements, if any, should be communicated by management.",
"Reasonable religious, disability and cultural accommodations should be considered."
]),
("Customer-Facing Staff", [
"Maintain a neat and approachable appearance.",
"Use polite and professional language.",
"Display identification where required for security."
]),
("Workplace Cleanliness", [
"Keep desks and shared areas tidy.",
"Dispose of waste responsibly.",
"Follow hygiene and safety instructions."
])
])


# PAGE 9
new_page("8. Employee Benefits",
"Employee benefits should be documented clearly and administered consistently.",
[
("Illustrative Benefits", [
"Applicable statutory social security benefits.",
"Eligible leave and holiday entitlements.",
"Training and development opportunities.",
"Any additional benefits described in written employment terms."
]),
("Eligibility", [
"Eligibility depends on applicable law and the employee's employment terms.",
"HR should explain enrollment and documentation requirements.",
"Benefit changes should be communicated appropriately."
]),
("Employee Support", [
"Employees may contact HR for benefit-related questions.",
"Personal benefit information should remain confidential."
])
])


# PAGE 10
new_page("9. Work From Home Policy",
"Remote work may be considered where job responsibilities and business needs permit.",
[
("Eligibility and Approval", [
"Remote work requires prior written approval.",
"Some roles may require on-site attendance.",
"Working arrangements should be recorded by the manager."
]),
("Remote Work Expectations", [
"Employees should remain available during agreed working hours.",
"Work tasks and deadlines remain applicable.",
"Employees should maintain a suitable and secure workspace."
]),
("Equipment and Security", [
"Use approved devices and software.",
"Protect company information from unauthorized access.",
"Report lost devices or suspected security incidents promptly."
])
])


# PAGE 11
new_page("10. IT & Data Security Policy",
"Information security is a shared responsibility.",
[
("System Usage", [
"Use authorized accounts and approved software.",
"Do not share passwords or authentication codes.",
"Lock devices when unattended.",
"Do not install unauthorized applications."
]),
("Data Protection", [
"Access only information required for assigned duties.",
"Do not disclose confidential customer or business data.",
"Store documents using approved systems.",
"Report suspected data breaches promptly."
]),
("Internet and Email", [
"Use professional language in business communications.",
"Do not open suspicious attachments or links.",
"Follow applicable privacy and data protection requirements."
])
])


# PAGE 12
new_page("11. Health & Workplace Safety",
"ShopSmart's fictional policy emphasizes a safe and respectful working environment.",
[
("Safety Responsibilities", [
"Follow workplace safety instructions.",
"Keep emergency exits and access routes clear.",
"Report hazards and unsafe conditions.",
"Use required protective equipment where applicable."
]),
("Emergency Procedures", [
"Follow evacuation instructions.",
"Know the location of emergency exits.",
"Report accidents and incidents promptly.",
"Seek appropriate emergency assistance when needed."
]),
("Wellbeing", [
"Maintain respectful workplace relationships.",
"Report harassment or unsafe behaviour.",
"Support reasonable workplace accommodations."
])
])


# PAGE 13
new_page("12. Disciplinary Policy",
"Workplace concerns should be handled fairly, consistently and confidentially.",
[
("Possible Misconduct", [
"Repeated unexplained absence.",
"Serious breach of workplace safety requirements.",
"Harassment, bullying or discrimination.",
"Unauthorized disclosure of confidential information."
]),
("Fair Process", [
"Explain the concern to the employee.",
"Give the employee a reasonable opportunity to respond.",
"Review relevant evidence impartially.",
"Document decisions and reasons."
]),
("Possible Outcomes", [
"Informal guidance or counselling.",
"Written warning where appropriate.",
"Further action consistent with applicable law and employment terms."
])
])


# PAGE 14
new_page("13. Resignation & Notice Period",
"Employment separation should be managed professionally and respectfully.",
[
("Resignation", [
"Employees should submit written resignation to the designated manager or HR.",
"Applicable notice requirements should follow the employment agreement and law.",
"HR should confirm the separation process in writing."
]),
("Handover", [
"Return company equipment and access credentials.",
"Transfer outstanding work and relevant records.",
"Protect confidential information after employment ends."
]),
("Final Settlement", [
"Final salary and other eligible dues should be calculated accurately.",
"Applicable statutory requirements must be followed.",
"Employees may request clarification about their final statement."
])
])


# PAGE 15
new_page("14. Grievance Policy & Employee Declaration",
"Employees should have a fair way to raise workplace concerns.",
[
("Grievance Procedure", [
"Raise the concern with the appropriate manager or HR representative.",
"Provide relevant facts and supporting information.",
"Concerns should be reviewed impartially and confidentially.",
"Employees should not face retaliation for making a good-faith complaint."
]),
("Policy Review", [
"This fictional handbook is an illustrative template.",
"Actual policies require legal and HR review before adoption.",
"Updates should be communicated to affected employees."
]),
("Employee Acknowledgement", [
"I acknowledge that I have received this sample policy handbook.",
"I understand that this is a fictional demonstration document.",
"This acknowledgement does not create an employment agreement."
])
])

# Header and footer
def page_design(canvas, doc):
    canvas.saveState()
    w, h = A4

    canvas.setStrokeColor(colors.HexColor("#17365D"))
    canvas.setLineWidth(1)
    canvas.line(45, h - 42, w - 45, h - 42)

    canvas.setFont("Helvetica-Bold", 9)
    canvas.setFillColor(colors.HexColor("#17365D"))
    canvas.drawString(50, h - 32, "SHOPSMART | POLICY HANDBOOK")

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawCentredString(
        w / 2, 25,
        "SAMPLE - NOT AN OFFICIAL COMPANY DOCUMENT"
    )
    canvas.drawRightString(w - 50, 25, f"Page {doc.page}")

    canvas.saveState()
    canvas.translate(w / 2, h / 2)
    canvas.rotate(35)
    canvas.setFont("Helvetica-Bold", 36)
    canvas.setFillColor(colors.Color(0.7, 0.7, 0.7, alpha=0.14))
    canvas.drawCentredString(0, 0, "SAMPLE")
    canvas.restoreState()

    canvas.restoreState()


doc.build(
    story,
    onFirstPage=page_design,
    onLaterPages=page_design
)

print("PDF Created:", FILE)
