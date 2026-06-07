from django.db import models
from accounts.models import User
from savings.models import SavingsPlan

class Penalty(models.Model):
    savings_plan = models.ForeignKey(SavingsPlan, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reason = models.TextField()
    date_imposed = models.DateField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, default='pending')
    def __str__(self):
        return f"Penalty of {self.amount} for {self.savings_plan.member.username} - Reason: {self.reason}"
  
from django.db import models
from accounts.models import User
from loans.models import LoanRequest
from savings.models import SavingsPlan

class LoanPenalty(models.Model):
    loan_request = models.ForeignKey(LoanRequest, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    penalty_date = models.DateField(auto_now_add=True)
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.CharField(max_length=255)

    def __str__(self):
        return f"Penalty for {self.loan_request} on {self.penalty_date}"

class SavingsPenalty(models.Model):
    savings_plan = models.ForeignKey(SavingsPlan, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    penalty_date = models.DateField(auto_now_add=True)
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.CharField(max_length=255)

    def __str__(self):
        return f"Penalty for {self.savings_plan} on {self.penalty_date}"    