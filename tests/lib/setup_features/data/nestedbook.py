import balderhub.data

import balderhub.crud.lib.scenario_features
from balderhub.url.lib.utils import Url

from balderhub.rest.contrib.crud.setup_features import RestEndpointConfig

from tests.lib.utils.data import BookDataItem


@balderhub.data.register_for_data_item(BookDataItem)
class BookRestEndpointConfig(RestEndpointConfig):

    @property
    def base_endpoint_url(self) -> Url:
        return Url(str(self.Server.global_config.rest_root_url) + '/nestedbook/')

    def get_multiple_read_fields(self) -> list[str]:
        # use nested fields
        return BookDataItem.get_all_fields_for(
            nested=True,
            except_fields=['categories']  # TODO nested lists not supported yet
        )

    def get_single_read_fields(self) -> list[str]:
        # use nested fields
        return BookDataItem.get_all_fields_for(
            nested=True,
            except_fields=['categories']  # TODO nested lists not supported yet
        )
