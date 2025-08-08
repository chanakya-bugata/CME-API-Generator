import json
import yaml
from typing import Dict, List, Any, Optional
from pathlib import Path
import asyncio
from datetime import datetime
import io

# Try to import PDF generation libraries
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("Warning: ReportLab not available. PDF generation will be disabled.")

try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    print("Warning: WeasyPrint not available. HTML to PDF conversion will be disabled.")
except OSError:
    WEASYPRINT_AVAILABLE = False
    print("Warning: WeasyPrint dependencies not available. HTML to PDF conversion will be disabled.")

class PDFGenerator:
    def __init__(self):
        """Initialize the PDF generator"""
        self.styles = getSampleStyleSheet() if REPORTLAB_AVAILABLE else None
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom styles for PDF generation"""
        if not REPORTLAB_AVAILABLE:
            return
        
        # Custom styles
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=12,
            textColor=colors.darkblue
        )
        
        self.subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=8,
            textColor=colors.darkgreen
        )
        
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6
        )
        
        self.code_style = ParagraphStyle(
            'CustomCode',
            parent=self.styles['Code'],
            fontSize=9,
            fontName='Courier',
            leftIndent=20,
            spaceAfter=6
        )
    
    async def generate_pdf(self, api_spec: Dict[str, Any], doc_spec: Dict[str, Any], project_name: str) -> bytes:
        """Generate PDF documentation from API specification and documentation"""
        if not REPORTLAB_AVAILABLE:
            raise ImportError("ReportLab is required for PDF generation")
        
        try:
            # Create PDF buffer
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
            
            # Build PDF content
            story = []
            
            # Title page
            story.extend(self._generate_title_page(project_name, api_spec))
            story.append(PageBreak())
            
            # Table of contents
            story.extend(self._generate_table_of_contents())
            story.append(PageBreak())
            
            # Overview
            story.extend(self._generate_overview_section(api_spec, doc_spec))
            story.append(PageBreak())
            
            # Authentication
            story.extend(self._generate_authentication_section(doc_spec))
            story.append(PageBreak())
            
            # Endpoints
            story.extend(self._generate_endpoints_section(api_spec))
            story.append(PageBreak())
            
            # Examples
            story.extend(self._generate_examples_section(doc_spec))
            story.append(PageBreak())
            
            # Error codes
            story.extend(self._generate_error_codes_section(doc_spec))
            story.append(PageBreak())
            
            # Rate limiting
            story.extend(self._generate_rate_limiting_section(doc_spec))
            story.append(PageBreak())
            
            # Deployment
            story.extend(self._generate_deployment_section(doc_spec))
            
            # Build PDF
            doc.build(story)
            
            # Get PDF content
            pdf_content = buffer.getvalue()
            buffer.close()
            
            return pdf_content
            
        except Exception as e:
            print(f"PDF generation error: {e}")
            # Return a simple PDF with error information
            return self._generate_error_pdf(project_name, str(e))
    
    def _generate_error_pdf(self, project_name: str, error_message: str) -> bytes:
        """Generate a simple error PDF when main generation fails"""
        if not REPORTLAB_AVAILABLE:
            raise ImportError("ReportLab is required for PDF generation")
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
        
        story = []
        
        # Title
        title = Paragraph(f"API Documentation - {project_name}", self.title_style)
        story.append(title)
        story.append(Spacer(1, 30))
        
        # Error message
        error_text = Paragraph(f"PDF generation failed: {error_message}", self.body_style)
        story.append(error_text)
        story.append(Spacer(1, 20))
        
        # Instructions
        instructions = Paragraph("Please try again or contact support if the issue persists.", self.body_style)
        story.append(instructions)
        
        doc.build(story)
        pdf_content = buffer.getvalue()
        buffer.close()
        
        return pdf_content
    
    def _generate_title_page(self, project_name: str, api_spec: Dict[str, Any]) -> List:
        """Generate title page"""
        story = []
        
        # Title
        title = Paragraph(f"API Documentation<br/>{project_name}", self.title_style)
        story.append(title)
        story.append(Spacer(1, 30))
        
        # Version and date
        version = api_spec.get("info", {}).get("version", "1.0.0")
        date_str = datetime.now().strftime("%B %d, %Y")
        
        version_text = Paragraph(f"Version: {version}", self.body_style)
        date_text = Paragraph(f"Generated: {date_str}", self.body_style)
        
        story.append(version_text)
        story.append(Spacer(1, 6))
        story.append(date_text)
        story.append(Spacer(1, 30))
        
        # Description
        description = api_spec.get("info", {}).get("description", "")
        if description:
            desc_text = Paragraph(f"Description: {description}", self.body_style)
            story.append(desc_text)
            story.append(Spacer(1, 30))
        
        # Generated by
        generated_by = Paragraph("Generated by AI-Powered API Generator", self.body_style)
        story.append(generated_by)
        
        return story
    
    def _generate_table_of_contents(self) -> List:
        """Generate table of contents"""
        story = []
        
        toc_title = Paragraph("Table of Contents", self.heading_style)
        story.append(toc_title)
        story.append(Spacer(1, 20))
        
        # TOC items
        toc_items = [
            "1. Overview",
            "2. Authentication",
            "3. Endpoints",
            "4. Examples",
            "5. Error Codes",
            "6. Rate Limiting",
            "7. Deployment"
        ]
        
        for item in toc_items:
            toc_item = Paragraph(item, self.body_style)
            story.append(toc_item)
            story.append(Spacer(1, 6))
        
        return story
    
    def _generate_overview_section(self, api_spec: Dict[str, Any], doc_spec: Dict[str, Any]) -> List:
        """Generate overview section"""
        story = []
        
        # Section title
        title = Paragraph("1. Overview", self.heading_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # API information
        info = api_spec.get("info", {})
        title_text = info.get("title", "API")
        version_text = info.get("version", "1.0.0")
        description = info.get("description", "")
        
        story.append(Paragraph(f"<b>API Title:</b> {title_text}", self.body_style))
        story.append(Spacer(1, 6))
        story.append(Paragraph(f"<b>Version:</b> {version_text}", self.body_style))
        story.append(Spacer(1, 6))
        
        if description:
            story.append(Paragraph(f"<b>Description:</b> {description}", self.body_style))
            story.append(Spacer(1, 12))
        
        # Servers
        servers = api_spec.get("servers", [])
        if servers:
            story.append(Paragraph("<b>Available Servers:</b>", self.body_style))
            story.append(Spacer(1, 6))
            
            for server in servers:
                server_url = server.get("url", "")
                server_desc = server.get("description", "")
                server_text = f"• {server_url} - {server_desc}"
                story.append(Paragraph(server_text, self.body_style))
                story.append(Spacer(1, 3))
        
        return story
    
    def _generate_authentication_section(self, doc_spec: Dict[str, Any]) -> List:
        """Generate authentication section"""
        story = []
        
        # Section title
        title = Paragraph("2. Authentication", self.heading_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        auth_docs = doc_spec.get("documentation", {}).get("authentication", {})
        
        # Authentication methods
        methods = auth_docs.get("methods", {})
        if isinstance(methods, dict):
            for method_name, method_info in methods.items():
                story.append(Paragraph(f"<b>{method_name.upper()}</b>", self.subheading_style))
                story.append(Spacer(1, 6))
                
                if isinstance(method_info, dict):
                    description = method_info.get("description", "")
                    if description:
                        story.append(Paragraph(description, self.body_style))
                        story.append(Spacer(1, 6))
                    
                    # Example
                    example = method_info.get("example", "")
                    if example:
                        story.append(Paragraph("<b>Example:</b>", self.body_style))
                        story.append(Paragraph(str(example), self.code_style))
                        story.append(Spacer(1, 12))
                else:
                    story.append(Paragraph(str(method_info), self.body_style))
                    story.append(Spacer(1, 12))
        
        return story
    
    def _generate_endpoints_section(self, api_spec: Dict[str, Any]) -> List:
        """Generate endpoints section"""
        story = []
        
        # Section title
        title = Paragraph("3. Endpoints", self.heading_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        paths = api_spec.get("paths", {})
        
        for path, methods in paths.items():
            for method, method_spec in methods.items():
                # Endpoint title
                endpoint_title = f"{method.upper()} {path}"
                story.append(Paragraph(endpoint_title, self.subheading_style))
                story.append(Spacer(1, 6))
                
                # Description
                description = method_spec.get("description", "")
                if description:
                    story.append(Paragraph(description, self.body_style))
                    story.append(Spacer(1, 6))
                
                # Parameters
                parameters = method_spec.get("parameters", [])
                if parameters:
                    story.append(Paragraph("<b>Parameters:</b>", self.body_style))
                    story.append(Spacer(1, 6))
                    
                    param_data = [["Name", "Type", "Required", "Description"]]
                    for param in parameters:
                        param_data.append([
                            param.get("name", ""),
                            param.get("schema", {}).get("type", ""),
                            "Yes" if param.get("required", False) else "No",
                            param.get("description", "")
                        ])
                    
                    param_table = Table(param_data, colWidths=[1.5*inch, 1*inch, 0.8*inch, 2.7*inch])
                    param_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    story.append(param_table)
                    story.append(Spacer(1, 12))
                
                # Responses
                responses = method_spec.get("responses", {})
                if responses:
                    story.append(Paragraph("<b>Responses:</b>", self.body_style))
                    story.append(Spacer(1, 6))
                    
                    for status_code, response in responses.items():
                        response_desc = response.get("description", "")
                        story.append(Paragraph(f"<b>{status_code}:</b> {response_desc}", self.body_style))
                        story.append(Spacer(1, 3))
                    
                    story.append(Spacer(1, 12))
        
        return story
    
    def _generate_examples_section(self, doc_spec: Dict[str, Any]) -> List:
        """Generate examples section"""
        story = []
        
        # Section title
        title = Paragraph("4. Examples", self.heading_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        examples = doc_spec.get("documentation", {}).get("examples", {})
        
        if isinstance(examples, dict):
            for language, language_examples in examples.items():
                story.append(Paragraph(f"<b>{language.upper()} Examples:</b>", self.subheading_style))
                story.append(Spacer(1, 6))
                
                if isinstance(language_examples, dict):
                    for endpoint, example in language_examples.items():
                        story.append(Paragraph(f"<b>{endpoint}:</b>", self.body_style))
                        story.append(Paragraph(str(example), self.code_style))
                        story.append(Spacer(1, 12))
                elif isinstance(language_examples, list):
                    for example in language_examples:
                        story.append(Paragraph(str(example), self.code_style))
                        story.append(Spacer(1, 6))
                else:
                    story.append(Paragraph(str(language_examples), self.code_style))
                    story.append(Spacer(1, 6))
        elif isinstance(examples, list):
            for example in examples:
                story.append(Paragraph(str(example), self.code_style))
                story.append(Spacer(1, 6))
        
        return story
    
    def _generate_error_codes_section(self, doc_spec: Dict[str, Any]) -> List:
        """Generate error codes section"""
        story = []
        
        # Section title
        title = Paragraph("5. Error Codes", self.heading_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        error_codes = doc_spec.get("documentation", {}).get("error_codes", {})
        
        if isinstance(error_codes, dict):
            for status_code, error_info in error_codes.items():
                story.append(Paragraph(f"<b>{status_code}:</b> {error_info.get('title', '') if isinstance(error_info, dict) else str(error_info)}", self.subheading_style))
                story.append(Spacer(1, 6))
                
                if isinstance(error_info, dict):
                    description = error_info.get("description", "")
                    if description:
                        story.append(Paragraph(description, self.body_style))
                        story.append(Spacer(1, 6))
        
        return story
    
    def _generate_rate_limiting_section(self, doc_spec: Dict[str, Any]) -> List:
        """Generate rate limiting section"""
        story = []
        
        # Section title
        title = Paragraph("6. Rate Limiting", self.heading_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        rate_limiting = doc_spec.get("documentation", {}).get("rate_limiting", {})
        
        limits = rate_limiting.get("limits", {})
        if isinstance(limits, dict):
            for limit_type, limit_value in limits.items():
                story.append(Paragraph(f"<b>{limit_type}:</b> {limit_value}", self.body_style))
                story.append(Spacer(1, 6))
        
        return story
    
    def _generate_deployment_section(self, doc_spec: Dict[str, Any]) -> List:
        """Generate deployment section"""
        story = []
        
        # Section title
        title = Paragraph("7. Deployment", self.heading_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        deployment = doc_spec.get("documentation", {}).get("deployment", {})
        
        # Environments
        environments = deployment.get("environments", {})
        if isinstance(environments, dict):
            story.append(Paragraph("<b>Environments:</b>", self.subheading_style))
            story.append(Spacer(1, 6))
            
            for env_name, env_info in environments.items():
                story.append(Paragraph(f"<b>{env_name.title()}:</b>", self.body_style))
                if isinstance(env_info, dict):
                    story.append(Paragraph(f"URL: {env_info.get('url', '')}", self.body_style))
                    story.append(Paragraph(f"Description: {env_info.get('description', '')}", self.body_style))
                else:
                    story.append(Paragraph(str(env_info), self.body_style))
                story.append(Spacer(1, 6))
        
        return story
    
    async def generate_html_pdf(self, api_spec: Dict[str, Any], doc_spec: Dict[str, Any], project_name: str) -> bytes:
        """Generate PDF from HTML using WeasyPrint (alternative method)"""
        if not WEASYPRINT_AVAILABLE:
            raise ImportError("WeasyPrint is required for HTML to PDF conversion")
        
        # Generate HTML content
        html_content = self._generate_html_content(api_spec, doc_spec, project_name)
        
        # Convert HTML to PDF
        html_doc = HTML(string=html_content)
        pdf_content = html_doc.write_pdf()
        
        return pdf_content
    
    def _generate_html_content(self, api_spec: Dict[str, Any], doc_spec: Dict[str, Any], project_name: str) -> str:
        """Generate HTML content for PDF conversion"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>API Documentation - {project_name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; }}
                h2 {{ color: #34495e; margin-top: 30px; }}
                h3 {{ color: #27ae60; }}
                .code {{ background-color: #f8f9fa; padding: 10px; border-left: 4px solid #3498db; font-family: monospace; }}
                table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <h1>API Documentation - {project_name}</h1>
            <p><strong>Version:</strong> {api_spec.get('info', {}).get('version', '1.0.0')}</p>
            <p><strong>Generated:</strong> {datetime.now().strftime('%B %d, %Y')}</p>
            
            <h2>Overview</h2>
            <p>{api_spec.get('info', {}).get('description', 'No description available')}</p>
            
            <h2>Endpoints</h2>
        """
        
        # Add endpoints
        paths = api_spec.get("paths", {})
        for path, methods in paths.items():
            for method, method_spec in methods.items():
                html += f"""
                <h3>{method.upper()} {path}</h3>
                <p>{method_spec.get('description', 'No description')}</p>
                """
        
        html += """
        </body>
        </html>
        """
        
        return html
