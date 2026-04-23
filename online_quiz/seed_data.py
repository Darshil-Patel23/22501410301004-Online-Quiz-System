"""
seed_data.py — Run after migrations to populate demo data.
Usage: python manage.py shell < seed_data.py
       OR: python seed_data.py (if run standalone)
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'online_quiz.settings')

# Add project root to path if running standalone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User
from quiz_app.models import Profile, Quiz, Question, Result, Answer

print("🌱 Seeding demo data...")

# ── ADMIN USER ──
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser(
        username='admin',
        email='admin23@gmail.com',
        password='admin123',
        first_name='Admin',
        last_name='Teacher'
    )
    Profile.objects.create(user=admin, role='admin')
    print("  ✅ Created admin user (username: admin / password: admin123)")
else:
    admin = User.objects.get(username='admin')
    print("  ⚠️  Admin user already exists")

# ── STUDENT USER ──
if not User.objects.filter(username='student1').exists():
    student = User.objects.create_user(
        username='student1',
        email='darshil@2312gmail.com',
        password='darshil123',
        first_name='Darshil',
        last_name='Patel'
    )
    Profile.objects.create(user=student, role='student')
    print("  ✅ Created student user (username: student1 / password: student123)")
else:
    student = User.objects.get(username='student1')
    print("  ⚠️  Student user already exists")

# ── QUIZ 1: Python Basics ──
if not Quiz.objects.filter(title='Python Basics').exists():
    q1 = Quiz.objects.create(
        title='Python Basics',
        description='Test your fundamental Python programming knowledge with this beginner-friendly quiz.',
        created_by=admin,
        total_marks=10,
        time_limit=15,
        is_published=True,
        category='Programming',
        pass_percentage=40,
        negative_marking=False,
    )

    questions_data = [
        {
            'question_text': 'What is the correct file extension for Python files?',
            'option1': '.py', 'option2': '.python', 'option3': '.pt', 'option4': '.pyt',
            'correct_option': '1',
            'explanation': 'Python files use the .py extension.',
            'marks': 2, 'order': 1
        },
        {
            'question_text': 'Which keyword is used to define a function in Python?',
            'option1': 'function', 'option2': 'func', 'option3': 'def', 'option4': 'define',
            'correct_option': '3',
            'explanation': 'The "def" keyword is used to define functions in Python.',
            'marks': 2, 'order': 2
        },
        {
            'question_text': 'What is the output of print(type([]))?',
            'option1': "<class 'array'>", 'option2': "<class 'list'>", 'option3': "<class 'tuple'>", 'option4': "<class 'set'>",
            'correct_option': '2',
            'explanation': '[] creates an empty list, so type([]) returns <class "list">.',
            'marks': 2, 'order': 3
        },
        {
            'question_text': 'Which of the following is used to create a dictionary in Python?',
            'option1': '[]', 'option2': '()', 'option3': '<>', 'option4': '{}',
            'correct_option': '4',
            'explanation': 'Curly braces {} are used to create dictionaries in Python.',
            'marks': 2, 'order': 4
        },
        {
            'question_text': 'What does len("Hello") return?',
            'option1': '4', 'option2': '6', 'option3': '5', 'option4': 'Error',
            'correct_option': '3',
            'explanation': '"Hello" has 5 characters, so len() returns 5.',
            'marks': 2, 'order': 5
        },
    ]
    for qd in questions_data:
        Question.objects.create(quiz=q1, **qd)
    print("  ✅ Created Quiz: Python Basics (5 questions)")
else:
    q1 = Quiz.objects.get(title='Python Basics')
    print("  ⚠️  Quiz 'Python Basics' already exists")

# ── QUIZ 2: General Knowledge ──
if not Quiz.objects.filter(title='General Knowledge Challenge').exists():
    q2 = Quiz.objects.create(
        title='General Knowledge Challenge',
        description='A fun and challenging quiz covering history, science, geography, and more!',
        created_by=admin,
        total_marks=20,
        time_limit=20,
        is_published=True,
        category='General',
        pass_percentage=50,
        negative_marking=True,
        negative_marks=0.5,
        shuffle_questions=True,
    )

    gk_questions = [
        {
            'question_text': 'Which planet is known as the Red Planet?',
            'option1': 'Venus', 'option2': 'Jupiter', 'option3': 'Mars', 'option4': 'Saturn',
            'correct_option': '3',
            'explanation': 'Mars is called the Red Planet due to iron oxide on its surface.',
            'marks': 2, 'order': 1
        },
        {
            'question_text': 'What is the capital of Australia?',
            'option1': 'Sydney', 'option2': 'Melbourne', 'option3': 'Brisbane', 'option4': 'Canberra',
            'correct_option': '4',
            'explanation': 'Canberra is the capital of Australia, not Sydney as many people think.',
            'marks': 2, 'order': 2
        },
        {
            'question_text': 'How many bones are in the adult human body?',
            'option1': '186', 'option2': '206', 'option3': '226', 'option4': '196',
            'correct_option': '2',
            'explanation': 'An adult human body has 206 bones.',
            'marks': 2, 'order': 3
        },
        {
            'question_text': 'Who painted the Mona Lisa?',
            'option1': 'Michelangelo', 'option2': 'Vincent van Gogh', 'option3': 'Pablo Picasso', 'option4': 'Leonardo da Vinci',
            'correct_option': '4',
            'explanation': 'The Mona Lisa was painted by Leonardo da Vinci between 1503–1519.',
            'marks': 2, 'order': 4
        },
        {
            'question_text': 'What is the chemical symbol for Gold?',
            'option1': 'Gd', 'option2': 'Go', 'option3': 'Au', 'option4': 'Ag',
            'correct_option': '3',
            'explanation': 'Gold\'s symbol is Au from the Latin word "Aurum".',
            'marks': 2, 'order': 5
        },
        {
            'question_text': 'Which country has the largest population in the world?',
            'option1': 'United States', 'option2': 'Russia', 'option3': 'India', 'option4': 'China',
            'correct_option': '3',
            'explanation': 'As of 2023, India surpassed China as the world\'s most populous country.',
            'marks': 2, 'order': 6
        },
        {
            'question_text': 'What is the speed of light?',
            'option1': '2,98,000 km/s', 'option2': '3,00,000 km/s', 'option3': '1,50,000 km/s', 'option4': '4,50,000 km/s',
            'correct_option': '2',
            'explanation': 'The speed of light is approximately 3,00,000 km/s (299,792 km/s).',
            'marks': 2, 'order': 7
        },
        {
            'question_text': 'In which year did World War II end?',
            'option1': '1943', 'option2': '1944', 'option3': '1946', 'option4': '1945',
            'correct_option': '4',
            'explanation': 'World War II ended in 1945 with Germany surrendering in May and Japan in September.',
            'marks': 2, 'order': 8
        },
        {
            'question_text': 'What is the largest ocean on Earth?',
            'option1': 'Atlantic Ocean', 'option2': 'Indian Ocean', 'option3': 'Pacific Ocean', 'option4': 'Arctic Ocean',
            'correct_option': '3',
            'explanation': 'The Pacific Ocean is the largest and deepest ocean, covering about 46% of Earth\'s water surface.',
            'marks': 2, 'order': 9
        },
        {
            'question_text': 'Which element has the atomic number 1?',
            'option1': 'Helium', 'option2': 'Oxygen', 'option3': 'Hydrogen', 'option4': 'Carbon',
            'correct_option': '3',
            'explanation': 'Hydrogen has atomic number 1, making it the simplest and lightest element.',
            'marks': 2, 'order': 10
        },
    ]
    for qd in gk_questions:
        Question.objects.create(quiz=q2, **qd)
    print("  ✅ Created Quiz: General Knowledge Challenge (10 questions)")
else:
    print("  ⚠️  Quiz 'General Knowledge Challenge' already exists")

# ── QUIZ 3: Django Framework ──
if not Quiz.objects.filter(title='Django Framework Quiz').exists():
    q3 = Quiz.objects.create(
        title='Django Framework Quiz',
        description='Test your Django web framework knowledge. Covers MVT, ORM, URLs, and more.',
        created_by=admin,
        total_marks=15,
        time_limit=20,
        is_published=True,
        category='Web Development',
        pass_percentage=50,
        negative_marking=False,
    )

    django_questions = [
        {
            'question_text': 'What does MVT stand for in Django?',
            'option1': 'Model View Template', 'option2': 'Model View Transfer', 'option3': 'Multiple View Template', 'option4': 'Model Variable Template',
            'correct_option': '1',
            'explanation': 'MVT stands for Model-View-Template, which is Django\'s architectural pattern.',
            'marks': 3, 'order': 1
        },
        {
            'question_text': 'Which command is used to create a new Django project?',
            'option1': 'django new project', 'option2': 'django-admin startproject', 'option3': 'python create project', 'option4': 'django startproject',
            'correct_option': '2',
            'explanation': 'django-admin startproject <name> creates a new Django project.',
            'marks': 3, 'order': 2
        },
        {
            'question_text': 'What is the default database used by Django?',
            'option1': 'MySQL', 'option2': 'PostgreSQL', 'option3': 'SQLite', 'option4': 'MongoDB',
            'correct_option': '3',
            'explanation': 'Django uses SQLite as the default database, which requires no extra setup.',
            'marks': 3, 'order': 3
        },
        {
            'question_text': 'Which file contains URL routing in a Django app?',
            'option1': 'views.py', 'option2': 'models.py', 'option3': 'settings.py', 'option4': 'urls.py',
            'correct_option': '4',
            'explanation': 'URL patterns are defined in urls.py files using Django\'s URLconf system.',
            'marks': 3, 'order': 4
        },
        {
            'question_text': 'What decorator is used to require login for a view?',
            'option1': '@require_auth', 'option2': '@login_required', 'option3': '@auth_required', 'option4': '@user_required',
            'correct_option': '2',
            'explanation': '@login_required from django.contrib.auth.decorators restricts views to logged-in users.',
            'marks': 3, 'order': 5
        },
    ]
    for qd in django_questions:
        Question.objects.create(quiz=q3, **qd)
    print("  ✅ Created Quiz: Django Framework Quiz (5 questions)")

print("\n✨ Seed complete!")
print("\n📋 Demo Credentials:")
print("   Admin:   username=admin      password=admin123")
print("   Student: username=student1   password=student123")
print("\n🚀 Start server: python manage.py runserver")
print("   Open: http://127.0.0.1:8000/")
