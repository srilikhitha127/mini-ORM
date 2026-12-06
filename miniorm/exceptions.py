
class ORMError(Exception):
    pass


class ValidationError(ORMError):
    pass


class DoesNotExist(ORMError):
    pass


class MultipleObjectsReturned(ORMError):
    pass


class DatabaseError(ORMError):
    pass
