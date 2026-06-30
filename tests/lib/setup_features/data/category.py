import balderhub.data
import balderhub.crud.lib.scenario_features
from balderhub.data.lib.utils import NOT_DEFINABLE, LookupFieldString
from balderhub.url.lib.utils import Url

from balderhub.rest.contrib.crud.setup_features import RestEndpointConfig

from tests.lib.utils.data import CategoryDataItem


@balderhub.data.register_for_data_item(CategoryDataItem)
class CategoryRestEndpointConfig(RestEndpointConfig):

    @property
    def base_endpoint_url(self) -> Url:
        return Url(str(self.Server.global_config.rest_root_url) + '/category/')

    def get_multiple_read_fields(self) -> list[str]:
        result = super().get_multiple_read_fields()
        result.remove(LookupFieldString('description'))
        return result

@balderhub.data.register_for_data_item(CategoryDataItem)
class CreateExampleProvider(balderhub.crud.lib.scenario_features.SingleCreateExampleProvider):

    def get_valid_examples(self):
        return [
            self.NamedExample(
                name='New Category',
                data_item=CategoryDataItem(
                    id=NOT_DEFINABLE,
                    name='New Category',
                    description='This is a long text about this new category',
                )
            )
        ]

    def get_invalid_examples(self):
        return []


@balderhub.data.register_for_data_item(CategoryDataItem)
class UpdateFieldExampleProvider(balderhub.crud.lib.scenario_features.SingleUpdateFieldExampleProvider):
    single_example = balderhub.crud.lib.scenario_features.SingleReadExampleProvider()

    def get_valid_new_value_for_field(self, field: str):

        data_item = self.single_example.get_first_valid_example().data_item

        if field in ['name', 'description']:
            return [
                self.NamedExample(
                    name=f'New `{field}`',
                    data_item=data_item,
                    field_name=field,
                    new_field_value="This is a updated value"
                )
            ]
        raise NotImplementedError(f'unexpected field `{field}`')

    def get_invalid_new_value_for_field(self, field: str):

        data_item = self.single_example.get_first_valid_example().data_item

        if field == 'name':
            return [
                #self.NamedExample(
                #    name='Name too long',
                #    data_item=data_item,
                #    field_name=field,
                #    new_field_value="This is a updated value " * 100
                #)
            ]
        if field == 'description':
            return []
        raise NotImplementedError(f'unexpected field `{field}`')
