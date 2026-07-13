import dataclasses
from typing import Union

from balderhub.data.lib.utils import BaseResponseMessage


@dataclasses.dataclass
class FieldErrorMessage(BaseResponseMessage):
    """
    Represents an error message associated with a specific field.

    This class is used to describe validation errors or issues
    associated with a specified field in a request or response.
    It provides details regarding the field name and the expected
    validation message.
    """
    #: The name or names of the field(s) associated with the error.
    field: Union[list[str], tuple[str]]
    #: The message conveying the details of the expected validation or error.
    expected_message: str

    def __eq__(self, other):
        if self.__class__ != other.__class__:
            return False
        return self.field == other.field and self.expected_message == other.expected_message
