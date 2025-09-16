
Welcome to the "BS-PM-2025-Team4" Project.

DevOpsXpert is a modern web-based educational platform designed to enhance the learning experience of software engineering students, with a focus on DevOps principles and tools such as Azure DevOps. It addresses key challenges in technical education by offering a structured, role-based environment that supports interactive learning, assessment management, feedback collection, and progress tracking.

For students, DevOpsXpert provides curated technical content and interactive quizzes that promote hands-on learning and reinforce practical DevOps skills. Students can track their progress through a personalized dashboard, submit feedback on lessons, and engage more deeply with real-world software engineering workflows.

Instructors are equipped with comprehensive tools to create, manage, and update educational content and quizzes. They can also view student feedback on lessons to continuously improve the learning experience. This fosters a responsive and dynamic teaching approach aligned with industry standards.

Administrators benefit from robust user management tools that allow them to add, edit, and delete users across all roles. They can monitor platform activity, view feedback submitted by students, and remove inappropriate or unprofessional comments when necessary—ensuring a respectful and high-quality learning environment.

Overall, DevOpsXpert transforms DevOps education by creating a collaborative, practical, and user-focused platform that bridges the gap between academic theory and professional readiness.


##  Contents
- Installation
- Usage
- Project Structure

## Installation
To run the 'BS-PM-2025-Team4' project in Django, follow these steps:

1. Ensure that you have Python installed. You can download the latest version of Python from the official Python website.

2. Clone the project files from the GitHub repository:
   ```bash
   git clone https://github.com/BS-PM-2025/BS-PM-2025-Team4.git
   cd BS-PM-2025-Team4
   ```

3. Install the project dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Apply the database migrations:
   ```bash
   python manage.py migrate
   ```

5. Create a superuser (ADMIN) for the system:
   ```bash
   python manage.py createsuperuser
   ```

6. Run the development server:
   ```bash
   python manage.py runserver
   ```

The 'BS-PM-2025-Team4' project should now be running locally at:
```
http://127.0.0.1:8000/
```

##  Project Structure
- Developed using Django (Python)
- Frontend: HTML & CSS (found in `/templates` and `/static` folders)
- Roles: Admin, Instructor, Student – each with their own dashboard and permissions
- IDE used: PyCharm (recommended for Python/Django projects)

##  Admin Panel Access
- URL: http://127.0.0.1:8000/admin/
- Use the superuser credentials created during setup