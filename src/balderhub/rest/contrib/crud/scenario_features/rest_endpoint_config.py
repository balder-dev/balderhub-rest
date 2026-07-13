import decimal
import datetime
from typing import Union, Callable

from balderhub.data.lib.scenario_features.abstract_data_item_related_feature import AbstractDataItemRelatedFeature
from balderhub.data.lib.utils import LookupFieldString
from balderhub.url.lib.utils import Url

from balderhub.rest.lib.utils import parsers


class RestEndpointConfig(AbstractDataItemRelatedFeature):
    """
    Configuration for REST endpoints related to a specific data item type.

    This class provides configurations and utility methods for interacting
    with REST API endpoints associated with a particular data item type. It
    allows to specify URLs for various REST operations (e.g., read, update,
    delete), obtaining lists of available fields for different views, and
    determining type conversion callbacks for field values.
    """
    @property
    def supported_parsers(self):
        """
        Provides a list of supported parsers available for processing.

        This property retrieves a list of parsers that are expected to be
        available within this rest api endpoint.

        :return: A list of parser classes supported by this endpoint.
        """
        return [parsers.JsonParser, parsers.FormParser, parsers.MultipartParser]

    @property
    def _multiple_items_url(self):
        """
        :return: the endpoint url for interacting with multiple items of this endpoint type
        """
        raise NotImplementedError()

    @property
    def _single_item_url(self):
        """
        :return: the endpoint url for interacting with a single item of this endpoint type
        """
        raise NotImplementedError()

    @property
    def multiple_reader_url(self) -> Url:
        """
        Provides the URL for multiple reader items.

        This property defines the URL designated for reading multiple
        items of this endpoint at once.

        :return: The URL for accessing multiple reader items.
        """
        return self._multiple_items_url

    @property
    def single_create_url(self) -> Url:
        """
        Gets the URL for single-item creation.

        This property retrieves the URL used for creating a single item
        with this data item type.

        :return: The URL for creating a single item.
        """
        return self._multiple_items_url

    @property
    def single_reader_url(self) -> Url:
        """
        :return: Gets the URL for requesting a SINGLE READ for this endpoint.
        """
        return self._single_item_url

    @property
    def single_update_url(self) -> Url:
        """
        :return: Gets the URL for requesting a SINGLE UPDATE for this endpoint.
        """
        return self._single_item_url

    @property
    def single_delete_url(self) -> Url:
        """
        :return: Gets the URL for requesting a SINGLE DELETION for this endpoint.
        """
        return self._single_item_url

    @property
    def write_date_format(self):
        """the format string for dates displayed in the admin interface"""
        return '%Y-%m-%d'

    @property
    def write_datetime_format(self):
        """the format string for date and time displayed in the admin interface."""
        return '%Y-%m-%d %H:%M:%S.%f'

    def _get_all_relevant_fields(self, except_fields: list[str] = None):
        result = []
        for cur_field in self.data_item_type.get_all_fields_for(nested=False, except_fields=except_fields):
            result.append(cur_field)

        return result

    def get_multiple_read_fields(self) -> list[LookupFieldString]:
        """
        Provides the list of field names, representing the fields that are expected to be visible within the
        multiple-read view (list view) of the endpoint
        """
        return self._get_all_relevant_fields()

    def get_single_read_fields(self) -> list[LookupFieldString]:
        """
        Provides the list of field names, representing the fields that are expected to be visible within the
        single-read view (detail view) of the endpoint
        """
        return self._get_all_relevant_fields()

    def get_single_create_fields(self) -> list[LookupFieldString]:
        """
        Provides the list of field names, representing the fields that are expected to be visible within the
        single create view (adding new item over detail view) of the endpoint
        """
        return self._get_all_relevant_fields(except_fields=['id'])

    def get_single_update_fields(self) -> list[LookupFieldString]:
        """
        Provides the list of field names, representing the fields that are expected to be writable within the
        update view (detail view) of the endpoint
        """
        return self._get_all_relevant_fields(except_fields=['id'])

    def get_collector_type_convertion_cb(self, for_field: Union[LookupFieldString, str]) -> Union[Callable, None]:
        """
        Determines and provides a type conversion callback function for a given field,
        based on its specified data type. This function supports type conversion for basic
        data types, including strings, numbers, dates, and lists of these types, allowing
        custom processing of values as required for specific fields.

        :param for_field: The field for which to determine the type conversion callback.
            It can be of type `LookupFieldString` or `str`.

        :return: A callable function capable of converting input data to the expected type,
            or `None` if no conversion is necessary or possible for the specified type. Can
            directly be used for field-callbacks within item-mapping.
        """
        def make_type_convert_cb_for_list(subtype):
            cb_for_elem = make_type_convert_cb(subtype)
            if cb_for_elem:
                # only if there exists a convert-cb
                return lambda list_value: [cb_for_elem(elem) for elem in list_value]
            return None

        def make_type_convert_cb(type_):
            if issubclass(type_, str):
                return None
            if issubclass(type_, (int, float, decimal.Decimal)):
                return lambda val_as_str: type_(val_as_str) if val_as_str is not None else None
            if issubclass(type_, (datetime.date,)):
                return lambda val_as_str: datetime.datetime.strptime(val_as_str, self.write_date_format).date() \
                    if val_as_str is not None else None
            if issubclass(type_, datetime.datetime):
                return lambda val_as_str: datetime.datetime.strptime(val_as_str, self.write_datetime_format) \
                    if val_as_str is not None else None

            # do nothing for other types
            return None

        expected_type = self.data_item_type.get_field_data_type(for_field)

        if issubclass(expected_type, list):
            expected_subtype = self.data_item_type.get_element_type_for_list(for_field)
            return make_type_convert_cb_for_list(expected_subtype)

        return make_type_convert_cb(expected_type)
