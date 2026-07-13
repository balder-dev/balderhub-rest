from typing import Union

import balderhub.http.lib.scenario_features.client
from balderhub.crud.lib.setup_features.multiple_reader_feature import ElementListItemContainerTypeT
from balderhub.data.lib.utils import LookupFieldString, ResponseMessageList
from balderhub.http.lib.utils import HttpMethod, Response
from balderhub.rest.lib.utils import parsers
from balderhub.rest.lib.utils.response_messages import StatusCodeResponseMessage

from ..scenario_features import RestEndpointConfig
from ..utils import field_callbacks
from ..utils.functions import convert_item_mapping_dict


class RestMultipleReader(balderhub.crud.lib.setup_features.MultipleReaderFeature):
    """
    This is an auto feature providing functionality for handling multiple read operations
    within the rest interface.
    """
    #: an instance of REST Endpoint Config that holds configurations and settings related to the specific REST endpoint.
    endpoint_config = RestEndpointConfig()
    #: web session instance to interact with the REST interface
    websession = balderhub.http.lib.scenario_features.client.WebSessionFeature()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self._last_response: Union[Response, None] = None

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

    def load(self):
        response = self.websession.request(HttpMethod.GET, self.endpoint_config.multiple_reader_url)
        assert response.status_code == 200, response.status_code
        self._last_response = response

    def get_list_item_element_container(self) -> list[ElementListItemContainerTypeT]:
        if self._last_response is None:
            raise ValueError('no response received yet')
        result = self.active_parser.parse(response=self._last_response)
        assert isinstance(result, list), f"parsed result is not a list: `{result}`"
        return result

    def item_mapping(self):

        result = {}
        for cur_field in self.endpoint_config.get_multiple_read_fields():
            type_convert_cb = self.endpoint_config.get_collector_type_convertion_cb(cur_field)

            cur_field = cur_field if isinstance(cur_field, LookupFieldString) else LookupFieldString(cur_field)
            result[cur_field] = field_callbacks.FieldCollectorCallback(
                keys=cur_field.split_field_keys,
                type_convert_cb=type_convert_cb
            )
        return convert_item_mapping_dict(result)

    def get_non_collectable_fields(self):
        return self.data_item_type.get_all_fields_for(
            nested=False,
            except_fields=self.endpoint_config.get_multiple_read_fields()
        )

    def get_active_success_messages(self) -> ResponseMessageList:
        responses = ResponseMessageList()
        if self._last_response and self._last_response.status_code == 200:
            responses.append(StatusCodeResponseMessage(status_code=200))
        return responses

    def get_active_error_messages(self) -> ResponseMessageList:
        responses = ResponseMessageList()
        if self._last_response and self._last_response.status_code != 200:
            responses.append(StatusCodeResponseMessage(status_code=self._last_response.status_code))
        return responses
