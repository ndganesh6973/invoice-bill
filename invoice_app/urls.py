from django.urls import path
from . import views

app_name = 'invoice_app'

urlpatterns = [
    path('', views.home, name='home'),
    path('api/upload/', views.upload_invoice, name='upload_invoice'),
    path('api/download/<int:csv_id>/', views.download_csv, name='download_csv'),
    path('invoice/<int:invoice_id>/', views.view_invoice, name='view_invoice'),
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('api/health/', views.api_health, name='api_health'),
]
