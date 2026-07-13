from abc import ABC, abstractmethod
from balderhub.http.lib.utils.response import Response


class BaseParser(ABC):
    """
    This parser object converts the request and response into an object like
    data object.
    """

    @property
    @abstractmethod
    def content_type(self) -> str:
        """
        :return: The HTTP content type as a string this parser describes
        """
        raise NotImplementedError

    @abstractmethod
    def parse(self, response: Response) -> dict:
        """
        Parses the provided response and extracts information in the form of a dictionary.

        This method should be implemented to handle the logic for transforming the data contained
        in the `response` object into a structured format. The specific implementation details
        depend on the data format of `response`.

        :param response: The response object containing the data to be parsed.
        :return: A dictionary containing the parsed and structured data extracted from the
            response.
        """
        raise NotImplementedError

    @abstractmethod
    def decode(self, data: dict) -> bytes:
        """
        Decodes the provided dictionary into a ``bytes`` object using a specific decoding
        logic implemented by subclasses.

        This method must be implemented by any subclass of the current class. The
        subclass should define the logic to transform the input dictionary into a
        bytes object.

        :param data: Dictionary containing input data to be decoded.
        :return: Decoded bytes object resulting from the transformation of the input dictionary.
        """
        raise NotImplementedError
