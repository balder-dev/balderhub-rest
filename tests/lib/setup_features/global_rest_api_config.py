import os

import balderhub.url.lib.utils
import balderhub.rest.contrib.crud.scenario_features


class GlobalRestApiConfig(balderhub.rest.contrib.crud.scenario_features.GlobalRestApiConfig):

    @property
    def rest_root_url(self) -> balderhub.url.lib.utils.Url:
        host = os.getenv('DJANGO_HOSTNAME', 'localhost')
        return balderhub.url.lib.utils.Url(f"http://{host}:8000/api")
