from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime
import os


def generate_pdf(report):
    """Generate PDF report with proper error handling"""
    try:
        # Create reports directory if it doesn't exist
        if not os.path.exists("reports"):
            os.makedirs("reports")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reports/rapport_medical_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename)
        styles = getSampleStyleSheet()
        elements = []
        
        elements.append(
            Paragraph("Rapport Médical Final", styles["Title"])
        )
        elements.append(Spacer(1, 20))
        elements.append(
            Paragraph(
                report.replace("\n", "<br/>"),
                styles["BodyText"]
            )
        )
        
        doc.build(elements)
        return filename
    except Exception as e:
        print(f"Error generating PDF: {e}")
        return None