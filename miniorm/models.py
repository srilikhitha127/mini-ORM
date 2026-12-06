
from datetime import date, datetime
from miniorm.database import Database
from miniorm.fields import Field, ForeignKey, DateTimeField

# MODEL METACLASS

class ModelMeta(type):
    def __new__(mcs, name, bases, attrs):
        fields = {}
        for base in bases:
            if hasattr(base, "_fields"):
                fields.update(base._fields)
        for key, value in attrs.items():
            if isinstance(value, Field):
                value.name = key
                fields[key] = value
        attrs["_fields"] = fields
        attrs["_table_name"] = name.lower()
        return super().__new__(mcs, name, bases, attrs)

# HAS MANY RELATIONSHIP

class HasMany:
    def __init__(self, related_model, foreign_key):
        self.related_model = related_model
        self.foreign_key = foreign_key
    def __get__(self, instance, owner):
        if instance is None:
            return self
        primary_key = None
        for field_name, field in owner._fields.items():
            if field.primary_key:
                primary_key = field_name
                break
        if primary_key is None:
            raise ValueError("No primary key defined")
        record_id = instance.__dict__.get(primary_key)
        if record_id is None:
            return []
        return self.related_model.filter(
            **{self.foreign_key: record_id}
        )

# ONE TO ONE RELATIONSHIP

class OneToOne:
    def __init__(self, related_model, foreign_key):
        self.related_model = related_model
        self.foreign_key = foreign_key
    def __get__(self, instance, owner):
        if instance is None:
            return self
        primary_key = None
        for field_name, field in owner._fields.items():
            if field.primary_key:
                primary_key = field_name
                break
        if primary_key is None:
            raise ValueError("No primary key defined")
        record_id = instance.__dict__.get(primary_key)
        if record_id is None:
            return None
        records = self.related_model.filter(
            **{self.foreign_key: record_id}
        )
        return records[0] if records else None

# MANY TO MANY RELATIONSHIP

class ManyToMany:

    def __init__(
        self,
        related_model,
        through_model,
        source_field,
        target_field
    ):

        self.related_model = related_model
        self.through_model = through_model
        self.source_field = source_field
        self.target_field = target_field

    def __get__(self, instance, owner):

        if instance is None:
            return self
        primary_key = None
        for field_name, field in owner._fields.items():
            if field.primary_key:
                primary_key = field_name
                break
        if primary_key is None:
            raise ValueError("No primary key defined")
        record_id = instance.__dict__.get(primary_key)
        if record_id is None:
            return []
        links = self.through_model.filter(
            **{self.source_field: record_id}
        )
        results = []
        for link in links:
            related_id = link.__dict__.get(self.target_field)
            related_object = self.related_model.get(related_id)
            if related_object is not None:
                results.append(related_object)
        return results
# -------------------------------------------------------------------------------------------------
# MAIN MODEL CLASS

