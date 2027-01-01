# EduLink

EduLink is an integrated educational platform developed using **Django**, combining recorded courses with private tutoring sessions provided by approved tutors. The platform offers an organized learning environment with three main user roles: Student, Tutor, and Administrator.

## Technologies Used

- **Python**
- **Django 5.2**
- **MySQL 8**
- **Django REST Framework**
- **Bootstrap**

## Local Setup

Follow these steps to run the project in your local environment:

**1. Create the Database**

Create a database named `edulink` using the following SQL command:

```sql
CREATE DATABASE edulink CHARACTER SET utf8mb4;
```

**2. Configure Environment Variables**

Copy `.env.example` to a new file named `.env`, then provide the required project and database configuration values.

If MySQL is running on a port other than the default `3306`, add the `DB_PORT` variable and specify the correct port number.

**3. Install Dependencies and Run the Project**

Execute the following commands from the project directory:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

**4. Run Tests**

To verify the project's functionality, execute:

```bash
python manage.py test
```

## Demo Accounts

The following accounts are provided to test the platform and its different user roles:

| Role | Username | Password |
|---|---|---|
| Administrator | yasmeen | yasmeen2892004 |
| Approved Tutor | mayar | 18112005 |
| Student | yasmeena | 2892004 |

## REST API

The project provides REST API endpoints for accessing courses and managing bookings, with the following paths and permissions:

| Method | Path | Description | Permission |
|---|---|---|---|
| GET | `/api/courses/` | Retrieve published courses | Public |
| GET | `/api/courses/{id}/` | Retrieve course details, including lesson titles | Public |
| GET | `/api/bookings/` | Retrieve the current user's bookings | Student |
| POST | `/api/bookings/` | Create a new booking | Student |

### API Usage Examples

The following commands can be used to test the API endpoints. On Windows, use `curl.exe` instead of `curl`.

**Retrieve Published Courses:**

```bash
curl http://127.0.0.1:8000/api/courses/
```

**Retrieve Student Bookings:**

```bash
curl -u STUDENT:PASSWORD http://127.0.0.1:8000/api/bookings/
```

**Create a New Booking:**

```bash
curl -u STUDENT:PASSWORD -d "slot=1&note=hello" http://127.0.0.1:8000/api/bookings/
```

### HTTP Response Status Codes

| HTTP Status | Description |
|---|---|
| `400` | The request violates the booking rules. |
| `403` | The user does not have the required permission. |
| `404` | The requested resource does not exist. |

## Entity Relationship Diagram (ERD)

The following diagram illustrates the relationships between the main entities in the project's database, including users, profiles, courses, lessons, enrollments, availability slots, bookings, and reviews.

```mermaid
erDiagram
    User ||--o| Profile : has
    User ||--o{ Course : teaches
    Category ||--o{ Course : contains
    Course ||--o{ Lesson : has
    User ||--o{ Enrollment : enrolls
    Course ||--o{ Enrollment : includes
    Enrollment }o--o{ Lesson : completed
    User ||--o{ AvailabilitySlot : offers
    User ||--o{ Booking : books
    AvailabilitySlot ||--o{ Booking : reserved_by
    Booking ||--o| Review : reviewed_by
```