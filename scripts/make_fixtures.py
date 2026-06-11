#!/usr/bin/env python3
"""Generate realistic meeting-minutes fixtures: .docx, .pdf, .pptx.

Usage: python scripts/make_fixtures.py [out_dir]   (default: tests/fixtures)
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else
           Path(__file__).resolve().parents[1] / "tests/fixtures")
OUT.mkdir(parents=True, exist_ok=True)


def make_docx_iqac_march():
    from docx import Document
    d = Document()
    d.add_heading("IQAC Meeting Minutes", 0)
    d.add_paragraph("Date: 12 March 2025")
    d.add_paragraph("Venue: Conference Hall A")
    d.add_heading("Members Present", 2)
    for n in ["Dr. A. Sharma (Chair)", "Prof. B. Iyer", "Ms. C. Thomas (Registrar)"]:
        d.add_paragraph(n, style="List Bullet")
    d.add_heading("Agenda Items", 2)
    d.add_paragraph("1. Review of sustainability goals and green campus initiatives")
    d.add_paragraph("2. NAAC accreditation documentation status")
    d.add_paragraph("3. Budget approval for solar panel installation")
    d.add_heading("Discussion", 2)
    d.add_paragraph(
        "The committee reviewed progress on carbon footprint reduction across "
        "hostels and academic blocks. Energy consumption fell 12% after the LED "
        "retrofit. The chair stressed alignment with SDG targets and asked for a "
        "rainwater harvesting proposal by April.")
    d.add_paragraph(
        "On accreditation, criterion 3 and 5 documentation is pending; the "
        "registrar will coordinate evidence collection with departments.")
    d.add_heading("Action Items", 2)
    d.add_paragraph("Prepare rainwater harvesting proposal — Prof. B. Iyer")
    d.add_paragraph("Compile criterion 3 evidence — Ms. C. Thomas")
    d.save(OUT / "iqac-minutes-2025-03.docx")


def make_docx_iqac_sept():
    from docx import Document
    d = Document()
    d.add_heading("IQAC Meeting Minutes — September 2025", 0)
    d.add_paragraph("Date: 18 September 2025")
    d.add_heading("Attendees", 2)
    d.add_paragraph("Dr. A. Sharma, Prof. D. Rao, Mr. E. Khan")
    d.add_heading("Agenda", 2)
    d.add_paragraph("1. Sustainability goals — solar project update")
    d.add_paragraph("2. NIRF ranking data submission")
    d.add_heading("Minutes", 2)
    d.add_paragraph(
        "The solar panel installation reached 60% completion. The green campus "
        "audit flagged waste segregation gaps in the canteen. Recycling drives "
        "will run each semester. No resolution was recorded on the rainwater "
        "harvesting proposal raised in March.")
    d.add_paragraph(
        "NIRF data for research publications and patents was validated; "
        "perception survey outreach assigned to the alumni cell.")
    d.save(OUT / "iqac-minutes-2025-09.docx")


def make_pdf_governing_body():
    from fpdf import FPDF
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()
    pdf.set_font("helvetica", "B", 16)
    pdf.cell(0, 10, "Governing Body Meeting Minutes", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", size=11)
    for line in [
        "Date: 2024-11-05    Venue: Board Room",
        "",
        "Agenda Items:",
        "1. Annual sustainability report and environment policy",
        "2. Infrastructure: new laboratory block",
        "",
        "Discussion:",
        "The board adopted the environment policy. Carbon neutrality by 2030",
        "was set as an institutional target. A green fund of Rs. 50 lakh was",
        "sanctioned for energy projects.",
    ]:
        pdf.cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")
    pdf.add_page()
    pdf.set_font("helvetica", "B", 13)
    pdf.cell(0, 10, "Page 2 - Infrastructure", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", size=11)
    for line in [
        "The laboratory block tender was approved. Completion expected by",
        "December 2025. Maintenance backlog review deferred to next meeting.",
    ]:
        pdf.cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(OUT / "governing-body-2024-11.pdf"))


def make_pptx_review():
    from pptx import Presentation
    prs = Presentation()
    s1 = prs.slides.add_slide(prs.slide_layouts[1])
    s1.shapes.title.text = "Quality Review — June 2025"
    s1.placeholders[1].text = ("Meeting date: 10 June 2025\n"
                               "Presented to the IQAC review board")
    s2 = prs.slides.add_slide(prs.slide_layouts[1])
    s2.shapes.title.text = "Sustainability Progress"
    s2.placeholders[1].text = ("LED retrofit complete in all blocks\n"
                               "Solar project at 40%\n"
                               "Green campus ranking submission planned")
    s3 = prs.slides.add_slide(prs.slide_layouts[1])
    s3.shapes.title.text = "Faculty Development"
    s3.placeholders[1].text = ("12 FDP workshops conducted\n"
                               "Mentoring scheme launched for new faculty")
    prs.save(OUT / "quality-review-2025-06.pptx")


if __name__ == "__main__":
    make_docx_iqac_march()
    make_docx_iqac_sept()
    make_pdf_governing_body()
    make_pptx_review()
    print(f"fixtures written to {OUT}")