class Model(metaclass=ModelMeta):
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

    # VALIDATION

    def validate(self):
        for field_name, field in self._fields.items():
            value = self.__dict__.get(field_name)
            if value is None:
                if not field.nullable and field.default is None:
                    if not (field.primary_key and field.auto_increment):
                        raise ValueError(
                            f"{field_name} cannot be NULL"
                        )
                continue
            field_type = field.__class__.__name__
            if field_type == "StringField":
                if not isinstance(value, str):
                    raise TypeError(
                        f"{field_name} must be a string"
                    )
            elif field_type == "IntegerField":
                if not isinstance(value, int) or isinstance(value, bool):
                    raise TypeError(
                        f"{field_name} must be an integer"
                    )
            elif field_type == "RealField":
                if not isinstance(value, (int, float)) or isinstance(value, bool):
                    raise TypeError(
                        f"{field_name} must be a number"
                    )
            elif field_type == "BooleanField":
                if not isinstance(value, bool):
                    raise TypeError(
                        f"{field_name} must be True or False"
                    )
            elif field_type == "ForeignKey":
                if not isinstance(value, int) or isinstance(value, bool):
                    raise TypeError(
                        f"{field_name} must contain an integer ID"
                    )
            elif field_type == "DateField":
                if not isinstance(value, date) or isinstance(value, datetime):
                    raise TypeError(
                        f"{field_name} must be a date"
                    )
            elif field_type == "DateTimeField":
                if not isinstance(value, datetime):
                    raise TypeError(
                        f"{field_name} must be a datetime"
                    )

    # CREATE TABLE

    @classmethod
    def create_table(cls):
        columns = []
        for field_name, field in cls._fields.items():
            column = f'"{field_name}" {field.sql_type}'
            if isinstance(field, ForeignKey):
                column += (
                    f' REFERENCES "{field.related_model._table_name}"'
                    f'("{field.to_field}")'
                )
            if field.primary_key:
                column += " PRIMARY KEY"
                if field.auto_increment:
                    if field.sql_type != "INTEGER":
                        raise ValueError(
                            "AUTOINCREMENT requires INTEGER PRIMARY KEY"
                        )
                    column += " AUTOINCREMENT"
            else:
                if not field.nullable:
                    column += " NOT NULL"
                if field.unique:
                    column += " UNIQUE"
            if field.default is not None:
                if isinstance(field.default, bool):
                    default = int(field.default)
                elif isinstance(field.default, (int, float)):
                    default = field.default
                elif isinstance(field.default, str):
                    default = "'" + field.default.replace("'", "''") + "'"
                else:
                    raise TypeError("Unsupported default value")
                column += f" DEFAULT {default}"
            columns.append(column)
        columns_sql = ", ".join(columns)
        sql = f"""
        CREATE TABLE IF NOT EXISTS "{cls._table_name}" (
            {columns_sql}
        )
        """
        db = Database()
        connection = db.connect()
        try:
            connection.execute(sql)
            connection.commit()
            print(
                f"Table '{cls._table_name}' created successfully!"
            )
        except Exception:
            connection.rollback()
            raise
        finally:
            db.close()

    # SAVE RECORD

    def save(self):
        now = datetime.now()
        for field_name, field in self._fields.items():
            if isinstance(field, DateTimeField):
                if field.auto_now:
                    setattr(self, field_name, now)
                elif field.auto_now_add:
                    if self.__dict__.get(field_name) is None:
                        setattr(self, field_name, now)
        self.validate()
        columns = []
        values = []
        missing = object()
        for field_name, field in self._fields.items():
            value = self.__dict__.get(field_name, missing)
            if value is missing:
                if field.primary_key and field.auto_increment:
                    continue
                if field.default is not None:
                    continue

                if not field.nullable:
                    raise ValueError(
                        f"{field_name} cannot be NULL"
                    )
                continue
            if value is None and not field.nullable:
                raise ValueError(
                    f"{field_name} cannot be NULL"
                )
            if isinstance(value, bool):
                value = int(value)
            elif isinstance(value, (date, datetime)):
                value = value.isoformat()
            columns.append(f'"{field_name}"')
            values.append(value)
        if columns:
            columns_sql = ", ".join(columns)
            placeholders = ", ".join(["?"] * len(values))
            sql = f"""
            INSERT INTO "{self._table_name}"
            ({columns_sql})
            VALUES ({placeholders})
            """
        else:
            sql = f'INSERT INTO "{self._table_name}" DEFAULT VALUES'
        db = Database()
        connection = db.connect()
        try:
            cursor = connection.execute(sql, values)
            connection.commit()
            for field_name, field in self._fields.items():
                if field.primary_key and field.auto_increment:
                    setattr(self, field_name, cursor.lastrowid)
            print("Record inserted successfully!")
        except Exception:
            connection.rollback()
            raise
        finally:
            db.close()
        return self

# --------------------------------------------BULK INSERT-----------------------------------------
    @classmethod
    def bulk_insert(cls, records):

        if not records:
            return 0
        db = Database()
        connection = db.connect()
        inserted_count = 0
        try:
            for record in records:
                if not isinstance(record, cls):
                    raise TypeError(
                        "All records must be instances of the model"
                    )
                now = datetime.now()
                for field_name, field in cls._fields.items():
                    if isinstance(field, DateTimeField):
                        if field.auto_now:
                            setattr(record, field_name, now)

                        elif field.auto_now_add:
                            if record.__dict__.get(field_name) is None:
                                setattr(record, field_name, now)

                record.validate()

                columns = []
                values = []
                missing = object()

                for field_name, field in cls._fields.items():
                    value = record.__dict__.get(field_name, missing)
                    if value is missing:
                        if field.primary_key and field.auto_increment:
                            continue
                        if field.default is not None:
                            continue
                        if not field.nullable:
                            raise ValueError(
                                f"{field_name} cannot be NULL"
                            )
                        continue
                    if value is None and not field.nullable:
                        raise ValueError(
                            f"{field_name} cannot be NULL"
                        )
                    if isinstance(value, bool):
                        value = int(value)
                    elif isinstance(value, (date, datetime)):
                        value = value.isoformat()
                    columns.append(f'"{field_name}"')
                    values.append(value)

                if columns:
                    columns_sql = ", ".join(columns)
                    placeholders = ", ".join(["?"] * len(values))
                    sql = f"""
                    INSERT INTO "{cls._table_name}"
                    ({columns_sql})
                    VALUES ({placeholders})
                    """

                else:
                    sql = f'INSERT INTO "{cls._table_name}" DEFAULT VALUES'
                cursor = connection.execute(sql, values)
                for field_name, field in cls._fields.items():
                    if field.primary_key and field.auto_increment:
                        setattr(record, field_name, cursor.lastrowid)
                inserted_count += 1

            connection.commit()
            print(f"{inserted_count} records inserted successfully!")
            return inserted_count
        except Exception:
            connection.rollback()
            raise
        finally:
            db.close()

