import os
import csv
import pandas as pd
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib.units import inch
from config import Config

class ExportService:
    """Service for exporting receipts to CSV and PDF for accountants"""
    
    @staticmethod
    def export_to_csv(receipts, filename=None):
        """
        Export receipts to CSV file
        
        Args:
            receipts: List of Receipt objects
            filename: Optional filename, auto-generated if None
        
        Returns:
            Path to generated CSV file
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'receipts_export_{timestamp}.csv'
        
        filepath = os.path.join(Config.EXPORTS_FOLDER, filename)
        
        # Prepare data
        data = []
        for receipt in receipts:
            data.append({
                'Date': receipt.date.strftime('%Y-%m-%d') if receipt.date else '',
                'Vendor': receipt.vendor.name if receipt.vendor else '',
                'Amount': f'{receipt.amount:.2f}' if receipt.amount else '0.00',
                'Tax': f'{receipt.tax:.2f}' if receipt.tax else '',
                'Category': receipt.category.name if receipt.category else '',
                'Card': receipt.card.name if receipt.card else '',
                'Card Last 4': receipt.card.last_four if receipt.card else '',
                'Job': receipt.job.name if receipt.job else '',
                'Notes': receipt.notes or '',
                'Receipt Image': receipt.image_path or ''
            })
        
        # Write CSV
        if data:
            df = pd.DataFrame(data)
            df.to_csv(filepath, index=False)
        
        return filepath
    
    @staticmethod
    def export_to_pdf(receipts, filename=None):
        """
        Export receipts to PDF with summary table
        
        Args:
            receipts: List of Receipt objects
            filename: Optional filename, auto-generated if None
        
        Returns:
            Path to generated PDF file
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'receipts_export_{timestamp}.pdf'
        
        filepath = os.path.join(Config.EXPORTS_FOLDER, filename)
        
        # Create PDF
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Title
        title = Paragraph('<b>Receipt Export Report</b>', styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.3 * inch))
        
        # Summary info
        total_amount = sum(r.amount for r in receipts if r.amount)
        summary_text = f'''
        <b>Export Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}<br/>
        <b>Total Receipts:</b> {len(receipts)}<br/>
        <b>Total Amount:</b> ${total_amount:.2f}
        '''
        summary = Paragraph(summary_text, styles['Normal'])
        elements.append(summary)
        elements.append(Spacer(1, 0.3 * inch))
        
        # Table data
        table_data = [['Date', 'Vendor', 'Amount', 'Category', 'Card', 'Job']]
        
        for receipt in receipts:
            table_data.append([
                receipt.date.strftime('%Y-%m-%d') if receipt.date else '',
                receipt.vendor.name if receipt.vendor else '',
                f'${receipt.amount:.2f}' if receipt.amount else '$0.00',
                receipt.category.name if receipt.category else '',
                receipt.card.name if receipt.card else '',
                receipt.job.name if receipt.job else ''
            ])
        
        # Create table
        table = Table(table_data, colWidths=[1*inch, 1.5*inch, 1*inch, 1.2*inch, 1.2*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        
        # Build PDF
        doc.build(elements)
        
        return filepath
    
    @staticmethod
    def get_receipts_by_date_range(session, start_date, end_date):
        """
        Get receipts within date range
        
        Args:
            session: SQLAlchemy session
            start_date: Start date (datetime)
            end_date: End date (datetime)
        
        Returns:
            List of Receipt objects
        """
        from models import Receipt
        
        return session.query(Receipt).filter(
            Receipt.date >= start_date,
            Receipt.date <= end_date
        ).all()
