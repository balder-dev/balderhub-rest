Contrib for ``balderhub-crud``
******************************

For activating this module, you need to install the package like shown below

.. code-block:: none

    >>> pip install balderhub-rest[crud]

Once installed you can use it.

CRUD Feature / REST Integration
===============================

This contribution module connects the generic CRUD testing framework of ``balderhub-crud`` with REST APIs. It ships
everything you need to test CREATE, READ and UPDATE operations of your data items over a REST interface, without
writing the request/response handling yourself:

* **A global API configuration feature** -
  :class:`GlobalRestApiConfig <balderhub.rest.contrib.crud.scenario_features.GlobalRestApiConfig>`, which describes
  where the REST API lives and which parsers (content types) it supports

* **An endpoint configuration feature** -
  :class:`RestEndpointConfig <balderhub.rest.contrib.crud.scenario_features.RestEndpointConfig>`, which describes the
  URLs of a single endpoint and which fields are expected to be readable/writable in the different views

* **Auto setup features** - implementations of the ``balderhub-crud`` setup features
  (:class:`~balderhub.rest.contrib.crud.setup_features.RestSingleReader`,
  :class:`~balderhub.rest.contrib.crud.setup_features.RestSingleCreator`,
  :class:`~balderhub.rest.contrib.crud.setup_features.RestSingleUpdater`,
  :class:`~balderhub.rest.contrib.crud.setup_features.RestMultipleReader`) that already know
  how to send the corresponding HTTP requests and how to interpret the responses

* **Factories** - helper classes that bind the setup features to a specific data item with a single call

This section focuses on the details of the single components and how you can customize them.

The endpoint configuration
--------------------------

Everything in this module is driven by two configuration features.

The :class:`GlobalRestApiConfig <balderhub.rest.contrib.crud.scenario_features.GlobalRestApiConfig>` describes the
API as a whole. You have to provide the ``rest_root_url`` property and can optionally overwrite the
``supported_parsers`` property (by default JSON, form and multipart parsers are supported):

.. code-block:: python

    from balderhub.rest.contrib.crud.scenario_features import GlobalRestApiConfig
    from balderhub.url.lib.utils import Url


    class MyGlobalRestApiConfig(GlobalRestApiConfig):

        @property
        def rest_root_url(self) -> Url:
            return Url('http://localhost:8000/api')

The :class:`RestEndpointConfig <balderhub.rest.contrib.crud.setup_features.RestEndpointConfig>` (setup-feature
version) describes one single endpoint. For every data item you want to test, you provide one subclass and register
it for the data item:

.. code-block:: python

    import balderhub.data
    from balderhub.rest.contrib.crud.setup_features import RestEndpointConfig
    from balderhub.url.lib.utils import Url


    @balderhub.data.register_for_data_item(BookDataItem)
    class BookRestEndpointConfig(RestEndpointConfig):

        @property
        def endpoint_url(self) -> Url:
            return Url(str(self.Server.global_config.rest_root_url) + '/book/')

Only ``endpoint_url`` is mandatory. The setup-feature version of the config resolves everything else automatically:

* the URL for interacting with multiple items (LIST/CREATE) is the ``endpoint_url`` itself
* the URL for interacting with a single item (READ/UPDATE/DELETE) is derived as
  ``endpoint_url + '<int:unique_identification_value>/'``
* the supported parsers are taken from the
  :class:`GlobalRestApiConfig <balderhub.rest.contrib.crud.scenario_features.GlobalRestApiConfig>` that is assigned to
  the mapped ``Server`` vDevice

In addition, the config feature provides a couple of hooks you can overwrite to describe your concrete endpoint:

``get_multiple_read_fields()``
    the fields that are expected inside every element of the list view (multiple-read) response - by default all
    fields of the data item

``get_single_read_fields()``
    the fields that are expected inside the detail view (single-read) response - by default all fields of the data
    item

``get_single_create_fields()`` / ``get_single_update_fields()``
    the fields that are expected to be writable when creating or updating an item - by default all fields of the
    data item except ``id``

All these methods return ``LookupFieldString`` objects. Fields that reference another (nested) data item are
automatically resolved to their ``id`` lookup (for example ``author__id`` for a nested ``author`` field).

For example, if your list serializer only returns a subset of the fields, remove the other fields from the
multiple-read fields:

.. code-block:: python

    from balderhub.data.lib.utils import LookupFieldString


    @balderhub.data.register_for_data_item(BookDataItem)
    class BookRestEndpointConfig(RestEndpointConfig):

        @property
        def endpoint_url(self) -> Url:
            return Url(str(self.Server.global_config.rest_root_url) + '/book/')

        def get_multiple_read_fields(self) -> list[LookupFieldString]:
            result = super().get_multiple_read_fields()
            result.remove(LookupFieldString('author'))
            result.remove(LookupFieldString('summary'))
            return result

