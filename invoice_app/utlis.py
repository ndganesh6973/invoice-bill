import re
import pandas as pd
from datetime import datetime
from decimal import Decimal
from django.core.files.base import ContentFile
from .models import ExtractedInvoice, InvoiceItem, GeneratedCSV

class InvoiceProcessor:
    """Process invoice files and extract data"""
    
    def __init__(self, upload_instance):
        self.upload = upload_instance
    
    def read_file_content(self):
        """Read uploaded file content"""
        try:
            self.upload.file.open('r')
            content = self.upload.file.read()
            self.upload.file.close()
            return content
        except Exception as e:
            raise Exception(f"Error reading file: {str(e)}")
    
    def extract_invoice_data(self, content):
        """Extract invoice data using regex"""
        try:
            extracted_data = {}
            
            # Extract Invoice Number
            invoice_match = re.search(r'Invoice[:\s]+([A-Z0-9\-]+)', content, re.IGNORECASE)
            extracted_data['invoice_number'] = invoice_match.group(1) if invoice_match else 'N/A'
            
            # Extract Date
            date_match = re.search(r'Date[:\s]+(\d{4}-\d{2}-\d{2})', content, re.IGNORECASE)
            if date_match:
                try:
                    extracted_data['invoice_date'] = datetime.strptime(date_match.group(1), '%Y-%m-%d').date()
                except:
                    extracted_data['invoice_date'] = None
            else:
                extracted_data['invoice_date'] = None
            
            # Extract Items and amounts
            item_pattern = r'([A-Za-z0-9\s]+?):\s*(\d+(?:\.\d{2})?)'
            items = re.findall(item_pattern, content)
            
            item_list = []
            total_amount = Decimal('0.00')
            
            for item_name, amount in items:
                # Skip if it matches 'Invoice', 'Date', or 'Total' patterns
                if not any(keyword in item_name.lower() for keyword in ['invoice', 'date', 'total']):
                    item_list.append({
                        'item_name': item_name.strip(),
                        'amount': Decimal(amount)
                    })
                    total_amount += Decimal(amount)
            
            extracted_data['items'] = item_list
            extracted_data['total'] = total_amount
            
            return extracted_data
        
        except Exception as e:
            raise Exception(f"Error extracting data: {str(e)}")
    
    def save_to_database(self, extracted_data):
        """Save extracted data to database"""
        try:
            # Create ExtractedInvoice
            invoice = ExtractedInvoice.objects.create(
                upload=self.upload,
                invoice_number=extracted_data['invoice_number'],
                invoice_date=extracted_data['invoice_date'],
                total_amount=extracted_data['total']
            )
            
            # Create InvoiceItems
            for item_data in extracted_data['items']:
                InvoiceItem.objects.create(
                    invoice=invoice,
                    item_name=item_data['item_name'],
                    amount=item_data['amount']
                )
            
            return invoice
        
        except Exception as e:
            raise Exception(f"Error saving to database: {str(e)}")
    
    def generate_csv(self, invoice):
        """Generate CSV file from extracted data"""
        try:
            # Prepare data for CSV
            rows = []
            
            # Header row
            rows.append({
                'Type': 'Invoice Header',
                'Invoice Number': invoice.invoice_number,
                'Date': str(invoice.invoice_date) if invoice.invoice_date else 'N/A',
                'Description': '',
                'Amount': ''
            })
            
            # Item rows
            for item in invoice.items.all():
                rows.append({
                    'Type': 'Item',
                    'Invoice Number': invoice.invoice_number,
                    'Date': str(invoice.invoice_date) if invoice.invoice_date else 'N/A',
                    'Description': item.item_name,
                    'Amount': float(item.amount)
                })
            
            # Total row
            rows.append({
                'Type': 'Total',
                'Invoice Number': invoice.invoice_number,
                'Date': str(invoice.invoice_date) if invoice.invoice_date else 'N/A',
                'Description': 'Grand Total',
                'Amount': float(invoice.total_amount)
            })
            
            # Create DataFrame
            df = pd.DataFrame(rows)
            
            # Convert to CSV string
            csv_content = df.to_csv(index=False)
            
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"invoice_{invoice.invoice_number}_{timestamp}.csv"
            
            # Save to database
            csv_file = GeneratedCSV.objects.create(
                invoice=invoice,
                filename=filename
            )
            csv_file.csv_file.save(filename, ContentFile(csv_content.encode('utf-8')))
            
            return csv_file
        
        except Exception as e:
            raise Exception(f"Error generating CSV: {str(e)}")
    
    def process(self):
        """Main processing method"""
        try:
            # Update status
            self.upload.status = 'processing'
            self.upload.save()
            
            # Read file
            content = self.read_file_content()
            
            # Extract data
            extracted_data = self.extract_invoice_data(content)
            
            # Save to database
            invoice = self.save_to_database(extracted_data)
            
            # Generate CSV
            csv_file = self.generate_csv(invoice)
            
            # Update status
            self.upload.status = 'completed'
            self.upload.save()
            
            return {
                'success': True,
                'invoice': invoice,
                'csv_file': csv_file
            }
        
        except Exception as e:
            # Update status
            self.upload.status = 'failed'
            self.upload.error_message = str(e)
            self.upload.save()
            
            return {
                'success': False,
                'error': str(e)
            }
