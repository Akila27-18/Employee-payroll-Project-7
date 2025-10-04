from django.shortcuts import render, redirect
from .models import Employee, Attendance, Payroll
from django.http import HttpResponse
import csv
from django.template.loader import get_template
from xhtml2pdf import pisa

def dashboard(request):
    if request.method == 'POST' and 'name' in request.POST:
        email = request.POST['email']
        # Avoid duplicate email
        if not Employee.objects.filter(email=email).exists():
            Employee.objects.create(
                name=request.POST['name'],
                department=request.POST['department'],
                salary=request.POST['salary'],
                email=email
            )
        return redirect('dashboard')

    employees = Employee.objects.count()
    attendance_today = Attendance.objects.filter(date='2025-10-04', status='Present').count()
    payroll_processed = Payroll.objects.count()

    attendance_present = Attendance.objects.filter(status='Present').count()
    attendance_late = Attendance.objects.filter(status='Late').count()
    attendance_absent = Attendance.objects.filter(status='Absent').count()
    attendance_leave = Attendance.objects.filter(status='Leave').count()

    # Convert Payroll queryset to JSON-serializable list
    payroll_data = list(
        Payroll.objects.values(
            'employee__name', 'base_salary', 'deductions', 'bonus', 'net_salary'
        )
    )

    context = {
        'total_employees': employees,
        'attendance_today': attendance_today,
        'payroll_processed': payroll_processed,
        'employee_list': Employee.objects.all(),
        'attendance_list': Attendance.objects.all(),
        'payroll_list': payroll_data,
        'attendance_present': attendance_present,
        'attendance_late': attendance_late,
        'attendance_absent': attendance_absent,
        'attendance_leave': attendance_leave,
    }
    return render(request, 'hr/dashboard.html', context)


def export_payroll_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="payroll.csv"'
    writer = csv.writer(response)
    writer.writerow(['Employee', 'Month', 'Base Salary', 'Deductions', 'Bonus', 'Net Salary'])
    for payroll in Payroll.objects.all():
        writer.writerow([
            payroll.employee.name,
            payroll.month,
            payroll.base_salary,
            payroll.deductions,
            payroll.bonus,
            payroll.net_salary
        ])
    return response


def export_payroll_pdf(request):
    template_path = 'hr/payroll_pdf.html'
    payroll_data = Payroll.objects.all()
    context = {'payroll_list': payroll_data}
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="payroll.pdf"'
    template = get_template(template_path)
    html = template.render(context)
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('Error generating PDF <pre>' + html + '</pre>')
    return response