.. note::
    There are two ``RestEndpointConfig`` classes: the scenario-feature version
    (:class:`balderhub.rest.contrib.crud.scenario_features.RestEndpointConfig`) that defines the abstract interface
    the setup features work with, and the setup-feature version
    (:class:`balderhub.rest.contrib.crud.setup_features.RestEndpointConfig`) that already implements the common REST
    URL schema and only requires the ``endpoint_url``. Normally you subclass the setup-feature version.

The auto setup features
-----------------------

The setup features implement the abstract CRUD setup features of ``balderhub-crud`` for REST APIs. They combine the
endpoint configuration with a web-session feature (``WebSessionFeature`` from ``balderhub-http``) and take care of
everything the ready-made CRUD scenarios of ``balderhub-crud`` need:

* :class:`~balderhub.rest.contrib.crud.setup_features.RestMultipleReader` - reads all
  objects with a ``GET`` request on the multiple-items URL and expects a list of item objects as response

* :class:`~balderhub.rest.contrib.crud.setup_features.RestSingleReader` - reads a single
  object with a ``GET`` request on the single-item URL

* :class:`~balderhub.rest.contrib.crud.setup_features.RestSingleCreator` - creates a new
  object with a ``POST`` request on the multiple-items URL (expects status code ``201`` on success)

* :class:`~balderhub.rest.contrib.crud.setup_features.RestSingleUpdater` - updates an
  existing object with a ``PATCH`` request on the single-item URL (expects status code ``200`` on success)

All features encode and decode the request/response bodies with their ``active_parser`` (currently the
:class:`JsonParser <balderhub.rest.lib.utils.parsers.JsonParser>`) and report the request result as response messages:
a :class:`StatusCodeResponseMessage <balderhub.rest.lib.utils.response_messages.StatusCodeResponseMessage>` for the
received status code and, for failed create requests,
:class:`FieldErrorMessage <balderhub.rest.lib.utils.response_messages.FieldErrorMessage>` objects for every
field-level error the API returned in its response body (for example ``"This field may not be null."`` with status
code ``400`` for a missing mandatory field).

You can use these features without modification if your API follows the common REST conventions:

.. code-block:: python

    import balder
    import balderhub.http.lib.setup_features.client
    import balderhub.rest.contrib.crud.setup_features.factories as factories


    class SetupBook(balder.Setup):

        class Server(balder.Device):
            rest_global_config = MyGlobalRestApiConfig()

        @balder.connect(Server, over_connection=balder.Connection)
        class Client(balder.Device):
            websession = balderhub.http.lib.setup_features.client.WebSessionWithRequestsFeature()

            rest_global_config = MyGlobalRestApiConfig()
            endpoint_config = BookRestEndpointConfig(Server="Server")

            multiple_reader = factories.AutoRestMultipleReaderFactory.get_for(BookDataItem)()
            single_reader = factories.AutoRestSingleReaderFactory.get_for(BookDataItem)()
            single_creator = factories.AutoRestSingleCreatorFactory.get_for(BookDataItem)()
            single_updater = factories.AutoRestSingleUpdaterFactory.get_for(BookDataItem)()

If you prefer explicit classes (for example because you want to overwrite some behavior), you can subclass the setup
feature yourself instead of using the factory:

.. code-block:: python

    import balderhub.data
    from balderhub.rest.contrib.crud.setup_features import SingleCreatorFeature


    @balderhub.data.register_for_data_item(BookDataItem)
    class BookSingleCreatorFeature(SingleCreatorFeature):
        ...

With these features assigned to your setup device, the ready-made scenarios of ``balderhub-crud``
(``ScenarioSingleRead``, ``ScenarioMultipleRead``, ``ScenarioSingleCreate``, ``ScenarioSingleUpdate``) match
automatically and test the corresponding endpoint operations.

How request payloads are filled and responses are read
------------------------------------------------------

Internally, the setup features build a so-called *item mapping*: for every field of the data item they create a
*field callback* that knows how to write the field value into the request payload or how to read it out of the
parsed response.

For reading (single-read and multiple-read), a
:class:`FieldCollectorCallback <balderhub.rest.contrib.crud.utils.field_callbacks.FieldCollectorCallback>` is created
per field. It navigates through the parsed response object along the lookup path of the field (for example
``author__first_name`` reads ``response['author']['first_name']``) and optionally converts the raw value with a
type-convert callback - out of the box, ``date`` and ``datetime`` values are parsed from their string representation.

For writing (single-create and single-update), a
:class:`FieldFillerCallback <balderhub.rest.contrib.crud.utils.field_callbacks.FieldFillerCallback>` is created per
field. It writes the field value into the request payload dictionary under the configured key path and applies the
necessary conversions:

