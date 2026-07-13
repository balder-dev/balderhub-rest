import balder
import balderhub.url.lib.utils

from balderhub.rest.lib.utils import parsers


class GlobalRestApiConfig(balder.Feature):
    """
    Represents a feature that defines global configuration for REST API handling.

    This class provides properties to retrieve globally supported parsers and
    the base URL for a REST API. It is intended to be subclassed to implement
    specific configurations or behaviors.
    """
    @property
    def supported_parsers(self) -> list[type[parsers.BaseParser]]:
        """
        Provides a list of supported parsers available for processing.

        This property retrieves a list of parsers that are globally available
        within the rest api.

        :return: A list of parser classes supported globally.
        """
        return [parsers.JsonParser, parsers.FormParser, parsers.MultipartParser]

    @property
    def rest_root_url(self) -> balderhub.url.lib.utils.Url:
        """
        The root URL of the REST API.

        This property should be overridden in subclasses to provide the appropriate
        base URL for the REST API.

        :return: The base URL for the REST API.
        """
        raise NotImplementedError()
