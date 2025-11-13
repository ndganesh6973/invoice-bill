from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, FileResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.conf import settings
from .models import InvoiceUpload, ExtractedInvoice, GeneratedCSV
from .utlis import InvoiceProcessor
import os

def home(request):
    """Home page with upload form"""
    recent_uploads = InvoiceUpload.objects.all()[:10]
    return render(request, 'invoice_app/home.html', {
        'recent_uploads': recent_uploads
    })

@require_http_methods(["POST"])
def upload_invoice(request):
    """Handle invoice file upload and processing"""
    try:
        # Check if file is present
        if 'file' not in request.FILES:
            return JsonResponse({
                'success': False,
                'message': 'No file provided'
            }, status=400)
        
        uploaded_file = request.FILES['file']
        
        # Validate file size
        if uploaded_file.size > settings.MAX_UPLOAD_SIZE:
            return JsonResponse({
                'success': False,
                'message': 'File size exceeds 16MB limit'
            }, status=400)
        
        # Validate file type
        if not uploaded_file.name.endswith('.txt'):
            return JsonResponse({
                'success': False,
                'message': 'Only .txt files are allowed'
            }, status=400)
        
        # Create InvoiceUpload instance
        upload = InvoiceUpload.objects.create(
            file=uploaded_file,
            original_filename=uploaded_file.name,
            status='pending'
        )
        
        # Process the invoice
        processor = InvoiceProcessor(upload)
        result = processor.process()
        
        if result['success']:
            invoice = result['invoice']
            csv_file = result['csv_file']
            
            # Prepare response data
            items_data = [
                {
                    'item_name': item.item_name,
                    'amount': float(item.amount)
                }
                for item in invoice.items.all()
            ]
            
            return JsonResponse({
                'success': True,
                'message': 'Invoice processed successfully',
                'data': {
                    'upload_id': upload.id,
                    'invoice_id': invoice.id,
                    'invoice_number': invoice.invoice_number,
                    'invoice_date': str(invoice.invoice_date) if invoice.invoice_date else None,
                    'total_amount': float(invoice.total_amount),
                    'items': items_data,
                    'csv_filename': csv_file.filename,
                    'csv_id': csv_file.id
                }
            })
        else:
            return JsonResponse({
                'success': False,
                'message': result['error']
            }, status=500)
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)

def download_csv(request, csv_id):
    """Download generated CSV file"""
    try:
        csv_file = get_object_or_404(GeneratedCSV, id=csv_id)
        
        # Open file
        response = FileResponse(csv_file.csv_file.open('rb'), content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{csv_file.filename}"'
        
        return response
    
    except Exception as e:
        return HttpResponse(f"Error: {str(e)}", status=500)

def view_invoice(request, invoice_id):
    """View invoice details"""
    invoice = get_object_or_404(ExtractedInvoice, id=invoice_id)
    return render(request, 'invoice_app/invoice_detail.html', {
        'invoice': invoice
    })

def invoice_list(request):
    """List all processed invoices"""
    invoices = ExtractedInvoice.objects.all()
    return render(request, 'invoice_app/invoice_list.html', {
        'invoices': invoices
    })

@require_http_methods(["GET"])
def api_health(request):
    """API health check"""
    return JsonResponse({
        'status': 'running',
        'message': 'Invoice Processing API is healthy'
    })
