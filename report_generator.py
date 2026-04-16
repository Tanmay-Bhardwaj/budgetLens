from fpdf import FPDF
import io

class ReportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 16)
        self.cell(0, 10, "BudgetLens: Bullish Stocks Watchlist", ln=True, align="C")
        self.set_font("Helvetica", "I", 10)
        self.cell(0, 10, "Analyzed using fine-tuned FinBERT | Built by Tanmay (@xvir)", ln=True, align="C")
        self.ln(5)

def generate_pdf_report(watchlist_data):
    """
    Takes a list of dictionaries matching the watchlist rows:
    [{'Stock': '...', 'Sector': '...', 'Reason': '...', 'Score': float}]
    Returns PDF bytes.
    """
    pdf = ReportPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)
    
    for item in watchlist_data:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, f"{item['Stock']} ({item['Sector']})", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 8, f"Triggered by Budget Line: {item['Reason']}")
        pdf.cell(0, 8, f"Confidence Score: {item['Score'] * 100:.2f}%", ln=True)
        pdf.ln(5)
        
    return pdf.output(dest="S").encode("latin-1", "replace")
