import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

SECRET_KEY = os.environ.get('SECRET_KEY', 'exam-anxiety-detector-dev-key-2024')
DATABASE = os.path.join(BASE_DIR, 'data', 'anxiety.db')
DEBUG = True
