#!/usr/bin/env python3
"""
Generate a nicely formatted PDF from the CVPR papers CSV file.
"""

import csv
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.colors import HexColor

def create_pdf_from_csv(csv_file='cvpr_2024_paper_details.csv', output_file='cvpr_2024_papers.pdf'):
    """
    Create a PDF document from CSV data with numbering and friendly formatting.
    """
    # Read CSV data
    papers = []
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        papers = list(reader)
    
    print(f"Generating PDF for {len(papers)} papers...")
    
    # Create PDF document
    doc = SimpleDocTemplate(
        output_file,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # Container for the 'Flowable' objects
    story = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=HexColor('#1a1a1a'),
        spaceAfter=12,
        leading=20,
        alignment=TA_LEFT
    )
    
    author_style = ParagraphStyle(
        'CustomAuthor',
        parent=styles['Normal'],
        fontSize=11,
        textColor=HexColor('#333333'),
        spaceAfter=8,
        leading=14,
        fontName='Helvetica-Oblique'
    )
    
    abstract_style = ParagraphStyle(
        'CustomAbstract',
        parent=styles['Normal'],
        fontSize=10,
        textColor=HexColor('#444444'),
        spaceAfter=16,
        leading=14,
        alignment=TA_JUSTIFY,
        leftIndent=20,
        rightIndent=20
    )
    
    link_style = ParagraphStyle(
        'CustomLink',
        parent=styles['Normal'],
        fontSize=9,
        textColor=HexColor('#0066cc'),
        spaceAfter=4,
        leading=12
    )
    
    number_style = ParagraphStyle(
        'CustomNumber',
        parent=styles['Normal'],
        fontSize=12,
        textColor=HexColor('#666666'),
        fontName='Helvetica-Bold'
    )
    
    # Add title page
    title_page_title = Paragraph("CVPR 2024 Papers", styles['Title'])
    story.append(title_page_title)
    story.append(Spacer(1, 0.5*inch))
    
    subtitle = Paragraph(f"Collection of {len(papers)} Papers from CVPR 2024 Open Access Repository", styles['Heading2'])
    story.append(subtitle)
    story.append(Spacer(1, 0.3*inch))
    
    info = Paragraph("Generated from CVPR 2024 Open Access Repository<br/>Computer Vision Foundation", styles['Normal'])
    story.append(info)
    story.append(PageBreak())
    
    # Process each paper
    for idx, paper in enumerate(papers, 1):
        title = paper.get('title', 'N/A').strip()
        authors = paper.get('authors', '').strip()
        abstract = paper.get('abstract', '').strip()
        pdf_link = paper.get('pdf_link', '').strip()
        detail_url = paper.get('detail_url', '').strip()
        
        # Create table with number on left and title on right
        number_cell = Paragraph(f"<b>{idx}.</b>", number_style)
        title_cell = Paragraph(f"<b>{title}</b>", title_style) if title else Paragraph("N/A", title_style)
        
        # Title row with number
        title_data = [[number_cell, title_cell]]
        title_table = Table(title_data, colWidths=[0.5*inch, 6.5*inch])
        title_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (0, -1), 0),
            ('RIGHTPADDING', (0, 0), (0, -1), 10),
            ('LEFTPADDING', (1, 0), (1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(title_table)
        
        # Authors (indented)
        if authors:
            author_para = Paragraph(f"<i>{authors}</i>", author_style)
            story.append(Spacer(1, 0.05*inch))
            # Indent authors
            indent_table = Table([[Paragraph("", styles['Normal']), author_para]], colWidths=[0.5*inch, 6.5*inch])
            indent_table.setStyle(TableStyle([
                ('LEFTPADDING', (0, 0), (0, -1), 0),
                ('LEFTPADDING', (1, 0), (1, -1), 0),
            ]))
            story.append(indent_table)
        
        # Abstract (indented)
        if abstract:
            abstract_para = Paragraph(f"<b>Abstract:</b> {abstract}", abstract_style)
            story.append(Spacer(1, 0.08*inch))
            indent_table = Table([[Paragraph("", styles['Normal']), abstract_para]], colWidths=[0.5*inch, 6.5*inch])
            indent_table.setStyle(TableStyle([
                ('LEFTPADDING', (0, 0), (0, -1), 0),
                ('LEFTPADDING', (1, 0), (1, -1), 0),
            ]))
            story.append(indent_table)
        
        # Links (indented)
        if pdf_link or detail_url:
            links_text = ""
            if pdf_link:
                links_text += f'<a href="{pdf_link}" color="blue">[PDF]</a> '
            if detail_url:
                links_text += f'<a href="{detail_url}" color="blue">[Details]</a>'
            if links_text:
                link_para = Paragraph(links_text, link_style)
                story.append(Spacer(1, 0.05*inch))
                indent_table = Table([[Paragraph("", styles['Normal']), link_para]], colWidths=[0.5*inch, 6.5*inch])
                indent_table.setStyle(TableStyle([
                    ('LEFTPADDING', (0, 0), (0, -1), 0),
                    ('LEFTPADDING', (1, 0), (1, -1), 0),
                ]))
                story.append(indent_table)
        
        # Add spacing between papers
        story.append(Spacer(1, 0.2*inch))
    
    # Build PDF
    doc.build(story)
    print(f"PDF generated successfully: {output_file}")
    print(f"Total papers included: {len(papers)}")

if __name__ == "__main__":
    import sys
    
    csv_file = 'cvpr_2024_paper_details.csv'
    output_file = 'cvpr_2024_papers.pdf'
    
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    try:
        create_pdf_from_csv(csv_file, output_file)
    except ImportError:
        print("Error: reportlab library is required.")
        print("Please install it using: pip install reportlab")
        sys.exit(1)
    except Exception as e:
        print(f"Error generating PDF: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
