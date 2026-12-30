# EduLink – Online Learning Platform

EduLink is an online learning platform built with Django that brings together recorded courses and one-to-one private sessions with certified instructors. The platform provides three main user roles: **Student, Instructor, and Administrator**, each with dedicated responsibilities and access permissions.

## Technologies Used

- **Backend:** Python, Django 5.2
- **Database:** MySQL 8
- **API:** Django REST Framework
- **Frontend:** Bootstrap

## Local Installation and Setup

Follow these steps to configure and run the project locally.

### 1. Create the Database

Create the MySQL database using the following SQL command:

```sql
CREATE DATABASE edulink CHARACTER SET utf8mb4;
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and provide the required configuration values.

If MySQL is running on a port other than `3306`, specify the appropriate value using `DB_PORT`.

### 3. Install Dependencies and Run the Project

Open a terminal in the project directory and execute:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### 4. Run Tests

To execute the project's test suite, use:

```bash
python manage.py test
```

## Demo Accounts

The following table lists the demo account credentials and their corresponding roles.

| Role | Username | Password |
| --- | --- | --- |
| yasmeen | admin | yasmeen2892004 |
| mayar | tutor | 18112005 |
| yasmeena | student | 2892004 |

## REST API Documentation

The platform provides the following REST API endpoints for accessing published courses and managing student bookings.

| Method | Endpoint | Description | Permission |
| --- | --- | --- | --- |
| GET | `/api/courses/` | Retrieve published courses | Public |
| GET | `/api/courses/{id}/` | Retrieve course details, including lesson titles | Public |
| GET | `/api/bookings/` | Retrieve bookings belonging to the authenticated user | Student |
| POST | `/api/bookings/` | Create a new booking | Student |

### API Usage Examples

The following examples demonstrate how to interact with the API using `curl`.

**Note:** On Windows, use `curl.exe` instead of `curl`.

```bash
# Retrieve published courses
curl http://127.0.0.1:8000/api/courses/

# Retrieve the authenticated student's bookings
curl -u STUDENT:PASSWORD http://127.0.0.1:8000/api/bookings/

# Create a new booking
curl -u STUDENT:PASSWORD -d "slot=1&note=hello" http://127.0.0.1:8000/api/bookings/
```

### API Response Codes

| Status Code | Description |
| --- | --- |
| `400` | The request violates booking rules. |
| `403` | The user does not have the required permissions. |
| `404` | The requested resource does not exist. |

## Entity Relationship Diagram (ERD)

The following diagram illustrates the database structure and the relationships between the main entities in EduLink.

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