from urllib.parse import parse_qsl, urlencode

from balderhub.http.lib.utils import Response

from .base_parser import BaseParser


class FormParser(BaseParser):
    """
    Provides functionality for parsing and decoding URL-encoded form data.

    This class is designed to handle form data parsing and encoding tasks.
    It provides the ability to parse URL-encoded form data from a response
    object into a dictionary and to encode a dictionary back into the
    URL-encoded form format.
    """
    #: The character encoding used for decoding and encoding form data.
    ENCODING = 'utf-8'

    @property
    def content_type(self):
        return 'application/x-www-form-urlencoded'

    def parse(self, response: Response) -> dict:
        content_as_str = response.content.decode(self.ENCODING)
        return dict(parse_qsl(content_as_str, keep_blank_values=True, strict_parsing=True))

    def decode(self, data: dict) -> bytes:
        return urlencode(data).encode(self.ENCODING)
