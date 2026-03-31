from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.http import JsonResponse
import random
from functools import wraps
from .models import UserProfile

def forgot_password_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        otp = request.POST.get('otp')
        new_pass = request.POST.get('new_password')
        confirm_pass = request.POST.get('confirm_password')

        # OTP Verification
        session_otp = request.session.get('reset_otp')
        session_email = request.session.get('reset_email')

        if not session_otp or str(otp) != str(session_otp) or username != session_email:
            messages.error(request, "Invalid or expired OTP. Please try again.")
        elif new_pass != confirm_pass:
            messages.error(request, "Passwords do not match.")
        else:
            try:
                user = User.objects.get(username=username)
                user.set_password(new_pass)
                user.save()
                # Clear session after success
                del request.session['reset_otp']
                del request.session['reset_email']
                messages.success(request, "Password updated successfully! You can now login.")
                return redirect('login')
            except User.DoesNotExist:
                messages.error(request, "User not found.")
    
    return render(request, 'registration/forgot_password.html')

def send_otp_view(request):
    if request.method == 'POST':
        import json
        data = json.loads(request.body)
        email = data.get('email')
        
        if not email:
            return JsonResponse({'success': False, 'message': 'Email is required.'}, status=400)
        
        try:
            user = User.objects.get(username=email) # Assuming username is email
            otp = random.randint(100000, 999999)
            
            # Store in session
            request.session['reset_otp'] = otp
            request.session['reset_email'] = email
            print("111111111111",otp)
            
            # Send Email
            subject = 'Your Nexa Reset OTP'
            message = f'Your 6-digit verification code is: {otp}. It will expire once used.'
            send_mail(subject, message, 'noreply@nexa.com', [email])
            
            return JsonResponse({'success': True, 'message': 'OTP sent to your email.'})
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'This email is not registered.'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
    
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)

def verify_otp_ajax(request):
    if request.method == 'POST':
        import json
        data = json.loads(request.body)
        otp = data.get('otp')
        
        session_otp = request.session.get('reset_otp')
        
        if session_otp and str(otp) == str(session_otp):
            return JsonResponse({'success': True, 'message': 'OTP Matched'})
        else:
            return JsonResponse({'success': False, 'message': 'OTP Not Matched'})
            
    return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)

def signup_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        confirm_email = request.POST.get('confirm_email', '').strip().lower()
        password = request.POST.get('password1')
        confirm_pass = request.POST.get('password2')
        username = email

        if password != confirm_pass:
            messages.error(request, "Passwords do not match.")
        elif email != confirm_email:
            messages.error(request, "Emails do not match.")
        else:
            if User.objects.filter(username=username).exists():
                messages.error(request, "A user with this email already exists.")
            else:
                User.objects.create_user(username=username, email=email, password=password)
                messages.success(request, f"Identity initialized! Please log in.")
                return redirect('login')
    
    return render(request, 'registration/signup.html', {'data': request.POST})

def custom_login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            # Ensure profile exists BEFORE login/update_last_login triggers signals
            UserProfile.objects.get_or_create(user=user)
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, 'registration/login.html')

def subscription_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
            
        # Safer profile access: create if missing for existing users
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        
        if not profile.is_premium:
            messages.info(request, "Premium feature! Please choose asubscription plan to access.")
            return redirect('subscription_plans')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

@login_required
def home_view(request):
    return render(request, 'home.html')

def subscription_plans_view(request):
    if request.method == 'POST':
        plan = request.POST.get('plan')
        profile = request.user.profile
        
        from django.utils import timezone
        from datetime import timedelta
        
        profile.subscription_type = plan
        profile.subscription_active = True
        profile.subscription_start = timezone.now()
        
        if plan == 'MONTHLY':
            profile.subscription_expiry = profile.subscription_start + timedelta(days=30)
        elif plan == 'YEARLY':
            profile.subscription_expiry = profile.subscription_start + timedelta(days=365)
            
        profile.save()
        messages.success(request, f"Welcome to Nexa Premium! {plan} plan activated.")
        return redirect('home')
        
    return render(request, 'subscription_plans.html')

@subscription_required
def health_view(request):
    return render(request, 'health.html')

@subscription_required
def finance_view(request):
    return render(request, 'finance.html')

@subscription_required
def career_view(request):
    return render(request, 'career.html')

@subscription_required
def life_timeline_view(request):
    return render(request, 'life_timeline.html')

@subscription_required
def team_view(request):
    return render(request, 'team.html')
