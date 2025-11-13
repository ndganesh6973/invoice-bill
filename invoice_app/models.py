from django.db import models
from django.utils import timezone

class InvoiceUpload(models.Model):
    """Model to store uploaded invoice files"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    file = models.FileField(upload_to='uploads/')
    original_filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'invoice_uploads'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.original_filename} - {self.status}"


class ExtractedInvoice(models.Model):
    """Model to store extracted invoice data"""
    
    upload = models.OneToOneField(InvoiceUpload, on_delete=models.CASCADE, related_name='extracted_data')
    invoice_number = models.CharField(max_length=100)
    invoice_date = models.DateField(null=True, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extracted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'extracted_invoices'
        ordering = ['-extracted_at']
    
    def __str__(self):
        return f"Invoice {self.invoice_number}"


class InvoiceItem(models.Model):
    """Model to store individual invoice items"""
    
    invoice = models.ForeignKey(ExtractedInvoice, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'invoice_items'
        ordering = ['id']
    
    def __str__(self):
        return f"{self.item_name} - ₹{self.amount}"


class GeneratedCSV(models.Model):
    """Model to track generated CSV files"""
    
    invoice = models.OneToOneField(ExtractedInvoice, on_delete=models.CASCADE, related_name='csv_file')
    csv_file = models.FileField(upload_to='outputs/')
    filename = models.CharField(max_length=255)
    generated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'generated_csvs'
        ordering = ['-generated_at']
    
    def __str__(self):
        return self.filename
