from weasyprint import HTML, CSS
from jinja2 import Template
import sys
import os

# Add shared to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from shared.logging import setup_logging

logger = setup_logging()

class PDFService:
    def __init__(self):
        self.template = Template("""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Cybersecurity Threat Intelligence Report</title>
    <style>
        body {
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 12px;
            line-height: 1.4;
            margin: 40px;
            color: #333;
        }
        .header {
            text-align: center;
            border-bottom: 2px solid #007acc;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        .title {
            font-size: 24px;
            font-weight: bold;
            color: #007acc;
            margin-bottom: 10px;
        }
        .metadata {
            font-size: 10px;
            color: #666;
            margin-bottom: 20px;
        }
        .section {
            margin-bottom: 25px;
        }
        .section-title {
            font-size: 16px;
            font-weight: bold;
            color: #007acc;
            border-bottom: 1px solid #ddd;
            padding-bottom: 5px;
            margin-bottom: 10px;
        }
        .content {
            text-align: justify;
        }
        .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            font-size: 10px;
            color: #666;
            text-align: center;
        }
        .tlp {
            background-color: #ff6b6b;
            color: white;
            padding: 5px 10px;
            border-radius: 3px;
            font-weight: bold;
            display: inline-block;
            margin-bottom: 20px;
        }
        @page {
            size: A4;
            margin: 1in;
        }
    </style>
</head>
<body>
    <div class="header">
        <div class="title">Cybersecurity Threat Intelligence Report</div>
        <div class="metadata">
            Generated: {{ generated_at }}<br>
            Report ID: {{ report_id }}
        </div>
    </div>

    <div class="tlp">TLP: {{ tlp_level }}</div>

    <div class="content">
        {{ content|safe }}
    </div>

    <div class="footer">
        This report contains sensitive threat intelligence information.<br>
        Distribution restricted per TLP guidelines.
    </div>
</body>
</html>
        """)

    def generate_pdf(self, content: str, report_id: str, tlp_level: str = "AMBER") -> bytes:
        try:
            from datetime import datetime
            html_content = self.template.render(
                content=content,
                report_id=report_id,
                generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
                tlp_level=tlp_level
            )

            # Generate PDF from HTML
            html_doc = HTML(string=html_content)
            pdf_bytes = html_doc.write_pdf()

            logger.info(f"PDF generated for report {report_id}")
            return pdf_bytes
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            raise