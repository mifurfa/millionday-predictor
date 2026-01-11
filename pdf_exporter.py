from fpdf import FPDF
import datetime

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Million Day AI Predictor - Schedina', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def export_to_pdf(columns_data, title="Previsioni", filename="previsioni.pdf"):
    """
    columns_data: List of lists (e.g. [[1,2,3,4,5], [6,7,8,9,10]])
    title: Title of the section
    """
    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Title Section
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, f"{title}", ln=True, align='L')
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 10, f"Data Generazione: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}", ln=True, align='L')
    pdf.ln(5)
    
    # --- Summary of Played Numbers ("Pool") ---
    all_nums = set()
    for col in columns_data:
        all_nums.update(col)
    sorted_nums = sorted(list(all_nums))
    
    if sorted_nums:
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(0, 5, f"Numeri in Gioco ({len(sorted_nums)}):", ln=True)
        pdf.set_font("Courier", '', 10)
        # Multi-cell in case of many numbers (like Crossword 25)
        pool_str = " - ".join(map(str, sorted_nums))
        pdf.multi_cell(0, 8, pool_str)
        pdf.ln(5)
    # ------------------------------------------

    # Columns Section
    pdf.set_font("Courier", 'B', 16)
    
    # Draw a box for each column
    # Layout: List vertically
    
    for idx, col in enumerate(columns_data):
        # Sort numbers by size for print
        col = sorted(list(col))
        col_str = "  -  ".join(f"{n:02d}" for n in col)
        
        # Design a "Ticket" look
        pdf.set_fill_color(240, 240, 240)
        pdf.rect(10, pdf.get_y(), 190, 15, 'F')
        
        pdf.cell(10, 15, f"#{idx+1}", border=0)
        pdf.cell(0, 15, col_str, border=0, align='C', fill=False)
        pdf.ln(20)
        
        # Page break if needed
        if pdf.get_y() > 270:
            pdf.add_page()
            
    try:
        # Return as bytes for Streamlit
        return pdf.output(dest='S').encode('latin-1')
    except Exception as e:
        return None

