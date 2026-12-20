from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def build_certificate(evidence, result, custody):
    output = BytesIO()
    pdf = canvas.Canvas(output, pagesize=A4)
    width, height = A4
    y = height - 60
    pdf.setTitle(f"Section 63 certificate - {evidence['evidence_id']}")

    def line(text, size=11, gap=20):
        nonlocal y
        pdf.setFont("Helvetica", size)
        pdf.drawString(55, y, text[:110])
        y -= gap

    line("SECTION 63(4) ELECTRONIC RECORD CERTIFICATE", 16, 32)
    line("Draft certificate and AI-generation risk annexure", 11, 28)
    line(f"Evidence ID: {evidence['evidence_id']}")
    line(f"Original file: {evidence['file_name']}")
    line(f"SHA-256: {evidence['file_hash']}")
    line("")
    line("AI-GENERATION RISK ANNEXURE", 13, 24)
    line(f"Risk score: {result.get('riskScore', 0):.4f}")
    line(f"Risk band: {result.get('riskBand', 'Unknown')}")
    line(f"Model: {result.get('model', 'Unknown')}")
    line(f"Frames analysed: {result.get('framesAnalysed', 'Unknown')}")
    line("")
    line("This automated score is an indicator and is not proof of AI generation.")
    line("It should be considered with the underlying evidence and expert review.")
    line("")
    line(f"Chain of custody verified: {'Yes' if custody['chainValid'] else 'No'}")
    line(f"Custody entries: {len(custody['entries'])}")
    line("")
    line("Prepared by Section 63+ Evidence Analyzer (draft).")
    pdf.save()
    return output.getvalue()
