import io
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf(invoice):
    """Generates a binary PDF buffer for an invoice object."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=24, leading=28, textColor=colors.HexColor('#1e293b'))
    meta_style = ParagraphStyle('MetaStyle', parent=styles['Normal'], fontSize=10, leading=14, textColor=colors.HexColor('#475569'))
    bold_meta = ParagraphStyle('BoldMeta', parent=meta_style, fontName='Helvetica-Bold')
    
    story = []
    
    # Header Table: Company / Invoice Info
    header_data = [
        [
            Paragraph("<b>INVOICE GENERATOR INC.</b><br/>123 Business Rd, Suite 100<br/>Tech City, TC 90210<br/>billing@company.com", meta_style),
            Paragraph(f"<font size=20 color='#2563eb'><b>INVOICE</b></font><br/><br/><b>Invoice #:</b> {invoice.invoice_number}<br/><b>Issue Date:</b> {invoice.issue_date}<br/><b>Due Date:</b> {invoice.due_date}<br/><b>Status:</b> {invoice.status.upper()}", meta_style)
        ]
    ]
    header_table = Table(header_data, colWidths=[270, 270])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ALIGN', (1,0), (1,0), 'RIGHT'),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 20))
    
    # Bill To Section
    client = invoice.client
    bill_to_text = f"<b>BILL TO:</b><br/><b>{client.name}</b><br/>{client.email}<br/>{client.address or ''}<br/>{client.phone or ''}"
    story.append(Paragraph(bill_to_text, meta_style))
    story.append(Spacer(1, 15))
    
    # Invoice Items Table
    table_data = [["Description", "Qty", "Unit Price ($)", "Total ($)"]]
    for item in invoice.items:
        table_data.append([
            Paragraph(item.description, meta_style),
            str(item.quantity),
            f"{item.unit_price:.2f}",
            f"{item.amount:.2f}"
        ])
        
    items_table = Table(table_data, colWidths=[280, 50, 105, 105])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f5f9')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0f172a')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('ALIGN', (1,0), (-1,-1), 'RIGHT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 15))
    
    # Summary Table
    summary_data = [
        ["Subtotal:", f"${invoice.subtotal:.2f}"],
        [f"Tax ({invoice.tax_rate}%):", f"${invoice.tax_amount:.2f}"],
        ["Discount:", f"-${invoice.discount:.2f}"],
        ["Total Amount:", f"${invoice.total_amount:.2f}"]
    ]
    summary_table = Table(summary_data, colWidths=[435, 105])
    summary_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'RIGHT'),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,-1), (-1,-1), colors.HexColor('#2563eb')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(summary_table)
    
    if invoice.notes:
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"<b>Notes & Instructions:</b><br/>{invoice.notes}", meta_style))
        
    doc.build(story)
    buffer.seek(0)
    return buffer
