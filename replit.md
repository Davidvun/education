# EduVault - E-Learning Platform

## Overview
EduVault is a comprehensive e-learning platform built with Django, designed to serve the education needs in Rwanda. The platform supports three user roles: Students, Tutors, and Admins, each with specific functionalities for managing and delivering educational content.

## Project Information
- **Framework**: Django 5.2.7
- **Database**: SQLite (development), PostgreSQL support available
- **Package Manager**: uv (Python package installer)
- **Payment Integration**: Stripe
- **Styling**: Tailwind CSS (via CDN in development)

## Architecture

### Applications
1. **accounts** - User management and authentication
   - Custom user model with role-based access (Admin, Tutor, Student)
   - Single device login middleware
   - Role-specific dashboards

2. **courses** - Course management
   - Course catalog and enrollment
   - Units, videos, and materials management
   - Progress tracking
   - Tutor course management

3. **quizzes** - Assessment system
   - Quiz creation and management
   - Question bank
   - Attempt tracking and analytics
   - Deadline enforcement

4. **payments** - Stripe integration
   - Course payment processing
   - Payment history
   - Webhook handling

### Key Features
- Role-based access control (Admin, Tutor, Student)
- Course creation and management
- Video and material uploads
- Quiz system with analytics
- Payment processing via Stripe
- Progress tracking
- Student enrollment management

## Configuration

### Development Environment
- **Port**: 5000 (frontend)
- **Host**: 0.0.0.0
- **Database**: SQLite (db.sqlite3)
- **Static Files**: Collected in staticfiles/
- **Media Files**: Stored in media/

### Replit Configuration
The settings.py is pre-configured for Replit with:
- ALLOWED_HOSTS = ['*']
- CSRF_TRUSTED_ORIGINS for Replit domains
- SECURE_PROXY_SSL_HEADER for HTTPS handling

### Environment Variables
Optional Stripe configuration:
- STRIPE_PUBLIC_KEY
- STRIPE_SECRET_KEY
- STRIPE_WEBHOOK_SECRET

## Deployment
- **Type**: Autoscale deployment
- **Server**: Gunicorn WSGI server
- **Command**: `gunicorn --bind=0.0.0.0:5000 --reuse-port elearning.wsgi:application`

## Running Locally
The Django development server is configured to run automatically:
```bash
uv run python manage.py runserver 0.0.0.0:5000
```

## Database Migrations
Migrations are already applied. To run new migrations:
```bash
uv run python manage.py migrate
```

## Static Files
To collect static files:
```bash
uv run python manage.py collectstatic --noinput
```

## Admin Access
To create a superuser for admin access:
```bash
uv run python manage.py createsuperuser
```

## Template Architecture

### Reusable Partials (templates/partials/)
The project uses shared template components to reduce code duplication:

- **_form_card.html** - Form wrapper with consistent styling
- **_form_actions.html** - Cancel/submit button pair
- **_page_header.html** - Page title with optional back link
- **_text_field.html** - Standard text/number input field
- **_textarea_field.html** - Multi-line text input
- **_select_field.html** - Dropdown select field
- **_checkbox_field.html** - Checkbox with label
- **_file_field.html** - File upload field
- **_video_embed.html** - YouTube video embed with proper settings

### Usage Example
```django
{% include 'partials/_page_header.html' with title="Create Course" %}
{% include 'partials/_text_field.html' with label="Title" name="title" required=True %}
{% include 'partials/_form_actions.html' with cancel_url="/admin/courses/" submit_text="Create" %}
```

## Recent Changes (December 5, 2025)
- **Section Management**: Added Section model with support for PCM, PCB, PGM, HEG, MCB, MEC sections
  - Students must select section and year level on first login
  - Courses can be filtered by section and year level
  - Admin interface for managing sections (create, edit, delete, view students by section)
  
- **Chapter Organization**: Added Chapter model for hierarchical course organization
  - Course structure: Course → Chapter → Unit → Materials/Videos
  - Chapters have order and description fields
  - Tutor interface for managing chapters within courses
  
- **Course Coding System**: Added course code field (e.g., MATH001, CHEM002)
  - Codes displayed in course catalog and detail pages
  - Optional field for unique course identification
  
- **Year Level Support**: Added year level field to courses and users
  - Year levels: Senior 4, Senior 5, Senior 6
  - Courses can be restricted to specific year levels
  - Students see only courses for their year level
  
- **Transcript Printing**: Added transcript functionality
  - Students can print their own transcript
  - Tutors and admins can print student transcripts
  - Shows enrolled courses, progress, quiz scores, and enrollment dates

## Recent Changes (December 4, 2025)
- Imported project from GitHub
- Configured for Replit environment
- Set up uv virtual environment (.pythonlibs)
- Created static directory
- Configured Django workflow on port 5000
- Set up deployment configuration with Gunicorn
- Added .gitignore for Python/Django projects
- Created reusable template partials to reduce duplicate code
- Refactored tutor and admin forms to use shared components
- Improved YouTube video embed settings for better playback
