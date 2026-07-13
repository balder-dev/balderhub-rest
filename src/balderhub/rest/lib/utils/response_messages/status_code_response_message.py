from balderhub.data.lib.utils import BaseResponseMessage


class StatusCodeResponseMessage(BaseResponseMessage):
    """
    Represents a response message that describes a returned status code.

    This class is used to encapsulate a response message containing a status code.
    """
    def __init__(self, status_code: int):
        """
        :param status_code: The status code represented by this response message.
        """
        self._status_code = status_code

    def __eq__(self, other):
        if self.__class__ != other.__class__:
            return False
        return self.status_code == other.status_code

    def __str__(self):
        return f"{self.__class__.__name__}<{self._status_code}>"

    @property
    def status_code(self) -> int:
        """
        :return: The status code represented by this response message.
        """
        return self._status_code
