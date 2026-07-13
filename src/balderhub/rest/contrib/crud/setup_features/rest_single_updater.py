from typing import Any

import balderhub.http.lib.scenario_features.client
from balderhub.crud.lib.setup_features.single_updater_feature import ElementContainerTypeT

from balderhub.data.lib.utils import ResponseMessageList, LookupFieldString
from balderhub.http.lib.utils import HttpMethod
from balderhub.rest.lib.utils import parsers
from balderhub.rest.lib.utils.response_messages import StatusCodeResponseMessage, FieldErrorMessage

from ..scenario_features import RestEndpointConfig
from ..utils import field_callbacks
from ..utils.functions import convert_item_mapping_dict




class RestSingleUpdater(balderhub.crud.lib.setup_features.SingleUpdaterFeature):
    """
    This is an auto feature providing functionality for managing and updating (PUT) a single item over a rest
    interface.
    # TODO what is with PATCH???
    """
    #: an instance of REST Endpoint Config that holds configurations and settings related to the specific REST endpoint.
    endpoint_config = RestEndpointConfig()
    #: web session instance to interact with the REST interface
    websession = balderhub.http.lib.scenario_features.client.WebSessionFeature()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._last_response = None
        self._data_to_send = None
        self._unique_identification_value = None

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

    def get_non_fillable_fields(self):
        return self.data_item_type.get_all_fields_for(
            nested=False,
            except_fields=self.endpoint_config.get_single_update_fields()
        )

    def load(self, unique_identification_value: Any, **kwargs):
        self._data_to_send = {}
        self._unique_identification_value = unique_identification_value

    def get_element_container(self) -> ElementContainerTypeT:
        if self._data_to_send is None:
            raise ValueError('specific objects needs to be loaded first')
        return self._data_to_send

    def get_expected_error_message_for_missing_mandatory_field(
            self,
            data: dict[str, Any],
            without_mandatory_field: str
    ) -> ResponseMessageList:
        result = ResponseMessageList()
        result.append(FieldErrorMessage(
            field=LookupFieldString(without_mandatory_field).split_field_keys,
            expected_message="This field may not be null.")
        )
        result.append(StatusCodeResponseMessage(400))
        return result

    def item_mapping(self):
        result = {}

        for cur_field in self.endpoint_config.get_single_update_fields():
            cur_field_keys = LookupFieldString(cur_field).split_field_keys
            result[cur_field] = field_callbacks.FieldFillerCallback(cur_field_keys)

        return convert_item_mapping_dict(result)

    def save(self) -> None:
        if self._data_to_send is None or self._unique_identification_value is None:
            raise ValueError('specific objects needs to be loaded first')

        self._last_response = self.websession.request(
            HttpMethod.PATCH,
            url=str(self.endpoint_config.single_reader_url.fill_parameters(
                unique_identification_value=self._unique_identification_value
            )),
            headers={
                'Content-Type': self.active_parser.content_type,
            },
            data=self.active_parser.decode(self._data_to_send)
        )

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
