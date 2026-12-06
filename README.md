
# MiniORM – Build Your Own ORM Using Python

## About

MiniORM is a lightweight Object Relational Mapping (ORM)
framework developed using Python and SQLite.

The main objective of this project is to understand how
ORM frameworks work internally and how Python classes
can interact with relational databases.

Instead of writing SQL queries for every operation,
MiniORM allows developers to work with database tables
using Python classes and objects.

## Technologies Used

- Python 3
- SQLite
- Pytest

## Features

### 1. Database Management
- SQLite database connection
- Connection management
- Context manager support
- SQL query logging

### 2. Field Types
- IntegerField
- StringField
- BooleanField
- RealField
- DateField
- DateTimeField
- ForeignKey

### 3. Model Management
- Model metaclass
- Automatic table name generation
- Table creation
- Field definitions

### 4. CRUD Operations
- Create records
- Retrieve all records
- Retrieve individual records
- Update records
- Delete records

### 5. Query Operations
- AND filtering
- OR filtering
- Search records
- Order records
- Limit and offset
- Count records
- Check record existence

### 6. Advanced Features
- Bulk insert
- Bulk update
- Data validation
- Automatic timestamps
- One-to-One relationships
- One-to-Many relationships
- Many-to-Many relationships

### 7. Additional Features
- Database migration tracking
- Custom ORM exceptions
- Basic transaction support
- Initial Pytest test suite

## Project Structure

```text
MINIORM/
│
├── miniorm/
│   ├── __init__.py
│   ├── database.py
│   ├── fields.py
│   ├── models.py
│   ├── migrations.py
│   └── exceptions.py
│
├── tests/
│   ├── test_database.py
│   └── test_exceptions.py
│
├── examples/
├── main.py
├── README.md
└── .gitignore
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project:

```bash
cd MINIORM
```

Install pytest:

```bash
pip install pytest
```

## Usage

Import the required fields and Model class:

```python
from miniorm.models import Model
from miniorm.fields import IntegerField, StringField

class Student(Model):

    id = IntegerField(
        primary_key=True,
        auto_increment=True
    )

    name = StringField(nullable=False)

    age = IntegerField(default=18)
```

Create the database table:

```python
Student.create_table()
```

Create a student:

```python
student = Student(
    name="Likitha",
    age=22
)

student.save()
```

Retrieve records:

```python
students = Student.all()

for student in students:
    print(student.name, student.age)
```

Filter records:

```python
students = Student.filter(age=22)
```

Update a record:

```python
student.update(age=23)
```

Delete a record:

```python
student.delete()
```

## Running Tests

Run the following command:

```bash
python -m pytest -v
```

## Learning Outcomes

- Understanding how ORM frameworks work internally.
- Working with Python metaclasses.
- Connecting Python applications with SQLite.
- Building reusable database field classes.
- Implementing CRUD operations.
- Understanding SQL query generation.
- Implementing database relationships.
- Learning database transactions and migrations.
- Writing automated tests using Pytest.

## Future Improvements

- Advanced query operators
- Automatic migration generation
- Expanded test coverage
- Improved transaction management
- More database backend support

## Author

Student of sai balaji sir
Developed as a Python learning project 
"# mini-ORM" 
