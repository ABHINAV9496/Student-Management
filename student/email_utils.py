from django.core.mail import send_mail
from django.conf import settings


def send_welcome_email(user):
    """Send welcome email to newly registered student."""
    try:
        subject = '🎓 Welcome to StudentMgmt Portal!'
        message = f"""
Hi {user.first_name} {user.last_name},

Welcome to the Student Management Portal!
Your account has been created successfully.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
YOUR LOGIN DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Email:          {user.email}
Reg Number:     {user.std_reg_no}
Department:     {user.std_dept}
Year:           {user.std_year_of_admission}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
NEXT STEPS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Login at → http://127.0.0.1:8000/login/
2. Browse and purchase courses
3. Track your approvals on dashboard
4. Complete your profile

If you have any questions, contact your principal.

Regards,
StudentMgmt Team
        """
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Welcome email error: {e}")
        return False


def send_principal_notification(user):
    """Notify principal when a new student registers."""
    try:
        subject = '🔔 New Student Registration - Action Required'
        message = f"""
Hello Principal,

A new student has registered on the portal.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STUDENT DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Name:           {user.first_name} {user.last_name}
Email:          {user.email}
Reg Number:     {user.std_reg_no}
Department:     {user.std_dept}
Phone:          {user.std_phone_no or 'Not provided'}
Year:           {user.std_year_of_admission}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
You can view all students at:
http://127.0.0.1:8000/principal/students/

Regards,
StudentMgmt System
        """
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.PRINCIPAL_EMAIL],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Principal notification error: {e}")
        return False


def send_approval_email(purchase):
    """Notify student when course is approved."""
    try:
        subject = '✅ Course Approved!'
        message = f"""
Hi {purchase.student.first_name},

Great news! Your course request has been approved.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
COURSE DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Course Name:    {purchase.course.course_name}
Course Code:    {purchase.course.course_code or 'N/A'}
Department:     {purchase.course.department or 'N/A'}
Price:          ₹{purchase.course.price}
Status:         APPROVED ✅

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
View your dashboard:
http://127.0.0.1:8000/dashboard/

Regards,
StudentMgmt Team
        """
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[purchase.student.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Approval email error: {e}")
        return False


def send_rejection_email(purchase):
    """Notify student when course is rejected."""
    try:
        subject = '❌ Course Request Update'
        message = f"""
Hi {purchase.student.first_name},

Your course request has been reviewed by the principal.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
COURSE DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Course Name:    {purchase.course.course_name}
Course Code:    {purchase.course.course_code or 'N/A'}
Price:          ₹{purchase.course.price}
Status:         REJECTED ❌

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
You can browse other courses at:
http://127.0.0.1:8000/purchase-courses/

For more information, please contact your principal.

Regards,
StudentMgmt Team
        """
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[purchase.student.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Rejection email error: {e}")
        return False