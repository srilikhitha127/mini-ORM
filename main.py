# from miniorm.database import Database
# db = Database()
# connection = db.connect()
# print("Database connected successfully!")
# db.close()
# print("Database connection closed!")
# ------------------------------------------------------------------------------------------
# from miniorm.models import Model
# class Student(Model):
#     pass

# student = Student(
#     name="Likitha",
#     age=22,
#     course="Python"
# )
# print(student.name)
# print(student.age)
# print(student.course)

# from miniorm.fields import (
#     IntegerField,
#     StringField,
#     BooleanField,
#     RealField
# )

# id = IntegerField(primary_key=True)
# name = StringField(unique=True)
# age = IntegerField(default=18)
# active = BooleanField(default=True)
# salary = RealField()

# print(id.sql_type)
# print(id.primary_key)
# print(name.sql_type)
# print(name.unique)
# print(age.default)
# print(active.default)
# print(salary.sql_type)
# ---------------------------------------------------------------

# from miniorm.models import Model
# from miniorm.fields import (
#     IntegerField,
#     StringField,
#     BooleanField,
#     RealField
# )

# class Student(Model):
#     id = IntegerField(primary_key=True)
#     name = StringField(unique=True)
#     age = IntegerField(default=18)
#     active = BooleanField(default=True)
#     salary = RealField()


# print("Model Name:", Student.__name__)
# print("\nStudent Metadata:")

# for field_name, field in Student._fields.items():

#     print("\nField Name:", field_name)
#     print("Data Type:", field.sql_type)
#     print("Primary Key:", field.primary_key)
#     print("Unique:", field.unique)
#     print("Nullable:", field.nullable)
#     print("Default:", field.default)
# ---------------------------------------------------------------------
from miniorm.database import Database
from miniorm.models import Model
from miniorm.fields import DateField
from miniorm.fields import (
    IntegerField,
    StringField,
    BooleanField,
    RealField,
    DateField,
    DateTimeField,
    ForeignKey
)

class Student(Model):

    id = IntegerField(primary_key=True,auto_increment=True)
    name = StringField(nullable=False,unique=True)
    age = IntegerField(default=18)
    active = BooleanField(default=True)
    salary = RealField()
    joining_date = DateField()
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
class Course(Model):
    id = IntegerField(primary_key=True, auto_increment=True)
    course_name = StringField(nullable=False)
    
class Enrollment(Model):
    id = IntegerField(primary_key=True, auto_increment=True)
    student_id = ForeignKey(
        Student,
        nullable=False
    )
    course_id = ForeignKey(
        Course,
        nullable=False
    )
Student.enrollments = Student.has_many(Enrollment, "student_id")
# ----------------------------------------------------------------------------------
class Profile(Model):
    id = IntegerField(primary_key=True, auto_increment=True)
    student_id = ForeignKey(
        Student,
        nullable=False,
        unique=True
    )
    address = StringField()
    phone = StringField()
Student.profile = Student.has_one(Profile, "student_id")
Student.courses = Student.many_to_many(
    Course,
    Enrollment,
    "student_id",
    "course_id"
)

db = Database()
connection = db.connect()

