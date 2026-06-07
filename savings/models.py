from django.db import models
from accounts.models import User

class SavingsAccount(models.Model):
    member = models.OneToOneField(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date_created = models.DateField(auto_now_add=True)
    def __str__(self):
        return f"{self.member.username}'s Savings Account - {self.amount}"

class Deposit(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    bordereau = models.FileField(upload_to='bordereaux/')
    deposit_date = models.DateField()
    due_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.member.username}'s Deposit of {self.amount} - {self.status}"
    @property
    def is_late(self):
        return self.deposit_date > self.due_date

class MembershipFee(models.Model):
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date_joined = models.DateField(auto_now_add=True)
    def __str__(self):
        return f"{self.member.username}'s Membership Fee - {self.amount}"

class SavingsPlan(models.Model):
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    amount_required = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField()
    frequency = models.CharField(max_length=20)
    duration_months = models.IntegerField()
    penality_amount = models.DecimalField(max_digits=12, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    def __str__(self):
        return f"{self.member.username}'s Savings Plan - {self.amount}"

class SavingsContribution(models.Model):
    savings_plan = models.ForeignKey(SavingsPlan, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    contribution_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, default='pending')
    def __str__(self):
        return f"Contribution of {self.amount} to {self.savings_plan.member.username}'s Savings Plan on {self.contribution_date}"

class PaymentProof(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]
    contribution = models.ForeignKey(SavingsContribution, on_delete=models.CASCADE)
    proof_file = models.FileField(upload_to='payment_proofs/')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    receipt_image = models.ImageField(upload_to='receipts/', null=True, blank=True)
    transaction_reference = models.CharField(max_length=100, null=True, blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_payment_proofs')
    def __str__(self):
        return f"Payment Proof for {self.contribution.savings_plan.member.username}'s Contribution - Status: {self.status}"
    
class  BankAccount(models.Model):
    bank_name = models.CharField(max_length=100)
    account_number = models.CharField(max_length=20)
    account_name = models.CharField(max_length=100)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    def __str__(self):
        return f"{self.member.username}'s Bank Account - {self.bank_name} ({self.account_number})"   
        
         
class Ledger(models.Model):
    TRANSACTION_TYPES = [
        ('JOIN_FEE', 'Join Fee'),
        ('SAVING', 'Saving'),
        ('PENALTY', 'Penalty'),
        ('LOAN_DISBURSEMENT', 'Loan Disbursement'),
        ('LOAN_REPAYMENT', 'Loan Repayment'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField()
    reference_id = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.user.username} - {self.amount}"
    
class  Transaction(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_transactions')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_date = models.DateTimeField(auto_now_add=True)
    description = models.TextField()
    def __str__(self):
        return f"Transaction from {self.sender.username} to {self.recipient.username} - {self.amount} on {self.transaction_date}"