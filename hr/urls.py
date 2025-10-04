from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('export/csv/', views.export_payroll_csv, name='export_payroll_csv'),
    path('export/pdf/', views.export_payroll_pdf, name='export_payroll_pdf'),
]
