# EduLink

منصة تعليمية بـ Django تجمع الكورسات المسجلة والجلسات الخاصة مع مدرّسين معتمدين.
فيها ثلاثة أدوار: طالب، مدرّس، ومدير.

## التقنيات

Python · Django 5.2 · MySQL 8 · Django REST Framework · Bootstrap

## التشغيل محلياً

1. أنشئ قاعدة البيانات:

```sql
CREATE DATABASE edulink CHARACTER SET utf8mb4;
```

2. انسخ `.env.example` إلى `.env` وعبّئ القيم. إذا كان MySQL على منفذ غير 3306 أضف `DB_PORT`.

3. من مجلد المشروع:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

4. للاختبارات: `python manage.py test`

## الحسابات التجريبية

| الدور    | اسم المستخدم | كلمة المرور    |
| -------- | ------------ | -------------- | -------- |
| yasmeen  | admin        | yasmeen2892004 |
| mayar    |              | tutor          | 18112005 |
| yasmeena |              | student        | 2892004  |

## REST API

| Method | Path                 | الوصف                       | الصلاحية |
| ------ | -------------------- | --------------------------- | -------- |
| GET    | `/api/courses/`      | الكورسات المنشورة           | عامة     |
| GET    | `/api/courses/{id}/` | تفاصيل كورس مع عناوين دروسه | عامة     |
| GET    | `/api/bookings/`     | حجوزات المستخدم الحالي      | طالب     |
| POST   | `/api/bookings/`     | إنشاء حجز                   | طالب     |

أمثلة (في Windows استخدم `curl.exe`):

```bash
curl http://127.0.0.1:8000/api/courses/
curl -u STUDENT:PASSWORD http://127.0.0.1:8000/api/bookings/
curl -u STUDENT:PASSWORD -d "slot=1&note=hello" http://127.0.0.1:8000/api/bookings/
```

رموز الرفض: `400` مخالفة قواعد الحجز، `403` بلا صلاحية، `404` العنصر غير موجود.

## مخطط ERD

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