* ``date``/``datetime`` values are serialized to the given format strings within the endpoint config (see properties
  :meth:`balderhub.rest.contrib.crud.scenario_features.RestEndpointConfig.write_date_format` and
  :meth:`balderhub.rest.contrib.crud.scenario_features.RestEndpointConfig.write_datetime_format`)
* nested fields will be resolved and placed into the dictionary like specified (per default, the data item structure is
  used for nested fields)
* unsetting a field writes ``None`` into the payload

Because response bodies of REST APIs are usually nested structures, the flat field mapping is converted into a
nested mapping with
:func:`convert_item_mapping_dict <balderhub.rest.contrib.crud.utils.functions.convert_item_mapping_dict>`, which
groups all lookups that share a common prefix into ``Nested`` containers.

Parsers and content types
-------------------------

The features do not talk to the wire format directly, they use *parsers* (see
:mod:`balderhub.rest.lib.utils.parsers`) that encapsulate the encoding/decoding of a specific content type:

* :class:`JsonParser <balderhub.rest.lib.utils.parsers.JsonParser>` - ``application/json``
* :class:`FormParser <balderhub.rest.lib.utils.parsers.FormParser>` - ``application/x-www-form-urlencoded``
* :class:`MultipartParser <balderhub.rest.lib.utils.parsers.MultipartParser>` - ``multipart/form-data``

Every setup feature announces the parsers it supports via its ``supported_parsers`` property and selects the parser
that is used for the requests via its ``active_parser`` property. The endpoint configuration inherits the supported
parsers from the global API configuration, but you can restrict them per endpoint by overwriting the
``supported_parsers`` property in your endpoint config or setup feature subclass.

Customizing for non-default APIs
--------------------------------

If your API does not follow the default conventions the auto features assume, you can overwrite the corresponding
hooks in your own subclasses:

* **different URL schema** - overwrite ``_single_item_url`` / ``_multiple_items_url`` (or the specific
  ``single_reader_url``, ``single_create_url``, ``single_update_url``, ``single_delete_url``,
  ``multiple_reader_url`` properties) in your endpoint config if, for example, your API uses a different lookup than
  the numeric ``unique_identification_value``

* **different field names** - overwrite the ``get_*_fields()`` methods of the endpoint config or provide your own
  ``item_mapping()`` in a setup feature subclass if the payload keys differ from the data item field names

* **different content type** - overwrite ``active_parser`` in a setup feature subclass to use the
  :class:`FormParser <balderhub.rest.lib.utils.parsers.FormParser>` or
  :class:`MultipartParser <balderhub.rest.lib.utils.parsers.MultipartParser>` instead of JSON

* **different success/error semantics** - overwrite ``get_active_success_messages()`` /
  ``get_active_error_messages()`` (or ``get_expected_error_message_for_missing_mandatory_field()``) in a setup
  feature subclass if your API uses other status codes or error message formats

API for CRUD Contribution
=========================


CRUD Scenario Features
----------------------

.. autoclass:: balderhub.rest.contrib.crud.scenario_features.GlobalRestApiConfig
    :members:

.. autoclass:: balderhub.rest.contrib.crud.scenario_features.RestEndpointConfig
    :members:


CRUD Setup Features
-------------------

.. autoclass:: balderhub.rest.contrib.crud.setup_features.RestEndpointConfig
    :members:

.. autoclass:: balderhub.rest.contrib.crud.setup_features.RestMultipleReader
    :members:

.. autoclass:: balderhub.rest.contrib.crud.setup_features.RestSingleCreator
    :members:

.. autoclass:: balderhub.rest.contrib.crud.setup_features.RestSingleReader
    :members:

.. autoclass:: balderhub.rest.contrib.crud.setup_features.RestSingleUpdater
    :members:

CRUD Setup Features Factories
-----------------------------

.. autoclass:: balderhub.rest.contrib.crud.setup_features.factories.AutoRestMultipleReaderFactory
    :members:

.. autoclass:: balderhub.rest.contrib.crud.setup_features.factories.AutoRestSingleCreatorFactory
    :members:

.. autoclass:: balderhub.rest.contrib.crud.setup_features.factories.AutoRestSingleReaderFactory
    :members:

.. autoclass:: balderhub.rest.contrib.crud.setup_features.factories.AutoRestSingleUpdaterFactory
    :members:

Field Callbacks
---------------

.. autoclass:: balderhub.rest.contrib.crud.utils.field_callbacks.FieldCollectorCallback
    :members:


.. autoclass:: balderhub.rest.contrib.crud.utils.field_callbacks.FieldFillerCallback
    :members:


CRUD Utility Functions
----------------------

.. autofunction:: balderhub.rest.contrib.crud.utils.functions.convert_item_mapping_dict