# --------------------------------------BULK UPDATE--------------------------------------

    @classmethod
    def bulk_update(cls, records, fields):
        if not records:
            return 0
        if not fields:
            raise ValueError("Provide fields to update")
        primary_key = None
        for field_name, field in cls._fields.items():
            if field.primary_key:
                primary_key = field_name
                break
        if primary_key is None:
            raise ValueError("No primary key defined")
        for field_name in fields:
            if field_name not in cls._fields:
                raise ValueError(f"Unknown field: {field_name}")
            if cls._fields[field_name].primary_key:
                raise ValueError("Cannot update primary key")
            
        db = Database()
        connection = db.connect()

        updated_count = 0

        try:
            for record in records:
                if not isinstance(record, cls):
                    raise TypeError(
                        "All records must be instances of the model"
                    )
                record_id = record.__dict__.get(primary_key)
                if record_id is None:
                    raise ValueError("Record has no primary key")
                now = datetime.now()
                for field_name, field in cls._fields.items():
                    if isinstance(field, DateTimeField) and field.auto_now:
                        setattr(record, field_name, now)
                record.validate()
                updates = []
                values = []
                for field_name in fields:
                    value = record.__dict__.get(field_name)
                    field = cls._fields[field_name]
                    if value is None and not field.nullable:
                        raise ValueError(
                            f"{field_name} cannot be NULL"
                        )
                    if isinstance(value, bool):
                        value = int(value)
                    elif isinstance(value, (date, datetime)):
                        value = value.isoformat()
                    updates.append(f'"{field_name}" = ?')
                    values.append(value)
                values.append(record_id)
                sql = f"""
                UPDATE "{cls._table_name}"
                SET {", ".join(updates)}
                WHERE "{primary_key}" = ?
                """
                cursor = connection.execute(sql, values)

                if cursor.rowcount > 0:
                    updated_count += cursor.rowcount
            connection.commit()

            print(f"{updated_count} records updated successfully!")
            return updated_count

        except Exception:
            connection.rollback()
            raise
        finally:
            db.close()


    # RETRIEVE ALL RECORDS

    @classmethod
    def all(cls):
        sql = f'SELECT * FROM "{cls._table_name}"'
        db = Database()
        connection = db.connect()
        try:
            cursor = connection.execute(sql)
            records = cursor.fetchall()
            results = []
            for record in records:
                data = dict(zip(cls._fields.keys(), record))
                for field_name, field in cls._fields.items():
                    if field.__class__.__name__ == "BooleanField":
                        data[field_name] = (
                            bool(data[field_name])
                            if data[field_name] is not None
                            else None
                        )
                obj = cls(**data)
                results.append(obj)
            return results
        finally:
            db.close()

    # GET ONE RECORD

    @classmethod
    def get(cls, record_id):
        primary_key = None
        for field_name, field in cls._fields.items():
            if field.primary_key:
                primary_key = field_name
                break
        if primary_key is None:
            raise ValueError("No primary key defined")
        sql = f"""
        SELECT * FROM "{cls._table_name}"
        WHERE "{primary_key}" = ?
        """
        db = Database()
        connection = db.connect()
        try:
            cursor = connection.execute(sql, (record_id,))
            record = cursor.fetchone()
            if record is None:
                return None
            data = dict(zip(cls._fields.keys(), record))
            for field_name, field in cls._fields.items():
                if field.__class__.__name__ == "BooleanField":
                    if data[field_name] is not None:
                        data[field_name] = bool(data[field_name])
            return cls(**data)
        finally:
            db.close()


    # FILTER RECORDS

    @classmethod
    def filter(cls, condition="AND", **kwargs):
        if not kwargs:
            return cls.all()
        condition = condition.upper()
        if condition not in ("AND", "OR"):
            raise ValueError("Condition must be AND or OR")
        conditions = []
        values = []
        for field_name, value in kwargs.items():
            if field_name not in cls._fields:
                raise ValueError(f"Unknown field: {field_name}")
            conditions.append(f'"{field_name}" = ?')
            if isinstance(value, bool):
                value = int(value)
            elif isinstance(value, (date, datetime)):
                value = value.isoformat()
            values.append(value)
        where_clause = f" {condition} ".join(conditions)
        sql = f"""
        SELECT * FROM "{cls._table_name}"
        WHERE {where_clause}
        """
        db = Database()
        connection = db.connect()
        try:
            cursor = connection.execute(sql, values)
            records = cursor.fetchall()
            results = []
            for record in records:
                data = dict(zip(cls._fields.keys(), record))
                for field_name, field in cls._fields.items():
                    if field.__class__.__name__ == "BooleanField":
                        if data[field_name] is not None:
                            data[field_name] = bool(data[field_name])
                results.append(cls(**data))
            return results
        finally:
            db.close()

    # UPDATE RECORD

    def update(self, **kwargs):
        if not kwargs:
            return self
        primary_key = None
        for field_name, field in self._fields.items():
            if field.primary_key:
                primary_key = field_name
                break
        if primary_key is None:
            raise ValueError("No primary key defined")
        record_id = self.__dict__.get(primary_key)
        if record_id is None:
            raise ValueError("Save the record before updating")
        for field_name in kwargs:
            if field_name not in self._fields:
                raise ValueError(f"Unknown field: {field_name}")
            if self._fields[field_name].primary_key:
                raise ValueError("Cannot update primary key")

        # Automatically update timestamp fields
        now = datetime.now()

        for field_name, field in self._fields.items():
            if isinstance(field, DateTimeField) and field.auto_now:
                kwargs[field_name] = now

        # Validate complete updated data
        updated_data = {**self.__dict__, **kwargs}
        candidate = self.__class__(**updated_data)
        candidate.validate()

        updates = []
        values = []

        for field_name, value in kwargs.items():
            if isinstance(value, bool):
                value = int(value)
            elif isinstance(value, (date, datetime)):
                value = value.isoformat()
            updates.append(f'"{field_name}" = ?')
            values.append(value)
        values.append(record_id)

        sql = f"""
        UPDATE "{self._table_name}"
        SET {", ".join(updates)}
        WHERE "{primary_key}" = ?
        """

        db = Database()
        connection = db.connect()

        try:
            connection.execute(sql, values)
            connection.commit()
            for field_name, value in kwargs.items():
                setattr(self, field_name, value)
            print("Record updated successfully!")
        except Exception:
            connection.rollback()
            raise
        finally:
            db.close()
        return self

    # DELETE RECORD

    def delete(self):
        primary_key = None
        for field_name, field in self._fields.items():
            if field.primary_key:
                primary_key = field_name
                break
        if primary_key is None:
            raise ValueError("No primary key defined")
        record_id = self.__dict__.get(primary_key)
        if record_id is None:
            raise ValueError("Record has no primary key")

        sql = f"""
        DELETE FROM "{self._table_name}"
        WHERE "{primary_key}" = ?
        """

        db = Database()
        connection = db.connect()

        try:
            cursor = connection.execute(sql, (record_id,))
            connection.commit()
            if cursor.rowcount == 0:
                print("Record not found!")
            else:
                print("Record deleted successfully!")
        except Exception:
            connection.rollback()
            raise
        finally:
            db.close()
        return self
    
    # COUNT RECORDS

    @classmethod
    def count(cls):
        sql = f'SELECT COUNT(*) FROM "{cls._table_name}"'

        db = Database()
        connection = db.connect()
        try:
            cursor = connection.execute(sql)
            result = cursor.fetchone()
            return result[0]
        finally:
            db.close()

    # CHECK WHETHER RECORD EXISTS

    @classmethod
    def exists(cls, **kwargs):
        if not kwargs:
            raise ValueError("Provide at least one condition")
        conditions = []
        values = []

        for field_name, value in kwargs.items():
            if field_name not in cls._fields:
                raise ValueError(f"Unknown field: {field_name}")
            conditions.append(f'"{field_name}" = ?')
            if isinstance(value, bool):
                value = int(value)
            elif isinstance(value, (date, datetime)):
                value = value.isoformat()
            values.append(value)
        where_clause = " AND ".join(conditions)

        sql = f"""
        SELECT EXISTS(
            SELECT 1 FROM "{cls._table_name}"
            WHERE {where_clause}
        )
        """

        db = Database()
        connection = db.connect()

        try:
            cursor = connection.execute(sql, values)
            return bool(cursor.fetchone()[0])
        finally:
            db.close()

    # ORDER BY

    @classmethod
    def order_by(cls, field_name, descending=False):
        if field_name not in cls._fields:
            raise ValueError(f"Unknown field: {field_name}")
        direction = "DESC" if descending else "ASC"

        sql = f"""
        SELECT * FROM "{cls._table_name}"
        ORDER BY "{field_name}" {direction}
        """

        db = Database()
        connection = db.connect()

        try:
            cursor = connection.execute(sql)
            records = cursor.fetchall()
            results = []
            for record in records:
                data = dict(zip(cls._fields.keys(), record))
                for name, field in cls._fields.items():
                    if field.__class__.__name__ == "BooleanField":
                        if data[name] is not None:
                            data[name] = bool(data[name])
                results.append(cls(**data))
            return results
        finally:
            db.close()

    # LIMIT AND OFFSET

    @classmethod
    def limit(cls, limit, offset=0):
        if not isinstance(limit, int) or limit <= 0:
            raise ValueError("Limit must be a positive integer")
        if not isinstance(offset, int) or offset < 0:
            raise ValueError("Offset cannot be negative")

        sql = f"""
        SELECT * FROM "{cls._table_name}"
        LIMIT ? OFFSET ?
        """

        db = Database()
        connection = db.connect()
        
        try:
            cursor = connection.execute(sql, (limit, offset))
            records = cursor.fetchall()
            results = []
            for record in records:
                data = dict(zip(cls._fields.keys(), record))
                for name, field in cls._fields.items():
                    if field.__class__.__name__ == "BooleanField":
                        if data[name] is not None:
                            data[name] = bool(data[name])
                results.append(cls(**data))
            return results
        finally:
            db.close()

    # SEARCH RECORDS
    
    @classmethod
    def search(cls, field_name, keyword):
        if field_name not in cls._fields:
            raise ValueError(f"Unknown field: {field_name}")
        if cls._fields[field_name].sql_type != "TEXT":
            raise ValueError(
                "Search is supported only for TEXT fields"
            )
        sql = f"""
        SELECT * FROM "{cls._table_name}"
        WHERE "{field_name}" LIKE ?
        """

        db = Database()
        connection = db.connect()

        try:
            cursor = connection.execute(
                sql,
                (f"%{keyword}%",)
            )
            records = cursor.fetchall()
            results = []
            for record in records:
                data = dict(zip(cls._fields.keys(), record))
                for name, field in cls._fields.items():
                    if field.__class__.__name__ == "BooleanField":
                        if data[name] is not None:
                            data[name] = bool(data[name])
                results.append(cls(**data))
            return results
        finally:
            db.close()

