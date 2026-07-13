from typing import Any

import balderhub.http.lib.scenario_features.client
from balderhub.crud.lib.setup_features.single_reader_feature import ElementContainerTypeT
from balderhub.data.lib.utils import LookupFieldString, ResponseMessageList
from balderhub.http.lib.utils import HttpMethod
from balderhub.rest.lib.utils import parsers
from balderhub.rest.lib.utils.response_messages import StatusCodeResponseMessage

from ..scenario_features import RestEndpointConfig
from ..utils import field_callbacks
from ..utils.functions import convert_item_mapping_dict


class RestSingleReader(balderhub.crud.lib.setup_features.SingleReaderFeature):
    """
    This is an auto feature providing single-read (GET) access to rest interfaces.
    """
    #: an instance of REST Endpoint Config that holds configurations and settings related to the specific REST endpoint.
    endpoint_config = RestEndpointConfig()
    #: web session instance to interact with the REST interface
    websession = balderhub.http.lib.scenario_features.client.WebSessionFeature()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._last_response = None

    @property
    def supported_parsers(self):
        """
        Returns the list of supported parsers for this specific feature.

        This property provides a list of parsers that are supported for this
        specific method at the specific endpoint.

        :return: A list of supported parser classes.
        """
        return [parsers.JsonParser, parsers.FormParser, parsers.MultipartParser]

    @property
    def active_parser(self) -> parsers.BaseParser:
        """
        Provides access to the active parser used in the system.

        The active_parser property dynamically determines which parser
        is currently active. The returned parser is always an instance
        of a subclass of `parsers.BaseParser`.

        :returns: The currently active parser instance.
        """
        return parsers.JsonParser() # TODO

    def get_non_collectable_fields(self) -> list[str]:
        return self.data_item_type.get_all_fields_for(
            nested=False,
            except_fields=self.endpoint_config.get_single_read_fields()
        )

    def load(self, unique_identification_value: Any):
        self._last_response = self.websession.request(
            method=HttpMethod.GET,
            url=str(self.endpoint_config.single_reader_url.fill_parameters(
                unique_identification_value=unique_identification_value
            )))

    def get_element_container(self) -> ElementContainerTypeT:
        return self.active_parser.parse(response=self._last_response)

    def item_mapping(self):
        result = {}

        for cur_field in self.endpoint_config.get_single_read_fields():
            type_convert_cb = self.endpoint_config.get_collector_type_convertion_cb(cur_field)
            cur_field = cur_field if isinstance(cur_field, LookupFieldString) else LookupFieldString(cur_field)

            result[cur_field] = field_callbacks.FieldCollectorCallback(
                keys=cur_field.split_field_keys,
                type_convert_cb=type_convert_cb
            )
        return convert_item_mapping_dict(result)

    def get_active_success_messages(self) -> ResponseMessageList:
        responses = ResponseMessageList()
        if self._last_response and self._last_response.status_code == 200:
            responses.append(StatusCodeResponseMessage(status_code=200))  # TODO
        return responses

    def get_active_error_messages(self) -> ResponseMessageList:
        responses = ResponseMessageList()
        if self._last_response and self._last_response.status_code != 200:
            responses.append(StatusCodeResponseMessage(status_code=self._last_response.status_code))  # TODO
        return responses
