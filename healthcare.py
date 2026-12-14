
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Preformatted, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from pathlib import Path

# Read your complete dashboard code
code_file = Path("app.py")
output_file = "Healthcare_Dashboard_Full_Code.pdf"

if not code_file.exists():
    raise FileNotFoundError("app.py not found!")

code = code_file.read_text(encoding="utf-8")

# PDF setup
doc = SimpleDocTemplate(
    output_file,
    pagesize=A4,
    rightMargin=15 * mm,
    leftMargin=15 * mm,
    topMargin=18 * mm,
    bottomMargin=18 * mm
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "CodeTitle",
    parent=styles["Title"],
    fontSize=18,
    textColor=colors.HexColor("#1D4ED8"),
    spaceAfter=12
)

code_style = ParagraphStyle(
    "PythonCode",
    fontName="Courier",
    fontSize=6.5,
    leading=8,
    textColor=colors.HexColor("#172033"),
    backColor=colors.HexColor("#F1F5F9"),
    borderPadding=7
)

elements = []

elements.append(
    Paragraph(
        "Healthcare Performance Dashboard",
        title_style
    )
)

elements.append(
    Paragraph(
        "Complete Python Source Code",
        styles["Heading2"]
    )
)

elements.append(Spacer(1, 12))

# Add complete source code with line wrapping
lines = code.splitlines()

wrapped_lines = []
for line in lines:
    if not line:
        wrapped_lines.append("")
    else:
        while len(line) > 100:
            wrapped_lines.append(line[:100])
            line = "    " + line[100:]
        wrapped_lines.append(line)

# Split into manageable PDF sections
chunk_size = 65

for i in range(0, len(wrapped_lines), chunk_size):
    chunk = "\n".join(wrapped_lines[i:i + chunk_size])

    elements.append(
        Preformatted(chunk, code_style)
    )

    if i + chunk_size < len(wrapped_lines):
        elements.append(PageBreak())

def add_page_number(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawCentredString(
        A4[0] / 2,
        10 * mm,
        f"Healthcare Dashboard | Page {document.page}"
    )
    canvas.restoreState()

doc.build(
    elements,
    onFirstPage=add_page_number,
    onLaterPages=add_page_number
)

print(f"PDF created successfully: {output_file}")
