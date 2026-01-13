"""
Data Analysis and PDF Report Generator
Reads CSV data, performs analysis, and generates a formatted PDF report
"""

import csv
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.platypus import Image as RLImage
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfgen import canvas
import statistics
import io

class PDFReportGenerator:
    def __init__(self, filename="sales_report.pdf"):
        self.filename = filename
        self.doc = SimpleDocTemplate(filename, pagesize=letter,
                                     rightMargin=72, leftMargin=72,
                                     topMargin=72, bottomMargin=18)
        self.styles = getSampleStyleSheet()
        self.story = []
        self._setup_custom_styles()
        
    def _setup_custom_styles(self):
        """Create custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a5490'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c5f8d'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='Summary',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12
        ))

    def add_title(self, title):
        """Add main title to report"""
        self.story.append(Paragraph(title, self.styles['CustomTitle']))
        self.story.append(Spacer(1, 0.2*inch))

    def add_heading(self, text):
        """Add section heading"""
        self.story.append(Paragraph(text, self.styles['CustomHeading']))
        self.story.append(Spacer(1, 0.1*inch))

    def add_paragraph(self, text):
        """Add paragraph text"""
        self.story.append(Paragraph(text, self.styles['Summary']))

    def add_table(self, data, col_widths=None, style='default'):
        """Add formatted table to report"""
        table = Table(data, colWidths=col_widths)
        
        if style == 'default':
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
            ]))
        elif style == 'summary':
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f4f8')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8)
            ]))
        
        self.story.append(table)
        self.story.append(Spacer(1, 0.3*inch))

    def add_spacer(self, height=0.2):
        """Add vertical space"""
        self.story.append(Spacer(1, height*inch))

    def generate(self):
        """Build the PDF document"""
        self.doc.build(self.story)
        print(f"Report generated: {self.filename}")


class SalesDataAnalyzer:
    def __init__(self, csv_filename):
        self.csv_filename = csv_filename
        self.data = []
        
    def read_data(self):
        """Read data from CSV file"""
        try:
            with open(self.csv_filename, 'r') as file:
                reader = csv.DictReader(file)
                self.data = list(reader)
            print(f"Loaded {len(self.data)} records from {self.csv_filename}")
            return True
        except FileNotFoundError:
            print(f"Error: File '{self.csv_filename}' not found!")
            return False
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
    
    def analyze(self):
        """Perform statistical analysis on the data"""
        if not self.data:
            return None
        
        # Extract numerical data
        revenues = [float(row['Revenue']) for row in self.data]
        quantities = [int(row['Quantity']) for row in self.data]
        
        # Calculate statistics
        analysis = {
            'total_revenue': sum(revenues),
            'avg_revenue': statistics.mean(revenues),
            'median_revenue': statistics.median(revenues),
            'max_revenue': max(revenues),
            'min_revenue': min(revenues),
            'std_dev': statistics.stdev(revenues) if len(revenues) > 1 else 0,
            'total_quantity': sum(quantities),
            'avg_quantity': statistics.mean(quantities),
            'num_records': len(self.data)
        }
        
        # Product analysis
        product_revenue = {}
        product_quantity = {}
        for row in self.data:
            product = row['Product']
            revenue = float(row['Revenue'])
            quantity = int(row['Quantity'])
            
            product_revenue[product] = product_revenue.get(product, 0) + revenue
            product_quantity[product] = product_quantity.get(product, 0) + quantity
        
        analysis['product_revenue'] = product_revenue
        analysis['product_quantity'] = product_quantity
        analysis['top_product'] = max(product_revenue, key=product_revenue.get)
        
        return analysis


def create_sample_data():
    """Create a sample CSV file for demonstration"""
    sample_data = [
        ['Date', 'Product', 'Quantity', 'Revenue'],
        ['2024-01-15', 'Laptop', '5', '4999.95'],
        ['2024-01-16', 'Mouse', '25', '624.75'],
        ['2024-01-17', 'Keyboard', '15', '1124.85'],
        ['2024-01-18', 'Monitor', '8', '2399.92'],
        ['2024-01-19', 'Laptop', '3', '2999.97'],
        ['2024-01-20', 'Mouse', '30', '749.70'],
        ['2024-01-21', 'Headphones', '12', '1439.88'],
        ['2024-01-22', 'Keyboard', '20', '1499.80'],
        ['2024-01-23', 'Monitor', '6', '1799.94'],
        ['2024-01-24', 'Laptop', '4', '3999.96'],
    ]
    
    filename = 'sample_sales_data.csv'
    with open(filename, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerows(sample_data)
    
    print(f"Sample data created: {filename}")
    return filename


def main():
    """Main function to generate the report"""
    # Create sample data
    csv_file = create_sample_data()
    
    # Initialize analyzer and read data
    analyzer = SalesDataAnalyzer(csv_file)
    if not analyzer.read_data():
        return
    
    # Analyze data
    analysis = analyzer.analyze()
    if not analysis:
        print("No data to analyze!")
        return
    
    # Create PDF report
    report = PDFReportGenerator("Sales_Analysis_Report.pdf")
    
    # Add title
    report.add_title("Sales Analysis Report")
    
    # Add date
    report.add_paragraph(f"<b>Report Generated:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
    report.add_spacer(0.3)
    
    # Executive Summary
    report.add_heading("Executive Summary")
    summary_text = f"""
    This report provides a comprehensive analysis of sales data covering {analysis['num_records']} 
    transactions. The total revenue generated during this period was ${analysis['total_revenue']:,.2f}, 
    with an average transaction value of ${analysis['avg_revenue']:,.2f}. The analysis reveals that 
    <b>{analysis['top_product']}</b> was the top-performing product by revenue.
    """
    report.add_paragraph(summary_text)
    report.add_spacer(0.2)
    
    # Key Metrics Table
    report.add_heading("Key Performance Metrics")
    metrics_data = [
        ['Metric', 'Value'],
        ['Total Revenue', f"${analysis['total_revenue']:,.2f}"],
        ['Average Revenue', f"${analysis['avg_revenue']:,.2f}"],
        ['Median Revenue', f"${analysis['median_revenue']:,.2f}"],
        ['Maximum Revenue', f"${analysis['max_revenue']:,.2f}"],
        ['Minimum Revenue', f"${analysis['min_revenue']:,.2f}"],
        ['Standard Deviation', f"${analysis['std_dev']:,.2f}"],
        ['Total Units Sold', f"{analysis['total_quantity']:,}"],
        ['Average Units per Transaction', f"{analysis['avg_quantity']:.1f}"],
    ]
    report.add_table(metrics_data, col_widths=[3.5*inch, 2*inch], style='summary')
    
    # Product Performance
    report.add_heading("Product Performance Analysis")
    product_data = [['Product', 'Total Revenue', 'Units Sold', 'Avg Price']]
    
    for product in sorted(analysis['product_revenue'].keys()):
        revenue = analysis['product_revenue'][product]
        quantity = analysis['product_quantity'][product]
        avg_price = revenue / quantity
        product_data.append([
            product,
            f"${revenue:,.2f}",
            str(quantity),
            f"${avg_price:,.2f}"
        ])
    
    report.add_table(product_data, col_widths=[1.8*inch, 1.5*inch, 1.2*inch, 1.5*inch])
    
    # Detailed Transaction Data
    report.add_heading("Transaction Details")
    transaction_data = [['Date', 'Product', 'Quantity', 'Revenue']]
    
    for row in analyzer.data:
        transaction_data.append([
            row['Date'],
            row['Product'],
            row['Quantity'],
            f"${float(row['Revenue']):,.2f}"
        ])
    
    report.add_table(transaction_data, col_widths=[1.5*inch, 1.8*inch, 1.2*inch, 1.5*inch])
    
    # Conclusions
    report.add_heading("Conclusions and Recommendations")
    conclusions = f"""
    Based on the analysis, the following key insights were identified:
    <br/><br/>
    <b>1. Revenue Distribution:</b> The revenue shows a standard deviation of ${analysis['std_dev']:,.2f}, 
    indicating {'moderate' if analysis['std_dev'] < analysis['avg_revenue'] else 'high'} variability in transaction values.
    <br/><br/>
    <b>2. Top Performer:</b> {analysis['top_product']} generated the highest revenue of 
    ${analysis['product_revenue'][analysis['top_product']]:,.2f}, making it the star product.
    <br/><br/>
    <b>3. Sales Volume:</b> A total of {analysis['total_quantity']} units were sold across all products, 
    with an average of {analysis['avg_quantity']:.1f} units per transaction.
    <br/><br/>
    <b>Recommendations:</b> Focus marketing efforts on top-performing products while investigating 
    opportunities to boost sales of lower-performing items through promotions or bundling strategies.
    """
    report.add_paragraph(conclusions)
    
    # Generate the report
    report.generate()
    print("\n✓ PDF report successfully generated!")
    print("✓ Sample data file created: sample_sales_data.csv")
    print("✓ Report file created: Sales_Analysis_Report.pdf")


if __name__ == "__main__":
    main()