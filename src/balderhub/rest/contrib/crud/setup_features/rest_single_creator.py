from typing import Any

import balderhub.http.lib.scenario_features.client
from balderhub.crud.lib.setup_features.single_creator_feature import ElementContainerTypeT
from balderhub.data.lib.utils import ResponseMessageList, LookupFieldString
from balderhub.http.lib.utils import HttpMethod
from balderhub.rest.lib.utils import parsers
from balderhub.rest.lib.utils.response_messages import StatusCodeResponseMessage, FieldErrorMessage

from ..scenario_features import RestEndpointConfig
from ..utils import field_callbacks
from ..utils.functions import convert_item_mapping_dict


class RestSingleCreator(balderhub.crud.lib.setup_features.SingleCreatorFeature):
    """
    This is an auto feature providing functionality for creating (POST) a single data item via rest interface.
    """
    #: an instance of REST Endpoint Config that holds configurations and settings related to the specific REST endpoint.
    endpoint_config = RestEndpointConfig()
    #: web session instance to interact with the REST interface
    websession = balderhub.http.lib.scenario_features.client.WebSessionFeature()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self._data_to_send = None
        self._response = None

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

    def load(self, **kwargs) -> None:
        self._data_to_send = {}

    def get_element_container(self) -> ElementContainerTypeT:
        return self._data_to_send

    def get_non_fillable_fields(self) -> list[str]:
        return self.data_item_type.get_all_fields_for(
            nested=False,
            except_fields=self.endpoint_config.get_single_create_fields()
        )

    def get_expected_default_values_for_fields(self) -> dict[str, Any]:
        return {}  # TODO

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

        for cur_field in self.endpoint_config.get_single_create_fields():
            result[cur_field] = field_callbacks.FieldFillerCallback(LookupFieldString(cur_field).split_field_keys)

        return convert_item_mapping_dict(result)

    def save(self) -> None:
        self._response = self.websession.request(
            HttpMethod.POST,
            url=self.endpoint_config.single_create_url,
            headers={
                'Content-Type': self.active_parser.content_type,
            },
            data=self.active_parser.decode(self._data_to_send)
        )

    def get_active_success_messages(self) -> ResponseMessageList:
        responses = ResponseMessageList()
        if self._response and self._response.status_code == 201:
            responses.append(StatusCodeResponseMessage(status_code=201))
        return responses

    def get_active_error_messages(self) -> ResponseMessageList:
        msgs = ResponseMessageList()
        if self._response and self._response.status_code != 201:
            msgs.append(StatusCodeResponseMessage(status_code=self._response.status_code))

            # TODO clean up and make more common usable
            for key, msg_list in self.active_parser.parse(self._response).items():
                for msg_text in msg_list:
                    msgs.append(FieldErrorMessage(
                        field=LookupFieldString(key).split_field_keys,
                        expected_message=msg_text)
                    )
        return msgs
