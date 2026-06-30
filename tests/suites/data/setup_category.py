import logging

import balder

import balderhub.crud.lib.setup_features.factories
import balderhub.data.lib.setup_features.factories
import balderhub.http.lib.setup_features.client
import balderhub.rest.contrib.crud.setup_features.factories

from tests.lib.setup_features.basic_data_environment_feature import BasicDataEnvironmentFeature
from tests.lib.setup_features.data import category
from tests.lib.setup_features.global_rest_api_config import GlobalRestApiConfig
from tests.lib.setup_features.user_config import UserConfig

from tests.lib.utils.data import CategoryDataItem

logger = logging.getLogger(__name__)


class SetupCategory(balder.Setup):
    # TODO use base class for this!!

    class Server(balder.Device):
        env = BasicDataEnvironmentFeature()
        initial_data = balderhub.data.lib.setup_features.factories.AutoInitialDataConfigFactory.get_for(CategoryDataItem)()

        rest_global_config = GlobalRestApiConfig()

    @balder.connect(Server, over_connection=balder.Connection)
    class SuperuserClient(balder.Device):

        user = UserConfig()

        websession = balderhub.http.lib.setup_features.client.WebSessionWithRequestsFeature()
        #websession_auth = balderhub.http.contrib.auth.setup_features.client.AuthenticatedByTokenWithinWebsessionFeature()

        admin_model_config = category.CategoryRestEndpointConfig(Server="Server")
        example_create = category.CreateExampleProvider()
        example_update = category.UpdateFieldExampleProvider()
        example_single_read = balderhub.crud.lib.setup_features.factories.AutoSingleReadExampleFactory.get_for(CategoryDataItem)()

        multiple_reader = balderhub.rest.contrib.crud.setup_features.factories.AutoRestMultipleReaderFactory.get_for(CategoryDataItem)()
        single_reader = balderhub.rest.contrib.crud.setup_features.factories.AutoRestSingleReaderFactory.get_for(CategoryDataItem)()
        single_creator = balderhub.rest.contrib.crud.setup_features.factories.AutoRestSingleCreatorFactory.get_for(CategoryDataItem)()
        single_updater = balderhub.rest.contrib.crud.setup_features.factories.AutoRestSingleUpdaterFactory.get_for(CategoryDataItem)()

        multiple_data_with_auth = balderhub.data.lib.setup_features.factories.AutoAccessibleInitialDataConfigFactory.get_for(CategoryDataItem)(Master="Server")

    #@balder.fixture('variation')
    def make_sure_to_be_logged_in(self):
        is_auth = self.SuperuserClient.websession_auth.is_authenticated
        if not is_auth:
            self.SuperuserClient.websession_auth.authenticate()
        yield
        if not is_auth:
            self.SuperuserClient.websession_auth.unauthenticate()
