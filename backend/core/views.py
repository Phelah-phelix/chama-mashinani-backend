from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.db.models import Sum, Count, Q
from datetime import date, timedelta
from django.utils import timezone
from .models import ChamaGroup, MemberProfile, Contribution, Loan, Meeting, PasswordReset, UserApproval
from ..ml_engine.risk_predictor import predictor

# ============ HOME PAGE ============

def index(request):
    """Serve the homepage"""
    return render(request, 'index.html')

# ============ DASHBOARD & STATS ENDPOINTS ============

@api_view(['GET'])
def dashboard_stats(request):
    """Get main dashboard statistics"""
    total_members = MemberProfile.objects.count()
    total_groups = ChamaGroup.objects.count()
    total_contributions = Contribution.objects.filter(status='paid').count()
    total_contributions_amount = Contribution.objects.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
    total_loans = Loan.objects.count()
    pending_loans = Loan.objects.filter(status='pending').count()
    approved_loans = Loan.objects.filter(status='approved').count()
    total_loans_amount = Loan.objects.filter(status='approved').aggregate(Sum('amount'))['amount__sum'] or 0
    
    return Response({
        'total_members': total_members,
        'total_groups': total_groups,
        'total_contributions': total_contributions,
        'total_contributions_amount': str(total_contributions_amount),
        'total_loans': total_loans,
        'pending_loans': pending_loans,
        'approved_loans': approved_loans,
        'total_loans_amount': str(total_loans_amount),
        'success': True
    })

@api_view(['GET'])
def pending_payments_count(request):
    """Get count of pending payments"""
    pending_count = Contribution.objects.filter(status='pending').count()
    late_count = Contribution.objects.filter(status='late').count()
    
    return Response({
        'pending_count': pending_count,
        'late_count': late_count,
        'total_due': pending_count + late_count,
        'success': True
    })

@api_view(['GET'])
def pending_resets_count(request):
    """Get count of pending loan resets/repayments"""
    pending_repayments = Loan.objects.filter(status='approved').count()
    overdue_loans = Loan.objects.filter(
        status='approved', 
        due_date__lt=date.today()
    ).count()
    
    return Response({
        'pending_repayments': pending_repayments,
        'overdue_loans': overdue_loans,
        'success': True
    })

# ============ AUTHENTICATION ENDPOINTS ============

@api_view(['POST'])
def register(request):
    data = request.data
    
    # Check if user exists
    if User.objects.filter(username=data['username']).exists():
        return Response({'error': 'Username already exists', 'success': False}, status=400)
    
    if User.objects.filter(email=data['email']).exists():
        return Response({'error': 'Email already registered', 'success': False}, status=400)
    
    # Create user (inactive until admin approves)
    user = User.objects.create_user(
        username=data['username'],
        email=data['email'],
        password=data['password'],
        first_name=data.get('first_name', ''),
        last_name=data.get('last_name', ''),
        is_active=False
    )
    
    # Create member profile
    MemberProfile.objects.create(
        user=user,
        phone_number=data.get('phone_number', ''),
        id_number=data.get('id_number', '')
    )
    
    # Add user to selected group if specified
    group_id = data.get('group_id')
    group_name = None
    if group_id:
        try:
            group = ChamaGroup.objects.get(id=group_id)
            group.members.add(user)
            group.save()
            group_name = group.name
        except ChamaGroup.DoesNotExist:
            pass
    
    # Create approval record
    UserApproval.objects.create(user=user, is_approved=False)
    
    return Response({
        'message': f'Registration successful! You will be added to {group_name if group_name else "a Chama"} after admin approval.',
        'user_id': user.id,
        'success': True
    })

@api_view(['POST'])
def login(request):
    data = request.data
    username = data.get('username')
    password = data.get('password')
    
    try:
        user = User.objects.get(username=username)
        
        if not user.is_active:
            return Response({
                'error': 'Account pending admin approval. Please wait.',
                'success': False
            }, status=401)
        
        if user.check_password(password):
            return Response({
                'message': 'Login successful',
                'success': True,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser
                }
            })
        else:
            return Response({'error': 'Invalid password', 'success': False}, status=401)
            
    except User.DoesNotExist:
        return Response({'error': 'User not found', 'success': False}, status=404)

