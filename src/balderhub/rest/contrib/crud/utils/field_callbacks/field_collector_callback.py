from typing import Any, Union

import balderhub.crud.lib.utils.field_callbacks
from balderhub.crud.lib.utils.field_callbacks.base_field_callback import CallbackElementObjectT
from balderhub.data.lib.scenario_features import AbstractDataItemRelatedFeature
from balderhub.data.lib.utils import LookupFieldString, SingleDataItem


class FieldCollectorCallback(balderhub.crud.lib.utils.field_callbacks.FieldCollectorCallback):
    """
    Callback class for collecting field values based on provided keys.

    This class is responsible for traversing and extracting field values from the internal
    element object based on a specified key hierarchy. It supports handling simple data
    types, nested lists, and transforming field values into specific target types.
    """
    def __init__(self, keys: Union[tuple, list], *args, **kwargs):
        """
        Initializes an instance with a set of keys and additional parameters.

        :param keys: A tuple or list representing the (nested) dictionary field names this collector callback should
                     read
        """
        super().__init__(*args, **kwargs)
        self._request_keys = keys

    def _collect_field_value(self, feature: AbstractDataItemRelatedFeature, abs_field_name: LookupFieldString,
                             element_object: CallbackElementObjectT, already_collected_data: dict[str, Any],
                             **kwargs) -> Any:
        item = element_object # TODO handle multiple nested lists too!
        for field_key_part in self._request_keys:
            item = item[field_key_part]

        expected_type = feature.data_item_type.get_field_data_type(abs_field_name)

        if issubclass(expected_type, SingleDataItem):
            result = expected_type.create_non_definable()
            result.id = item
            return result

        if issubclass(expected_type, list):
            inner_list_type = feature.data_item_type.get_element_type_for_list(abs_field_name)
            if issubclass(inner_list_type, SingleDataItem):
                result = []
                for list_elem in item:
                    new_item =inner_list_type.create_non_definable()
                    new_item.id = list_elem
                    result.append(new_item)
                return result

        return item
