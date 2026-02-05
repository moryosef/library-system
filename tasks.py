import os

from invoke import task
import sys

# מזהה אם אנחנו על ווינדוס כדי להתאים את הפקודות במידת הצורך
IS_WINDOWS = sys.platform.startswith("win")


@task
def build(c):
    """Builds the docker image with tests and logs"""
    print("🚀 Building Docker image with full logs...")
    # הפקודה הארוכה שלמדנו - עכשיו שמורה כאן
    c.run("docker build --no-cache --progress=plain -t library-system .")


@task
def up(c):
    """Runs the full system (DB + App) with Docker Compose"""
    print("🚀 Starting system...")
    c.run("docker-compose up --build")


@task
def down(c):
    """Stops the system and removes containers"""
    print("🛑 Stopping system...")
    c.run("docker-compose down")


@task
def fix(c):
    """Auto-fixes code style (Black & Isort) using Docker"""
    print("🧹 Running auto-formatters via Docker...")

    # שימוש בנתיב אבסולוטי של תיקיית העבודה הנוכחית
    current_dir = os.getcwd()

    # ב-Windows, דוקר לפעמים צריך המרה של ה-Backslash ל-Forward Slash
    if os.name == 'nt':
        current_dir = current_dir.replace('\\', '/')

    # הפקודה המעודכנת עם הנתיב המפורש
    cmd = f'docker run --rm -v "{current_dir}:/app" -w /app python:3.11-slim bash -c "pip install black isort && black src tests && isort src tests"'

    c.run(cmd)


@task
def test(c):
    """Runs unit tests quickly inside a temporary container"""
    print("🧪 Running tests...")
    c.run("docker run --rm library-system pytest -v")