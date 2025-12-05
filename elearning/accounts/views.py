from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import HttpResponse
from django.template.loader import render_to_string
from .models import User

@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_suspended:
                messages.error(request, 'Your account has been suspended.')
                return render(request, 'accounts/login.html')
            
            login(request, user)
            
            if user.is_admin():
                return redirect('admin_dashboard')
            elif user.is_tutor():
                return redirect('tutor_dashboard')
            else:
                if user.needs_profile_setup():
                    return redirect('select_section')
                return redirect('student_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html')

@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        role = request.POST.get('role', 'student')
        
        if role not in ['student', 'tutor']:
            messages.error(request, 'Invalid role selected.')
            return render(request, 'accounts/register.html')
        
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'accounts/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'accounts/register.html')
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role
        )
        
        messages.success(request, 'Account created successfully! Please login.')
        return redirect('login')
    
    return render(request, 'accounts/register.html')

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')

def home_view(request):
    return render(request, 'home.html')

from .decorators import admin_required, tutor_required, student_required

@admin_required
def admin_dashboard(request):
    from elearning.courses.models import Course, CourseEnrollment
    from elearning.payments.models import Purchase
    from django.db.models import Sum
    
    total_users = User.objects.count()
    total_tutors = User.objects.filter(role='tutor').count()
    total_students = User.objects.filter(role='student').count()
    total_courses = Course.objects.count()
    total_enrollments = CourseEnrollment.objects.count()
    
    total_revenue = Purchase.objects.filter(status='completed').aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    recent_users = User.objects.order_by('-date_joined')[:5]
    recent_courses = Course.objects.order_by('-created_at')[:5]
    recent_purchases = Purchase.objects.filter(status='completed').select_related(
        'student', 'course'
    ).order_by('-completed_at')[:10]
    
    return render(request, 'dashboards/admin.html', {
        'total_users': total_users,
        'total_tutors': total_tutors,
        'total_students': total_students,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'total_revenue': total_revenue,
        'recent_users': recent_users,
        'recent_courses': recent_courses,
        'recent_purchases': recent_purchases
    })

@tutor_required
def tutor_dashboard(request):
    from elearning.courses.models import Course, CourseEnrollment
    from elearning.quizzes.models import QuizAttempt
    
    my_courses = Course.objects.filter(tutor=request.user)
    total_students = CourseEnrollment.objects.filter(
        course__in=my_courses
    ).count()
    
    recent_enrollments = CourseEnrollment.objects.filter(
        course__in=my_courses
    ).select_related('student', 'course').order_by('-enrolled_at')[:10]
    
    recent_quiz_attempts = QuizAttempt.objects.filter(
        quiz__video__unit__course__in=my_courses
    ).select_related('student', 'quiz').order_by('-completed_at')[:10]
    
    return render(request, 'dashboards/tutor.html', {
        'my_courses': my_courses,
        'total_courses': my_courses.count(),
        'total_students': total_students,
        'recent_enrollments': recent_enrollments,
        'recent_quiz_attempts': recent_quiz_attempts
    })

@student_required
def student_dashboard(request):
    from elearning.courses.models import CourseEnrollment, Course
    
    enrollments = CourseEnrollment.objects.filter(
        student=request.user,
        is_active=True
    ).select_related('course')[:5]
    
    available_courses = Course.objects.filter(
        is_published=True,
        is_approved=True
    ).exclude(
        id__in=enrollments.values_list('course_id', flat=True)
    )[:6]
    
    return render(request, 'dashboards/student.html', {
        'enrollments': enrollments,
        'available_courses': available_courses
    })


@admin_required
def admin_manage_users(request):
    users = User.objects.all().order_by('-date_joined')
    tutors = users.filter(role='tutor')
    students = users.filter(role='student')
    admins = users.filter(role='admin')
    
    return render(request, 'accounts/admin_manage_users.html', {
        'users': users,
        'tutors': tutors,
        'students': students,
        'admins': admins
    })


@admin_required
def admin_create_tutor(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'accounts/admin_create_tutor.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'accounts/admin_create_tutor.html')
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role='tutor',
            first_name=first_name,
            last_name=last_name
        )
        
        messages.success(request, f'Tutor "{user.username}" created successfully!')
        return redirect('admin_manage_users')
    
    return render(request, 'accounts/admin_create_tutor.html')


@admin_required
def admin_edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.email = request.POST.get('email')
        user.is_suspended = request.POST.get('is_suspended') == 'on'
        user.is_active = request.POST.get('is_active') == 'on'
        user.save()
        
        messages.success(request, f'User "{user.username}" updated successfully!')
        return redirect('admin_manage_users')
    
    return render(request, 'accounts/admin_edit_user.html', {'user_obj': user})


@admin_required
def admin_delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    if user.id == request.user.id:
        messages.error(request, 'You cannot delete your own account.')
        return redirect('admin_manage_users')
    
    username = user.username
    user.delete()
    messages.success(request, f'User "{username}" deleted successfully!')
    return redirect('admin_manage_users')


from .decorators import student_required as student_only
from elearning.courses.models import Section