# -----------------------------------------------------------------------------------
    # RELATIONSHIP METHODS
    # HAS MANY

    @classmethod
    def has_many(cls, related_model, foreign_key):
        if foreign_key not in related_model._fields:
            raise ValueError("ForeignKey field not found")
        field = related_model._fields[foreign_key]
        if not isinstance(field, ForeignKey):
            raise ValueError("Field must be a ForeignKey")
        if field.related_model != cls:
            raise ValueError("ForeignKey references another model")
        return HasMany(related_model, foreign_key)

    
    # HAS ONE

    @classmethod
    def has_one(cls, related_model, foreign_key):
        if foreign_key not in related_model._fields:
            raise ValueError("ForeignKey field not found")
        field = related_model._fields[foreign_key]
        if not isinstance(field, ForeignKey):
            raise ValueError("Field must be a ForeignKey")
        if field.related_model != cls:
            raise ValueError("ForeignKey references another model")
        if not field.unique:
            raise ValueError(
                "One-to-One ForeignKey must be unique"
            )
        return OneToOne(related_model, foreign_key)

    # MANY TO MANY

    @classmethod
    def many_to_many(
        cls,
        related_model,
        through_model,
        source_field,
        target_field
    ):
        if source_field not in through_model._fields:
            raise ValueError("Source ForeignKey not found")
        if target_field not in through_model._fields:
            raise ValueError("Target ForeignKey not found")
        source = through_model._fields[source_field]
        target = through_model._fields[target_field]
        if not isinstance(source, ForeignKey):
            raise ValueError("Source must be a ForeignKey")
        if not isinstance(target, ForeignKey):
            raise ValueError("Target must be a ForeignKey")
        if source.related_model != cls:
            raise ValueError("Invalid source model")
        if target.related_model != related_model:
            raise ValueError("Invalid target model")
        return ManyToMany(
            related_model,
            through_model,
            source_field,
            target_field
        )
