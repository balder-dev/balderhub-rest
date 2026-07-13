import balderhub.data
from balderhub.data.lib.utils.auto_feature_factory import AutoFeatureFactory
from balderhub.data.lib.utils.single_data_item import SingleDataItem

from ..rest_single_creator import RestSingleCreator


class AutoRestSingleCreatorFactory(AutoFeatureFactory):
    """
    Factory for creating data-item bounded setup-based config-feature :class:`SingleCreatorFeature`
    """

    @classmethod
    def _define_class(cls, data_item_cls: type[SingleDataItem], **kwargs) -> type[RestSingleCreator]:

        @balderhub.data.register_for_data_item(data_item_cls)
        class AutoRestSingleCreator(RestSingleCreator):
            """inner factory-created feature class"""

        return AutoRestSingleCreator
