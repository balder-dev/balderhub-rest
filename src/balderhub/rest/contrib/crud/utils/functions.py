from typing import Any, Union

from balderhub.crud.lib.utils.field_callbacks import Nested, FieldCollectorCallback, FieldFillerCallback
from balderhub.data.lib.utils.functions import convert_field_lookups_to_dict_structure


# TODO move this function into CRUD
def convert_item_mapping_dict(
        item_mapping_as_flat_dict: dict[str, Any]
) -> dict[str, Union[Nested, FieldCollectorCallback, FieldFillerCallback]]:
    """
    Converts a flat dictionary of item mappings into a nested dictionary structure. Each key-value pair in the input
    dictionary is processed and reorganized into a hierarchical structure that represents nested objects. The final
    result maps the original keys to either nested structures or callable objects depending on the data.

    :param item_mapping_as_flat_dict: A dictionary where the keys represent a flat structure and the values may contain
        various types, including callable objects or nested structures.
    :return: A dictionary where the input's flat key-value pairs are reorganized and nested. Keys map to values which
        can be instances of Nested, FieldCollectorCallback, or FieldFillerCallback, depending on the input data.
    :raises TypeError: If the provided `item_mapping_as_flat_dict` is not of type `dict`.
    """
    if not isinstance(item_mapping_as_flat_dict, dict):
        raise TypeError(f'an dict was expected - {item_mapping_as_flat_dict} given')
    nested_dict = convert_field_lookups_to_dict_structure({str(k): v for k, v in item_mapping_as_flat_dict.items()})

    def convert_dict(dict_to_convert):

        if not isinstance(dict_to_convert, dict):
            return dict_to_convert

        cur_result = {}
        for key, value in dict_to_convert.items():
            cur_result[key] = convert_dict(value)
        return Nested(**cur_result)

    return {k: convert_dict(v) for k, v in nested_dict.items()}