try:

    columns = connection.execute(
        "PRAGMA table_info(student)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "joining_date" not in column_names:

        connection.execute(
            "ALTER TABLE student ADD COLUMN joining_date TEXT"
        )

        print("joining_date column added successfully!")

    if "created_at" not in column_names:

        connection.execute(
            "ALTER TABLE student ADD COLUMN created_at TEXT"
        )

        print("created_at column added successfully!")

    if "updated_at" not in column_names:

        connection.execute(
            "ALTER TABLE student ADD COLUMN updated_at TEXT"
        )

        print("updated_at column added successfully!")

    connection.commit()

finally:
    db.close()
# Automatically create the table
Student.create_table()
Course.create_table()
Enrollment.create_table()
Profile.create_table()

# -------------------------------------------------------------------------
# import sqlite3
# connection = sqlite3.connect("miniorm.db")

# result = connection.execute("PRAGMA table_info(student)")

# for column in result.fetchall():
#     print(column)
# connection.close()
# ----------------------------------INSERT--------------------------------------
# inserting data into db

student = Student(
    name="Likitha",
    age=22,
    salary=25000
)

student.save()
# ----------------------------------SELECT--------------------------------------
print("\nAll Student Records:")
students = Student.all()
for student in students:
    print(
        student.id,
        student.name,
        student.age,
        student.active,
        student.salary
    )
# --------------------------------------GETTING RECORDS-------------------------------------
print("\nGet Student By ID:")
student = Student.get(1)
if student:
    print(student.id, student.name, student.age)
else:
    print("Student not found!")
# -----------------------------------------FILTERING RECORDS----------------------------------
print("\nFilter Students:")
students = Student.filter(age=22)
for student in students:
    print(student.id, student.name, student.age)
# --------------------------------------UPDATING RECORDS---------------------------------------
print("\nUpdate Student:")
student = Student.get(1)
if student:
    student.update(age=23)

    updated_student = Student.get(1)

    print(
        updated_student.id,
        updated_student.name,
        updated_student.age
    )
# ---------------------------------------DELETING RECORDS--------------------------------------
print("\nDelete Student:")
student = Student.get(1)
if student:
    student.delete()
print("\nRemaining Students:")
students = Student.all()
for student in students:
    print(student.id, student.name, student.age)
# -----------------------------------------------------------------------------------
# print("\nTotal Students:")
# print(Student.count())

# print("\nCheck Student:")
# print(Student.exists(name="Likitha"))

# print("\nCheck Another Student:")
# print(Student.exists(name="Rahul"))
# ----------------------------------------------------------------------------------------------
# inserting the new records into the table
# Student(name="Likitha", age=22, salary=25000).save()
# Student(name="Rahul", age=25, salary=30000).save()
# Student(name="Anu", age=20, salary=20000).save()
# ----------------------------------------------------------------------------------------
# print("\nStudents in Ascending Age Order:")

# students = Student.order_by("age")
# for student in students:
#     print(student.name, student.age)

# print("\nStudents in Descending Age Order:")

# students = Student.order_by("age", descending=True)
# for student in students:
#     print(student.name, student.age)
# ------------------------------------------------------------------------------
# print("\nPage 1:")

# students = Student.limit(2)
# for student in students:
#     print(student.id, student.name, student.age)

# print("\nPage 2:")
# students = Student.limit(2, offset=2)
# for student in students:
#     print(student.id, student.name, student.age)
# ---------------------------------------------------------------------------
# print("\nSearch Students:")

# students = Student.search("name", "Lik")
# for student in students:
#     print(student.id, student.name, student.age)
# ---------------------------------------------------------------------------
# from miniorm.database import Database
# print("\nTesting Transaction:")
# try:
#     db = Database()
#     with db.transaction() as connection:
#         connection.execute(
#             "INSERT INTO student (name, age) VALUES (?, ?)",
#             ("RollbackTest", 30)
#         )
#         # Intentionally creating an error
#         raise ValueError("Testing rollback")
# except ValueError:
#     print("Error handled successfully!")
# print("\nChecking Database:")
# print(Student.exists(name="RollbackTest"))
# -----------------------------------------------------------------
# inserting the joining date in the table
# from datetime import date
# student = Student(
#     name="Kiran",
#     age=24,
#     salary=30000,
#     joining_date=date(2026, 11, 23)
# )
# student.save()

# from datetime import date
# student = Student(
#     name="Kailash",
#     age=22,
#     salary=40000,
#     joining_date=date(2026, 11, 22)
# )
# student.save()
# ----------------------------------------------------------------------
# Create a course
# course = Course(course_name="Python Full Stack")
# course.save()

# # Get an existing student
# student = Student.all()[0]

# # Enroll the student
# enrollment = Enrollment(student_id=student.id,course_id=course.id)
# enrollment.save()
# print("Student enrolled successfully!")
# ------------------------------------------------------------------------------
# print("\nTesting Invalid ForeignKey:")
# try:
#     invalid_enrollment = Enrollment(
#         student_id=9999,
#         course_id=1
#     )

#     invalid_enrollment.save()
# except Exception as e:
#     print("ForeignKey validation working!")
#     print(e)
# ------------------------------------------------------------------------
# checking the enrollment ids
# print("\nStudent Enrollments:")
# student = Student.all()[0]
# enrollments = Student.enrollments.filter(student_id=student.id)
# for enrollment in enrollments:
#     print(
#         "Enrollment ID:", enrollment.id,
#         "Student ID:", enrollment.student_id,
#         "Course ID:", enrollment.course_id
#     )
# -------------------------------------------------
# student = Student.get(2)
# for enrollment in student.enrollments:
#     print(enrollment.id, enrollment.course_id)
# -------------------------------------------------
# Check existing students
# students = Student.all()

# print("Available Students:")

# for s in students:
#     print(s.id, s.name)

# # Get the first available student
# if students:
#     student = students[0]

#     print("Selected Student ID:", student.id)

# else:
#     print("No students found. Creating a student...")

#     student = Student(name="Likitha")
#     student.save()
# --------------------------------------------------------------------
# One-to-One Relationship Testing

# student = Student.get(2)

# Check whether profile already exists
# existing_profile = Profile.filter(student_id=student.id)

# if existing_profile:
#     profile = existing_profile[0]
#     print("Profile already exists!")

# else:
#     profile = Profile(
#         student_id=student.id,
#         address="Hyderabad",
#         phone="9876543210"
#     )
#     profile.save()

# # Access profile through student
# student_profile = student.profile

# print("\nStudent Details:")
# print("Student ID:", student.id)
# print("Student Name:", student.name)

# print("\nProfile Details:")
# print("Address:", student_profile.address)
# print("Phone:", student_profile.phone)
# ----------------------------------------------------
# student = Student.get(2)
# print("\nStudent Name:", student.name)
# print("\nEnrolled Courses:")
# -----------------------------------------
# student = Student.get(2)
# for course in student.courses:
#     print(course.course_name)

# try:
#     student = Student(
#         name=123,
#         age="twenty"
#     )

#     student.validate()

# except Exception as e:
#     print("Validation working!")
#     print(e)
# -------------------------------------------------------------------------
# Get existing student records
# students = Student.all()

# if students:
#     student = students[0]
# else:
#     student = Student(
#         name="ValidationUpdateTest",
#         age=22
#     )
#     student.save()

# # Test invalid update
# student.update(age=23)
# print(student.age)


# -----------------------
# Test Automatic Timestamps
# -----------------------

# student = Student(
#     name="TimestampTest",
#     age=22
# )

# student.save()

# print("Created At:", student.created_at)
# print("Updated At:", student.updated_at)

# --------------------------------
# TEST AND / OR FILTERING
# --------------------------------

# and_result = Student.filter(
#     condition="AND",
#     age=23,
#     active=True
# )

# print("AND Result:", len(and_result))


# or_result = Student.filter(
#     condition="OR",
#     age=23,
#     active=False
# )

# print("OR Result:", len(or_result))


# --------------------------------
# TEST BULK INSERT
# --------------------------------

# students = [
#     Student(name="BulkStudent101", age=20),
#     Student(name="BulkStudent102", age=21),
#     Student(name="BulkStudent103", age=22)
# ]

# Student.bulk_insert(students)

# print("Bulk insert completed!")


# # --------------------------------
# # TEST BULK UPDATE
# # --------------------------------

# for student in students:
#     student.age = 25

# Student.bulk_update(students, ["age"])

# print("Bulk update completed!")

# Connection Management Test

# with Database() as connection:
#     print("Connection opened successfully!")

#     result = connection.execute("SELECT 1").fetchone()

#     print("Connection Result:", result)

# print("Connection closed successfully!")

# with Database() as connection:
#     connection.execute(
#         "CREATE TABLE IF NOT EXISTS transaction_test (id INTEGER)"
#     )
#     print("Transaction test running!")

from miniorm.migrations import MigrationManager

migration = MigrationManager()

migration.apply(
    "create_departments_table",
    [
        """
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT NOT NULL
        )
        """
    ]
)

print("Applied Migrations:", migration.applied_migrations())
