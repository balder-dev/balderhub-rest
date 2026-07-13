from balderhub.http.lib.utils import Response

from .base_parser import BaseParser


class MultipartParser(BaseParser):
    """
    Provides functionality for parsing and decoding multipart form data.

    This class is designed to handle multipart form data parsing and encoding
    tasks. It provides the ability to parse ``multipart/form-data`` content
    from a response object into a dictionary and to encode a dictionary back
    into the multipart form data format.
    """
    #: The character encoding used for decoding and encoding multipart form data.
    ENCODING = 'utf-8'

    #: The boundary that is used for separating the individual form fields.
    BOUNDARY = 'balderhub-rest-boundary'

    @property
    def content_type(self):
        return f'multipart/form-data; boundary={self.BOUNDARY}'

    # pylint: disable-next=too-many-locals
    def parse(self, response: Response) -> dict:
        content = response.content

        # determine the boundary from the first line of the content
        first_line_end = content.find(b'\r\n')
        if first_line_end == -1 or not content.startswith(b'--'):
            raise ValueError('can not determine the boundary of the multipart content')
        boundary = content[2:first_line_end]

        delimiter = b'--' + boundary
        body = content.rstrip(b'\r\n')
        if not body.endswith(delimiter + b'--'):
            raise ValueError('multipart content does not end with a closing boundary')

        data = {}
        parts = body[:-len(delimiter + b'--')].split(delimiter + b'\r\n')
        for part in parts:
            if not part:
                continue
            headers_as_bytes, _, value_as_bytes = part.partition(b'\r\n\r\n')
            name = None
            for header_line in headers_as_bytes.decode(self.ENCODING).split('\r\n'):
                header_name, _, header_value = header_line.partition(':')
                if header_name.strip().lower() != 'content-disposition':
                    continue
                for disposition_param in header_value.split(';'):
                    param_name, _, param_value = disposition_param.strip().partition('=')
                    if param_name == 'name':
                        name = param_value.strip('"')
            if name is None:
                raise ValueError('found a multipart part without a `name` in its content-disposition header')
            data[name] = value_as_bytes.rstrip(b'\r\n').decode(self.ENCODING)
        return data

    def decode(self, data: dict) -> bytes:
        parts = []
        for name, value in data.items():
            parts.append(f'--{self.BOUNDARY}\r\n'
                         f'Content-Disposition: form-data; name="{name}"\r\n'
                         f'\r\n'
                         f'{value}\r\n')
        return (''.join(parts) + f'--{self.BOUNDARY}--\r\n').encode(self.ENCODING)
