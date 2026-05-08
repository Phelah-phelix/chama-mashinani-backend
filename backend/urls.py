from django.contrib import admin
from django.urls import path
from backend.core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('api/', views.home, name='home'),
    
    # Auth endpoints
    path('api/register/', views.register, name='register'),
    path('api/login/', views.login, name='login'),  # Make sure this exists
    path('api/forgot-password/', views.forgot_password, name='forgot_password'),
    path('api/reset-password/', views.reset_password, name='reset_password'),
    path('api/pending-approvals/', views.pending_approvals, name='pending_approvals'),
    path('api/approve-user/<int:user_id>/', views.approve_user, name='approve_user'),
    path('api/reject-user/<int:user_id>/', views.reject_user, name='reject_user'),
    
    # Main API endpoints
    path('api/dashboard/', views.dashboard_stats, name='dashboard'),
    path('api/dashboard-stats/', views.dashboard_stats, name='dashboard_stats_alias'),
    path('api/pending-payments-count/', views.pending_payments_count, name='pending_payments'),
    path('api/pending-resets-count/', views.pending_resets_count, name='pending_resets'),
    path('api/groups/', views.groups_list, name='groups'),
    path('api/groups/<int:group_id>/', views.group_detail, name='group_detail'),
    path('api/members/', views.members_list, name='members'),
    path('api/members/<int:member_id>/', views.member_detail, name='member_detail'),
    path('api/contributions/', views.contributions_list, name='contributions'),
    path('api/loans/', views.loans_list, name='loans'),
    path('api/loans/<int:loan_id>/approve/', views.approve_loan, name='approve_loan'),
    path('api/predict-risk/', views.predict_loan_risk, name='predict_risk'),
    path('api/member-prediction/<int:member_id>/', views.member_details_for_prediction, name='member_prediction'),
]