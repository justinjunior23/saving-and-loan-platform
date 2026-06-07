from django.db import models
from accounts.models import User

class LoanRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    term_months = models.IntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.amount}"

class LoanPayment(models.Model):
    loan_request = models.ForeignKey(LoanRequest, on_delete=models.CASCADE)
    payment_date = models.DateField()
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Payment for {self.loan_request} on {self.payment_date}"

class LoanRepayment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed')
    ]
    loan_request = models.ForeignKey(LoanRequest, on_delete=models.CASCADE)
    repayment_date = models.DateField()
    due_date = models.DateField()
    amount_repaid = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"Repayment for {self.loan_request} on {self.repayment_date}"

    @property
    def is_late(self):
        from django.utils import timezone
        return self.status == 'pending' and timezone.now().date() > self.due_date

class LoanCollateral(models.Model):
    loan_request = models.ForeignKey(LoanRequest, on_delete=models.CASCADE)
    collateral_type = models.CharField(max_length=255)
    collateral_value = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Collateral for {self.loan_request} - {self.collateral_type}"