@api_view(['POST'])
def forgot_password(request):
    data = request.data
    email = data.get('email')
    
    try:
        user = User.objects.get(email=email)
        import secrets
        import string
        token = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(50))
        expires_at = timezone.now() + timezone.timedelta(hours=24)
        
        PasswordReset.objects.filter(user=user).delete()
        PasswordReset.objects.create(
            user=user,
            token=token,
            expires_at=expires_at
        )
        
        return Response({
            'message': 'Password reset token generated',
            'reset_token': token,
            'success': True
        })
        
    except User.DoesNotExist:
        return Response({'error': 'Email not found', 'success': False}, status=404)

@api_view(['POST'])
def reset_password(request):
    data = request.data
    token = data.get('token')
    new_password = data.get('new_password')
    
    try:
        reset = PasswordReset.objects.get(token=token, used=False)
        
        if reset.expires_at < timezone.now():
            return Response({'error': 'Token has expired', 'success': False}, status=400)
        
        reset.user.password = make_password(new_password)
        reset.user.save()
        reset.used = True
        reset.save()
        
        return Response({'message': 'Password reset successful', 'success': True})
        
    except PasswordReset.DoesNotExist:
        return Response({'error': 'Invalid token', 'success': False}, status=404)

@api_view(['GET'])
def pending_approvals(request):
    if not request.user.is_staff:
        return Response({'error': 'Admin access required', 'success': False}, status=403)
    
    pending_users = UserApproval.objects.filter(is_approved=False)
    data = []
    for pending in pending_users:
        profile = None
        if hasattr(pending.user, 'memberprofile'):
            profile = pending.user.memberprofile
        data.append({
            'id': pending.user.id,
            'username': pending.user.username,
            'email': pending.user.email,
            'first_name': pending.user.first_name,
            'last_name': pending.user.last_name,
            'registered_date': pending.user.date_joined,
            'profile': {
                'phone': profile.phone_number if profile else '',
                'id_number': profile.id_number if profile else ''
            } if profile else {}
        })
    
    return Response({'pending_users': data, 'success': True})

@api_view(['POST'])
def approve_user(request, user_id):
    if not request.user.is_staff:
        return Response({'error': 'Admin access required', 'success': False}, status=403)
    
    try:
        approval = UserApproval.objects.get(user_id=user_id)
        approval.is_approved = True
        approval.approved_by = request.user
        approval.approved_at = timezone.now()
        approval.save()
        
        user = approval.user
        user.is_active = True
        user.save()
        
        return Response({'message': 'User approved successfully', 'success': True})
        
    except UserApproval.DoesNotExist:
        return Response({'error': 'User not found', 'success': False}, status=404)

@api_view(['POST'])
def reject_user(request, user_id):
    if not request.user.is_staff:
        return Response({'error': 'Admin access required', 'success': False}, status=403)
    
    try:
        approval = UserApproval.objects.get(user_id=user_id)
        reason = request.data.get('reason', 'No reason provided')
        approval.rejection_reason = reason
        approval.save()
        
        user = approval.user
        user.delete()
        
        return Response({'message': 'User rejected and removed', 'success': True})
        
    except UserApproval.DoesNotExist:
        return Response({'error': 'User not found', 'success': False}, status=404)

# ============ GROUP ENDPOINTS ============

@api_view(['GET', 'POST'])
def groups_list(request):
    if request.method == 'GET':
        groups = ChamaGroup.objects.all()
        data = []
        for g in groups:
            data.append({
                'id': g.id,
                'name': g.name,
                'description': g.description,
                'contribution_amount': str(g.contribution_amount),
                'cycle_days': g.cycle_days,
                'created_at': g.created_at,
                'members_count': g.members.count(),
                'admin': g.admin.username
            })
        return Response({'groups': data, 'success': True})
    
    elif request.method == 'POST':
        data = request.data
        try:
            admin = User.objects.get(id=data.get('admin_id', 1))
            group = ChamaGroup.objects.create(
                name=data['name'],
                description=data.get('description', ''),
                contribution_amount=data['contribution_amount'],
                cycle_days=data.get('cycle_days', 30),
                admin=admin
            )
            return Response({'id': group.id, 'message': 'Group created successfully', 'success': True})
        except Exception as e:
            return Response({'error': str(e), 'success': False}, status=400)

