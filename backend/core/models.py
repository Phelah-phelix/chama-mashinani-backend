from django.db import models
from django.contrib.auth.models import User
from datetime import date
from django.utils import timezone

class ChamaGroup(models.Model):
    name = models.CharField(max_length=100, default="Chama Mashinani")
    description = models.TextField(blank=True, default="")
    contribution_amount = models.DecimalField(max_digits=10, decimal_places=2, default=1000.00)
    cycle_days = models.IntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    admin = models.ForeignKey(User, on_delete=models.CASCADE, related_name='admin_groups')
    members = models.ManyToManyField(User, related_name='chama_groups', blank=True)
    
    def __str__(self):
        return self.name
    
    def total_members(self):
        return self.members.count()
    
    def total_contributions(self):
        from .models import Contribution
        return Contribution.objects.filter(group=self, status='paid').count()

class MemberProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, default="")
    id_number = models.CharField(max_length=20, default="")
    location = models.CharField(max_length=100, blank=True, default="")
    joined_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.phone_number}"
    
    def get_full_name(self):
        return self.user.get_full_name() or self.user.username

class Contribution(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('paid', 'Paid'),
        ('late', 'Late'),
    ]
    
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    group = models.ForeignKey(ChamaGroup, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    paid_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reference_number = models.CharField(max_length=50, blank=True)
    admin_notes = models.TextField(blank=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_contributions')
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.member.username} - {self.amount} - {self.status}"
    
    def calculate_fine(self):
        if self.status == 'late' and self.due_date < date.today():
            days_late = (date.today() - self.due_date).days
            self.fine_amount = self.amount * 0.01 * days_late
            return self.fine_amount
        return 0

class Loan(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('repaid', 'Repaid'),
    ]
    
    member = models.ForeignKey(User, on_delete=models.CASCADE)
    group = models.ForeignKey(ChamaGroup, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=5.0)
    request_date = models.DateTimeField(auto_now_add=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    due_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    risk_score = models.IntegerField(null=True, blank=True)
    ml_decision = models.CharField(max_length=20, blank=True)
    purpose = models.TextField(blank=True)
    
    def __str__(self):
        return f"Loan #{self.id} - {self.member.username} - {self.amount}"
    
    def total_to_pay(self):
        interest = self.amount * (self.interest_rate / 100)
        return self.amount + interest

class Meeting(models.Model):
    group = models.ForeignKey(ChamaGroup, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    date = models.DateTimeField()
    location = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    attendees = models.ManyToManyField(User, related_name='meetings', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.group.name} - {self.title} - {self.date}"
    
    def attendance_count(self):
        return self.attendees.count()

class PasswordReset(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Reset for {self.user.username}"
    
    def is_valid(self):
        return not self.used and self.expires_at > timezone.now()

class UserApproval(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='approval')
    is_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_users')
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {'Approved' if self.is_approved else 'Pending'}"

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('contribution_pending', 'Contribution Pending'),
        ('contribution_approved', 'Contribution Approved'),
        ('contribution_rejected', 'Contribution Rejected'),
        ('loan_approved', 'Loan Approved'),
        ('loan_rejected', 'Loan Rejected'),
        ('member_registered', 'Member Registered'),
        ('group_switch', 'Group Switch Request'),
        ('general', 'General'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES, default='general')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    link = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return f"{self.user.username if self.user else 'System'} - {self.title}"
    
    class Meta:
        ordering = ['-created_at']