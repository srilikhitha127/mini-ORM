
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from miniorm.exceptions import (  # pyright: ignore[reportMissingImports]
    ORMError,
    ValidationError,
    DoesNotExist,
    MultipleObjectsReturned,
    DatabaseError
)


def test_custom_exceptions():

    assert issubclass(ValidationError, ORMError)
    assert issubclass(DoesNotExist, ORMError)
    assert issubclass(MultipleObjectsReturned, ORMError)
    assert issubclass(DatabaseError, ORMError)