@api_view(['GET', 'PUT', 'DELETE'])
def group_detail(request, group_id):
    try:
        group = ChamaGroup.objects.get(id=group_id)
    except ChamaGroup.DoesNotExist:
        return Response({'error': 'Group not found', 'success': False}, status=404)
    
    if request.method == 'GET':
        data = {
            'id': group.id,
            'name': group.name,
            'description': group.description,
            'contribution_amount': str(group.contribution_amount),
            'cycle_days': group.cycle_days,
            'created_at': group.created_at,
            'members_count': group.members.count(),
            'members': [{'id': m.id, 'username': m.username} for m in group.members.all()]
        }
        return Response(data)
    
    elif request.method == 'PUT':
        group.name = request.data.get('name', group.name)
        group.description = request.data.get('description', group.description)
        group.contribution_amount = request.data.get('contribution_amount', group.contribution_amount)
        group.save()
        return Response({'message': 'Group updated', 'success': True})
    
    elif request.method == 'DELETE':
        group.delete()
        return Response({'message': 'Group deleted', 'success': True})

# ============ MEMBER ENDPOINTS ============

@api_view(['GET', 'POST'])
def members_list(request):
    if request.method == 'GET':
        members = MemberProfile.objects.all()
        data = []
        for m in members:
            data.append({
                'id': m.id,
                'username': m.user.username,
                'full_name': m.user.get_full_name(),
                'first_name': m.user.first_name,
                'last_name': m.user.last_name,
                'email': m.user.email,
                'phone': m.phone_number,
                'id_number': m.id_number,
                'joined_date': m.joined_date
            })
        return Response({'members': data, 'success': True})
    
    elif request.method == 'POST':
        data = request.data
        try:
            user = User.objects.create_user(
                username=data['username'],
                password=data['password'],
                email=data.get('email', ''),
                first_name=data.get('first_name', ''),
                last_name=data.get('last_name', '')
            )
            profile = MemberProfile.objects.create(
                user=user,
                phone_number=data['phone_number'],
                id_number=data['id_number']
            )
            return Response({'id': profile.id, 'message': 'Member created successfully', 'success': True})
        except Exception as e:
            return Response({'error': str(e), 'success': False}, status=400)

@api_view(['GET'])
def member_detail(request, member_id):
    try:
        member = MemberProfile.objects.get(id=member_id)
    except MemberProfile.DoesNotExist:
        return Response({'error': 'Member not found', 'success': False}, status=404)
    
    data = {
        'id': member.id,
        'username': member.user.username,
        'full_name': f"{member.user.first_name} {member.user.last_name}",
        'email': member.user.email,
        'phone': member.phone_number,
        'id_number': member.id_number,
        'joined_date': member.joined_date
    }
    return Response(data)

@api_view(['GET'])
def member_details_for_prediction(request, member_id):
    """Get member details for AI prediction"""
    try:
        member = MemberProfile.objects.get(id=member_id)
        
        # Get member's contribution statistics
        contributions = Contribution.objects.filter(member=member.user)
        total_contributions = contributions.count()
        paid_contributions = contributions.filter(status='paid').count()
        late_payments = contributions.filter(status='late').count()
        
        # Get loan history
        loans = Loan.objects.filter(member=member.user)
        previous_loans = loans.count()
        
        # Calculate months active
        from datetime import datetime
        joined_date = member.joined_date
        today = datetime.now().date()
        months_active = (today.year - joined_date.year) * 12 + (today.month - joined_date.month)
        if months_active < 1:
            months_active = 1
        
        # Determine contribution history rating
        if total_contributions > 0:
            payment_rate = paid_contributions / total_contributions
            if payment_rate >= 0.9:
                history_rating = 'good'
            elif payment_rate >= 0.7:
                history_rating = 'average'
            else:
                history_rating = 'poor'
        else:
            history_rating = 'average'
        
        data = {
            'id': member.id,
            'name': f"{member.user.first_name} {member.user.last_name}".strip() or member.user.username,
            'username': member.user.username,
            'phone': member.phone_number,
            'months_active': months_active,
            'previous_loans': previous_loans,
            'late_payments_count': late_payments,
            'contribution_history': history_rating,
            'payment_rate': round(payment_rate * 100, 1) if total_contributions > 0 else 0,
            'total_contributions': total_contributions,
            'joined_date': member.joined_date
        }
        
        return Response({'member': data, 'success': True})
        
    except MemberProfile.DoesNotExist:
        return Response({'error': 'Member not found', 'success': False}, status=404)

# ============ CONTRIBUTION ENDPOINTS ============

