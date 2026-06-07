from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from savings.models import SavingsAccount, Deposit
from loans.models import LoanRequest, LoanRepayment
from savings.models import SavingsAccount, Deposit, PaymentProof
from django.db.models import Sum, Avg

@login_required
def member_dashboard(request):
    member = request.user

    
    savings = SavingsAccount.objects.filter(member=member).first()
    recent_deposits = Deposit.objects.filter(member=member).order_by('-uploaded_at')[:5]

    
    active_loan = LoanRequest.objects.filter(user=member, status='approved').first()
    total_loans = LoanRequest.objects.filter(user=member).aggregate(total=Sum('amount'))['total'] or 0

    
    penalties = SavingsPenalty.objects.filter(user=member)
    loan_penalties = LoanPenalty.objects.filter(user=member)

    context = {
        'savings': savings,
        'recent_deposits': recent_deposits,
        'active_loan': active_loan,
        'total_loans': total_loans,
        'penalties': penalties,
        'loan_penalties': loan_penalties,
        'can_topup': active_loan.can_topup if active_loan else False,
    }
    return render(request, 'dashboard/member_dashboard.html', context)
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg, Count
from accounts.models import User
from savings.models import SavingsAccount, Deposit, PaymentProof
from loans.models import LoanRequest, LoanRepayment
from penalities.models import SavingsPenalty, LoanPenalty
from .decorators import role_required  # the decorator we built earlier


@login_required
@role_required('admin')
def admin_dashboard(request):
    total_members = User.objects.filter(role='member').count()
    total_savings = SavingsAccount.objects.aggregate(total=Sum('amount'))['total'] or 0
    total_loans = LoanRequest.objects.filter(status='approved').aggregate(total=Sum('amount'))['total'] or 0
    average_loan_amount = LoanRequest.objects.filter(status='approved').aggregate(avg=Avg('amount'))['avg'] or 0
    total_penalties = SavingsPenalty.objects.aggregate(total=Sum('penalty_amount'))['total'] or 0
    pending_loans = LoanRequest.objects.filter(status='pending').count()
    recent_members = User.objects.filter(role='member').order_by('-date_joined')[:5]

    context = {
        'total_members': total_members,
        'total_savings': total_savings,
        'total_loans': total_loans,
        'average_loan_amount': average_loan_amount,
        'total_penalties': total_penalties,
        'pending_loans': pending_loans,
        'recent_members': recent_members,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
@role_required('staff')
def staff_dashboard(request):
    loan_approvals = LoanRequest.objects.filter(status='pending')
    recent_deposits = Deposit.objects.filter(status='pending').order_by('-uploaded_at')[:5]
    pending_loans = LoanRequest.objects.filter(status='pending').count()
    pending_payment_proofs = PaymentProof.objects.filter(status='pending').count()
    pending_repayments = LoanRepayment.objects.filter(status='pending').count()
    recent_penalties = SavingsPenalty.objects.order_by('-penalty_date')[:5]

    context = {
        'loan_approvals': loan_approvals,
        'recent_deposits': recent_deposits,
        'pending_loans': pending_loans,
        'pending_payment_proofs': pending_payment_proofs,
        'pending_repayments': pending_repayments,
        'recent_penalties': recent_penalties,
    }
    return render(request, 'dashboard/staff_dashboard.html', context)