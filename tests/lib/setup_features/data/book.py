import balder
import balderhub.data

import balderhub.crud.lib.scenario_features
from balderhub.data.lib.utils import NOT_DEFINABLE, LookupFieldString
from balderhub.url.lib.utils import Url

from balderhub.rest.contrib.crud.setup_features import RestEndpointConfig

from tests.lib.setup_features.basic_data_environment_feature import BasicDataEnvironmentFeature

from tests.lib.utils.data import BookDataItem, CategoryDataItem, AuthorDataItem


@balderhub.data.register_for_data_item(BookDataItem)
class BookRestEndpointConfig(RestEndpointConfig):

    @property
    def base_endpoint_url(self) -> Url:
        return Url(str(self.Server.global_config.rest_root_url) + '/book/')

    def get_multiple_read_fields(self) -> list[str]:
        result = super().get_multiple_read_fields()
        result.remove(LookupFieldString('author'))
        result.remove(LookupFieldString('summary'))
        result.remove(LookupFieldString('categories'))
        result.remove(LookupFieldString('pages'))
        return result

    def get_single_create_fields(self) -> list[str]:
        result = super().get_single_create_fields()
        #result.remove(LookupFieldString('categories'))  # TODO
        return result

@balderhub.data.register_for_data_item(BookDataItem)
class CreateExampleProvider(balderhub.crud.lib.scenario_features.SingleCreateExampleProvider):

    class Server(balder.VDevice):
        env = BasicDataEnvironmentFeature()

    def get_valid_examples(self):
        category = self.Server.env.get(CategoryDataItem, 1)
        author = self.Server.env.get(AuthorDataItem, 1)
        return [
            self.NamedExample(
                name='New Book',
                data_item=BookDataItem(
                    id=NOT_DEFINABLE,
                    title='New very nice Book',
                    author=author,
                    categories=[category],
                    isbn='1234567890',
                    summary="This is a very nice book with an interesting content",
                    publication_date=None,
                    price=1.99,
                    pages=123
                )
            )
        ]

    def get_invalid_examples(self):
        return []


@balderhub.data.register_for_data_item(BookDataItem)
class UpdateFieldExampleProvider(balderhub.crud.lib.scenario_features.SingleUpdateFieldExampleProvider):
    single_example = balderhub.crud.lib.scenario_features.SingleReadExampleProvider()

    def get_valid_new_value_for_field(self, field: str):

        data_item = self.single_example.get_first_valid_example().data_item

        if field in ['title', 'author', 'categories', 'isbn', 'summary', 'publication_date', 'price', 'pages']:
            return [
                # TODO
                #self.NamedExample(
                #    name=f'New `{field}`',
                #    data_item=data_item,
                #    field_name=field,
                #    new_field_value="This is a updated value"
                #)
            ]
        raise NotImplementedError(f'unexpected field `{field}`')

    def get_invalid_new_value_for_field(self, field: str):

        data_item = self.single_example.get_first_valid_example().data_item

        if field in ['title', 'author', 'categories', 'isbn', 'summary', 'publication_date', 'price', 'pages']:
            return [
                # TODO
                #self.NamedExample(
                #    name='Name too long',
                #    data_item=data_item,
                #    field_name=field,
                #    new_field_value="This is a updated value " * 100
                #)
            ]
        raise NotImplementedError(f'unexpected field `{field}`')