@api_view(['GET', 'POST'])
def contributions_list(request):
    if request.method == 'GET':
        contributions = Contribution.objects.all().order_by('-due_date')
        data = []
        for c in contributions:
            data.append({
                'id': c.id,
                'member_name': c.member.username,
                'group_name': c.group.name,
                'amount': str(c.amount),
                'due_date': c.due_date,
                'paid_date': c.paid_date,
                'status': c.status,
                'fine_amount': str(c.fine_amount)
            })
        return Response({'contributions': data, 'success': True})
    
    elif request.method == 'POST':
        data = request.data
        try:
            member = User.objects.get(id=data['member_id'])
            group = ChamaGroup.objects.get(id=data['group_id'])
            contribution = Contribution.objects.create(
                member=member,
                group=group,
                amount=data['amount'],
                due_date=data.get('due_date', date.today() + timedelta(days=30)),
                paid_date=data.get('paid_date', date.today()) if data.get('status') == 'paid' else None,
                status=data.get('status', 'pending'),
                reference_number=data.get('reference_number', '')
            )
            return Response({'id': contribution.id, 'message': 'Contribution recorded', 'success': True})
        except Exception as e:
            return Response({'error': str(e), 'success': False}, status=400)

# ============ LOAN ENDPOINTS ============

@api_view(['GET', 'POST'])
def loans_list(request):
    if request.method == 'GET':
        loans = Loan.objects.all().order_by('-request_date')
        data = []
        for l in loans:
            data.append({
                'id': l.id,
                'member_name': l.member.username,
                'group_name': l.group.name,
                'amount': str(l.amount),
                'interest_rate': str(l.interest_rate),
                'request_date': l.request_date,
                'due_date': l.due_date,
                'status': l.status,
                'risk_score': l.risk_score,
                'ml_decision': l.ml_decision
            })
        return Response({'loans': data, 'success': True})
    
    elif request.method == 'POST':
        data = request.data
        try:
            member = User.objects.get(id=data['member_id'])
            group = ChamaGroup.objects.get(id=data['group_id'])
            
            contribution_history = data.get('contribution_history', 'average')
            features = {
                'contribution_history': contribution_history,
                'months_active': data.get('months_active', 6),
                'previous_loans': data.get('previous_loans', 0),
                'late_payments_count': data.get('late_payments', 0),
                'loan_amount': float(data['amount']),
                'monthly_income': float(data.get('monthly_income', 50000)),
                'group_size': group.members.count(),
            }
            ml_result = predictor.predict_risk(features)
            
            loan = Loan.objects.create(
                member=member,
                group=group,
                amount=data['amount'],
                interest_rate=data.get('interest_rate', 5.0),
                due_date=data.get('due_date', date.today() + timedelta(days=90)),
                purpose=data.get('purpose', ''),
                risk_score=ml_result['risk_score'],
                ml_decision=ml_result['risk_level']
            )
            return Response({
                'id': loan.id, 
                'message': 'Loan application submitted', 
                'ml_prediction': ml_result,
                'success': True
            })
        except Exception as e:
            return Response({'error': str(e), 'success': False}, status=400)

@api_view(['PUT'])
def approve_loan(request, loan_id):
    try:
        loan = Loan.objects.get(id=loan_id)
        loan.status = 'approved'
        loan.approval_date = date.today()
        loan.save()
        return Response({'message': 'Loan approved', 'success': True})
    except Loan.DoesNotExist:
        return Response({'error': 'Loan not found', 'success': False}, status=404)

# ============ ML PREDICTION ENDPOINT ============

@api_view(['POST'])
def predict_loan_risk(request):
    data = request.data
    features = {
        'contribution_history': data.get('contribution_history', 'average'),
        'months_active': int(data.get('months_active', 6)),
        'previous_loans': int(data.get('previous_loans', 0)),
        'late_payments_count': int(data.get('late_payments', 0)),
        'loan_amount': float(data.get('loan_amount', 10000)),
        'monthly_income': float(data.get('monthly_income', 50000)),
        'group_size': int(data.get('group_size', 10)),
    }
    result = predictor.predict_risk(features)
    return Response({**result, 'success': True})

# ============ HOME ENDPOINT ============

@api_view(['GET'])
def home(request):
    return Response({
        'message': 'Welcome to Chama Mashinani API',
        'version': '1.0.0',
        'endpoints': [
            '/api/dashboard/',
            '/api/pending-payments-count/',
            '/api/pending-resets-count/',
            '/api/groups/',
            '/api/members/',
            '/api/contributions/',
            '/api/loans/',
            '/api/predict-risk/',
        ]
    })