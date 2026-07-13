import balder
from balderhub.url.lib.utils import Url

from balderhub.rest.contrib.crud import scenario_features


class RestEndpointConfig(scenario_features.RestEndpointConfig):
    """
    Represents the configuration for a REST endpoint.

    This class is designed to serve as a base configuration for REST API
    endpoints, providing properties related to supported parsers, endpoint
    URLs, and internal URL handling for single or multiple items.

    This setup level implementation can be used when the global rest configuration feature
    :class:`~balderhub.rest.contrib.crud.scenario_features.GlobalRestApiConfig`
    is used by a remote vDevice.
    """
    class Server(balder.VDevice):
        """VDevice providing the global rest configuration"""
        global_config = scenario_features.GlobalRestApiConfig()

    @property
    def supported_parsers(self):
        return self.Server.global_config.supported_parsers

    @property
    def base_endpoint_url(self) -> Url:
        """
        :return: returns the specific base url of the endpoint
        """
        raise NotImplementedError

    @property
    def _multiple_items_url(self) -> Url:
        return self.base_endpoint_url

    @property
    def _single_item_url(self) -> Url:
        return Url(self.base_endpoint_url.as_string() + '<int:unique_identification_value>/')
