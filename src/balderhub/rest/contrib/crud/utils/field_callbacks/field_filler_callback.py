import datetime
from typing import Any, Union

import balderhub.crud.lib.utils.field_callbacks
from balderhub.crud.lib.utils import UNSET
from balderhub.crud.lib.utils.field_callbacks.base_field_callback import CallbackElementObjectT
from balderhub.data.lib.scenario_features import AbstractDataItemRelatedFeature
from balderhub.data.lib.utils import LookupFieldString, SingleDataItem


class FieldFillerCallback(balderhub.crud.lib.utils.field_callbacks.FieldFillerCallback):
    """
    Handles filling and unsetting fields for callback-based operations.

    This class provides mechanisms to dynamically fill field values in
    response to callback operations, as well as to unset existing field
    values.
    """
    def __init__(self, keys: Union[tuple, list], *args, **kwargs):
        """
        Initializes an instance with a set of keys and additional parameters.

        :param keys: A tuple or list representing the (nested) dictionary field names this filler callback should
                     write
        """
        super().__init__(*args, **kwargs)
        self._request_keys = keys

    def _fill_in(self, feature: AbstractDataItemRelatedFeature, abs_field_name: LookupFieldString,
                 element_object: CallbackElementObjectT, field_value_to_fill: Any, already_filled_data: dict[str, Any],
                 **kwargs) -> Any:
        item = element_object

        val_to_fill = field_value_to_fill
        if isinstance(val_to_fill, datetime.date):
            # TODO
            val_to_fill = val_to_fill.strftime('%Y-%m-%d')

        expected_type = feature.data_item_type.get_field_data_type(abs_field_name)
        if issubclass(expected_type, SingleDataItem):
            val_to_fill = val_to_fill['id']  # TODO don't assume id is pk always!
        if issubclass(expected_type, list):
            inner_list_type = feature.data_item_type.get_element_type_for_list(abs_field_name)
            if issubclass(inner_list_type, SingleDataItem):
                val_to_fill = [elem['id'] for elem in val_to_fill]  # TODO don't assume id is pk always!

        for part_key in self._request_keys[:-1]:
            if part_key not in item:
                item[part_key] = {}
            item = item[part_key]

        item[self._request_keys[-1]] = val_to_fill

        return val_to_fill

    def _unset_field(self, feature: AbstractDataItemRelatedFeature, abs_field_name: LookupFieldString,
                     element_object: CallbackElementObjectT, already_filled_data: dict[str, Any], **kwargs) -> Any:
        item = element_object
        for field_key_part in self._request_keys[:-1]:
            if isinstance(item, dict) and field_key_part in item:
                item = item[field_key_part]
            else:
                # not necessary to unset something
                return UNSET

        last_key = self._request_keys[-1]
        item[last_key] = None
        return UNSET
