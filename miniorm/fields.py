
class Field:
    def __init__(
        self,
        primary_key=False,
        nullable=True,
        unique=False,
        default=None,
        auto_increment=False
    ):
        self.primary_key = primary_key
        self.nullable = nullable
        self.unique = unique
        self.default = default
        self.auto_increment = auto_increment
        self.name = None


class IntegerField(Field):
    sql_type = "INTEGER"


class StringField(Field):
    sql_type = "TEXT"


class BooleanField(Field):
    sql_type = "INTEGER"


class RealField(Field):
    sql_type = "REAL"


class DateField(Field):
    sql_type = "TEXT"


class DateTimeField(Field):
    sql_type = "TEXT"

    def __init__(self, auto_now_add=False, auto_now=False, **kwargs):
        super().__init__(**kwargs)
        self.auto_now_add = auto_now_add
        self.auto_now = auto_now


class ForeignKey(Field):
    sql_type = "INTEGER"

    def __init__(self, related_model, to_field="id", **kwargs):
        super().__init__(**kwargs)
        self.related_model = related_model
        self.to_field = to_field
