import json

from balderhub.http.lib.utils import Response

from .base_parser import BaseParser

class JsonParser(BaseParser):
    """
    Provides functionality for parsing and decoding JSON data.

    This class is designed to handle JSON parsing and encoding tasks.
    It provides the ability to parse JSON data from a response object
    into a dictionary and to encode a dictionary back into JSON format.
    """
    #: The character encoding used for decoding and encoding JSON data.
    ENCODING = 'utf-8'

    @property
    def content_type(self):
        return 'application/json'

    def parse(self, response: Response) -> dict:
        content_as_str = response.content.decode(self.ENCODING)
        return json.loads(content_as_str)

    def decode(self, data: dict) -> bytes:
        return json.dumps(data).encode(self.ENCODING)