@login_required
def select_section(request):
    if not request.user.is_student():
        return redirect('home')
    
    sections = Section.objects.filter(is_active=True)
    
    if request.method == 'POST':
        section_id = request.POST.get('section')
        year_level = request.POST.get('year_level')
        
        if not section_id or not year_level:
            messages.error(request, 'Please select both a section and year level.')
            return render(request, 'accounts/select_section.html', {'sections': sections})
        
        section = get_object_or_404(Section, id=section_id)
        request.user.section = section
        request.user.year_level = year_level
        request.user.profile_completed = True
        request.user.save()
        
        messages.success(request, f'You have been enrolled in {section.code} - {section.full_name} for {request.user.get_year_level_display()}!')
        return redirect('student_dashboard')
    
    return render(request, 'accounts/select_section.html', {
        'sections': sections,
        'year_choices': User.YEAR_CHOICES
    })


@admin_required
def admin_manage_sections(request):
    sections = Section.objects.all()
    return render(request, 'accounts/admin_manage_sections.html', {'sections': sections})


@admin_required
def admin_create_section(request):
    if request.method == 'POST':
        code = request.POST.get('code', '').upper()
        name = request.POST.get('name')
        full_name = request.POST.get('full_name')
        description = request.POST.get('description', '')
        
        if Section.objects.filter(code=code).exists():
            messages.error(request, f'Section with code "{code}" already exists.')
            return render(request, 'accounts/admin_create_section.html')
        
        Section.objects.create(
            code=code,
            name=name,
            full_name=full_name,
            description=description
        )
        messages.success(request, f'Section "{code}" created successfully!')
        return redirect('admin_manage_sections')
    
    return render(request, 'accounts/admin_create_section.html')


@admin_required
def admin_edit_section(request, section_id):
    section = get_object_or_404(Section, id=section_id)
    
    if request.method == 'POST':
        section.code = request.POST.get('code', '').upper()
        section.name = request.POST.get('name')
        section.full_name = request.POST.get('full_name')
        section.description = request.POST.get('description', '')
        section.is_active = request.POST.get('is_active') == 'on'
        section.save()
        
        messages.success(request, f'Section "{section.code}" updated successfully!')
        return redirect('admin_manage_sections')
    
    return render(request, 'accounts/admin_edit_section.html', {'section': section})


@admin_required
@require_http_methods(["POST"])
def admin_delete_section(request, section_id):
    section = get_object_or_404(Section, id=section_id)
    code = section.code
    
    students_count = User.objects.filter(section=section).count()
    if students_count > 0:
        messages.error(request, f'Cannot delete section "{code}" - {students_count} student(s) are assigned to this section. Reassign them first.')
        return redirect('admin_manage_sections')
    
    from elearning.courses.models import Course
    courses_count = Course.objects.filter(sections=section).count()
    if courses_count > 0:
        messages.error(request, f'Cannot delete section "{code}" - {courses_count} course(s) use this section. Remove section from courses first.')
        return redirect('admin_manage_sections')
    
    section.delete()
    messages.success(request, f'Section "{code}" deleted successfully!')
    return redirect('admin_manage_sections')


@admin_required
def admin_students_by_section(request):
    sections = Section.objects.filter(is_active=True)
    selected_section_id = request.GET.get('section')
    selected_year = request.GET.get('year')
    
    students = User.objects.filter(role='student')
    
    if selected_section_id:
        students = students.filter(section_id=selected_section_id)
    
    if selected_year:
        students = students.filter(year_level=selected_year)
    
    students = students.select_related('section').order_by('section', 'year_level', 'last_name', 'first_name')
    
    return render(request, 'accounts/admin_students_by_section.html', {
        'sections': sections,
        'students': students,
        'selected_section': selected_section_id,
        'selected_year': selected_year,
        'year_choices': User.YEAR_CHOICES
    })


@login_required
def print_transcript(request, student_id=None):
    from elearning.courses.models import CourseEnrollment, Course
    from elearning.quizzes.models import QuizAttempt
    from django.db.models import Avg, Sum
    
    if student_id:
        if not request.user.is_admin() and not request.user.is_tutor():
            messages.error(request, 'You do not have permission to view this transcript.')
            return redirect('home')
        student = get_object_or_404(User, id=student_id, role='student')
    else:
        if not request.user.is_student():
            messages.error(request, 'Only students can view their own transcript.')
            return redirect('home')
        student = request.user
    
    enrollments = CourseEnrollment.objects.filter(
        student=student,
        is_active=True
    ).select_related('course', 'course__category')
    
    transcript_data = []
    for enrollment in enrollments:
        course = enrollment.course
        quiz_attempts = QuizAttempt.objects.filter(
            student=student,
            quiz__video__unit__course=course,
            is_passed=True
        ).order_by('-completed_at')
        
        unit_quiz_attempts = QuizAttempt.objects.filter(
            student=student,
            quiz__unit__course=course,
            is_passed=True
        ).order_by('-completed_at')
        
        all_attempts = list(quiz_attempts) + list(unit_quiz_attempts)
        
        avg_score = 0
        if all_attempts:
            avg_score = sum(a.percentage for a in all_attempts) / len(all_attempts)
        
        transcript_data.append({
            'course': course,
            'enrollment': enrollment,
            'quiz_count': len(all_attempts),
            'avg_score': avg_score,
            'progress': enrollment.progress
        })
    
    context = {
        'student': student,
        'transcript_data': transcript_data,
        'print_mode': request.GET.get('print', False)
    }
    
    return render(request, 'accounts/transcript.html', context)


