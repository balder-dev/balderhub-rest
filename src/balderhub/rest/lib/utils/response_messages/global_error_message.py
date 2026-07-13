import dataclasses

from balderhub.data.lib.utils import BaseResponseMessage


@dataclasses.dataclass
class GlobalErrorMessage(BaseResponseMessage):
    """
    Represents a global error message with standardized structure.

    This class is used to encapsulate and provide a format for global error messages
    provided by a rest response.
    """
    #: The error message represented as a string.
    message: str

    def __eq__(self, other):
        if self.__class__ != other.__class__:
            return False
        return super().__eq__(other)
