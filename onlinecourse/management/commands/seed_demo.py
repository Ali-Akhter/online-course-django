from django.core.management.base import BaseCommand

from onlinecourse.models import Choice, Course, Lesson, Question

DEMO_QUESTIONS = [
    ("What does HTML stand for?",
     ["HyperText Markup Language", "High Tech Modern Language",
      "Home Tool Markup Language", "Hyperlink Text Mark Language"], 0),
    ("Which keyword defines a function in Python?",
     ["func", "function", "def", "define"], 2),
    ("Which Django command starts the development server?",
     ["python manage.py run", "python manage.py runserver",
      "django start", "python serve"], 1),
    ("What is the output of 2 ** 3 in Python?",
     ["6", "8", "9", "5"], 1),
    ("Which tag is used to link a CSS file in HTML?",
     ["<script>", "<css>", "<link>", "<style>"], 2),
]


class Command(BaseCommand):
    help = 'Creates a demo course with lessons and a mock exam.'

    def handle(self, *args, **options):
        course, created = Course.objects.get_or_create(
            title='Python and Web Basics',
            defaults={'description': 'An introductory course on Python and Django.'},
        )
        if not created:
            self.stdout.write('Demo course already exists. Nothing was changed.')
            return

        Lesson.objects.create(
            course=course, title='Introduction to Python', order=1,
            content='Python is a readable, general-purpose programming language.',
        )
        Lesson.objects.create(
            course=course, title='Introduction to Django', order=2,
            content='Django is a high-level Python web framework.',
        )

        for order, (text, options, correct_index) in enumerate(DEMO_QUESTIONS, start=1):
            question = Question.objects.create(
                course=course, question_text=text, order=order, grade=1,
            )
            for index, option_text in enumerate(options):
                Choice.objects.create(
                    question=question,
                    choice_text=option_text,
                    is_correct=(index == correct_index),
                )

        self.stdout.write(self.style.SUCCESS('Demo course created successfully.'))