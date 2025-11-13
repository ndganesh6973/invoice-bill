from django.contrib import admin
from .models import InvoiceUpload, ExtractedInvoice, InvoiceItem, GeneratedCSV

@admin.register(InvoiceUpload)
class InvoiceUploadAdmin(admin.ModelAdmin):
    list_display = ['id', 'original_filename', 'status', 'uploaded_at']
    list_filter = ['status', 'uploaded_at']
    search_fields = ['original_filename']

@admin.register(ExtractedInvoice)
class ExtractedInvoiceAdmin(admin.ModelAdmin):
    list_display = ['id', 'invoice_number', 'invoice_date', 'total_amount', 'extracted_at']
    list_filter = ['extracted_at']
    search_fields = ['invoice_number']

@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'invoice', 'item_name', 'amount']
    list_filter = ['created_at']
    search_fields = ['item_name']

@admin.register(GeneratedCSV)
class GeneratedCSVAdmin(admin.ModelAdmin):
    list_display = ['id', 'filename', 'generated_at']
    list_filter = ['generated_at']
