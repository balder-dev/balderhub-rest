Examples
********

This section walks through a complete example: testing the REST API of a small *bookstore* application. The API
provides an endpoint ``/api/book/`` that supports listing, reading, creating and updating books. We will create a
data environment that describes the server data, configure the REST endpoint, provide example data for the CRUD
scenarios and finally assemble everything into a Balder setup.

Create a Data Environment
=========================

This is a short overview how you can create a data environment. Please refer to the
`balderhub-data documentation <https://hub.balder.dev/projects/data>`_ for more details.

A data environment describes the data your test expects on the server side. It works with so called *data items*,
which are simple typed classes that describe one record of your model.

.. code-block:: python

    # file `lib/utils/data/book_data_item.py`
    from typing import Optional
    import datetime

    from balderhub.data.lib.utils import SingleDataItem

    from .author_data_item import AuthorDataItem
    from .category_data_item import CategoryDataItem


    class BookDataItem(SingleDataItem):
        id: int
        title: str
        author: AuthorDataItem
        categories: list[CategoryDataItem]
        isbn: str
        summary: Optional[str]
        publication_date: Optional[datetime.date]
        price: Optional[float]
        pages: Optional[int]

        def get_unique_identification(self):
            return self.id

As you can see, data items can reference each other. The ``author`` field holds another data item and the
``categories`` field holds a list of data items - exactly like a ``ForeignKey`` or a ``ManyToMany`` relation of the
database model.

The data environment itself is a feature that derives from
:class:`balderhub.data.lib.scenario_features.DataEnvironmentFeature`. You have to implement the ``load_data()`` method,
in which you add all data items that exist on the server:

.. code-block:: python

    # file `lib/setup_features/basic_data_environment_feature.py`
    import balderhub.data.lib.scenario_features

    from tests.lib.utils.data import AuthorDataItem


    class BasicDataEnvironmentFeature(balderhub.data.lib.scenario_features.DataEnvironmentFeature):

        def load_data(self):
            self._add_data([
                AuthorDataItem(id=1, first_name='Jane', last_name='Austen'),
                AuthorDataItem(id=2, first_name='Charles', last_name='Dickens'),
                ...
            ])


Use the CRUD Feature Factories for testing REST Operations
==========================================================

The real power of this package is its integration with ``balderhub-crud``. Instead of writing your own tests for
CREATE, READ and UPDATE operations, you can use the ready-made scenarios of ``balderhub-crud`` and only provide the
configuration for your models.

The setup features :class:`balderhub.rest.contrib.crud.setup_features.RestMultipleReader`,
:class:`balderhub.rest.contrib.crud.setup_features.RestSingleCreator`,
:class:`balderhub.rest.contrib.crud.setup_features.RestSingleReader` and
:class:`balderhub.rest.contrib.crud.setup_features.RestSingleUpdater` already provide a full implementation for
common api architectures. Feel free to overwrite the functionality if necessary.

Configure the global API and the endpoint
------------------------------------------

First you have to describe your API. The global configuration defines the root URL of your REST API (and optionally
the supported parsers - by default JSON, form and multipart are enabled):

.. code-block:: python

    # file `lib/setup_features/global_rest_api_config.py`
    import balderhub.url.lib.utils
    import balderhub.rest.contrib.crud.scenario_features


    class GlobalRestApiConfig(balderhub.rest.contrib.crud.scenario_features.GlobalRestApiConfig):

        @property
        def rest_root_url(self) -> balderhub.url.lib.utils.Url:
            return balderhub.url.lib.utils.Url("http://localhost:8000/api")

For every data item you want to test, you provide a
:class:`RestEndpointConfig <balderhub.rest.contrib.crud.setup_features.RestEndpointConfig>` subclass. It defines the
endpoint URL and which fields are readable/writable in the different views. Don't forget to register it for your
data item with the ``@balderhub.data.register_for_data_item(..)`` decorator - this allows the factories (see below)
to find the configuration automatically:

.. code-block:: python

    # file `lib/setup_features/data/book.py`
    import balderhub.data
    from balderhub.data.lib.utils import LookupFieldString
    from balderhub.url.lib.utils import Url

    from balderhub.rest.contrib.crud.setup_features import RestEndpointConfig

    from tests.lib.utils.data import BookDataItem


    @balderhub.data.register_for_data_item(BookDataItem)
    class BookRestEndpointConfig(RestEndpointConfig):

        @property
        def endpoint_url(self) -> Url:
            return Url(str(self.Server.global_config.rest_root_url) + '/book/')

        def get_multiple_read_fields(self) -> list[str]:
            # the list view of our API does not return all fields - remove the ones
            # that are not part of the multiple-read (list) response
            result = super().get_multiple_read_fields()
            result.remove(LookupFieldString('author'))
            result.remove(LookupFieldString('summary'))
            result.remove(LookupFieldString('categories'))
            result.remove(LookupFieldString('pages'))
            return result

By default the field lists (``get_multiple_read_fields()``, ``get_single_read_fields()``,
``get_single_create_fields()`` and ``get_single_update_fields()``) contain all fields of the data item. Overwrite the
corresponding method whenever your API exposes only a subset of the fields in a specific view.

Provide example data
--------------------

The CRUD scenarios need concrete examples they can send to the server. For CREATE operations you implement a
:class:`SingleCreateExampleProvider <balderhub.crud.lib.scenario_features.SingleCreateExampleProvider>`, which
returns valid (and optionally invalid) example data items. Note that you can reference other data items from the
data environment (for example the author or the categories of the new book) by accessing the environment feature
through a :class:`~balder.VDevice`:

.. code-block:: python

    # file `lib/setup_features/data/book.py`
    import balder
    import balderhub.data
    import balderhub.crud.lib.scenario_features
    from balderhub.data.lib.utils import NOT_DEFINABLE

    from tests.lib.setup_features.basic_data_environment_feature import BasicDataEnvironmentFeature
    from tests.lib.utils.data import BookDataItem, CategoryDataItem, AuthorDataItem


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

The special value ``NOT_DEFINABLE`` marks fields that can not be provided by the client (like the ``id``, which is
assigned by the server).

For UPDATE operations you implement a
:class:`SingleUpdateFieldExampleProvider <balderhub.crud.lib.scenario_features.SingleUpdateFieldExampleProvider>`.
It is asked field-by-field for valid and invalid new values:

.. code-block:: python

    # file `lib/setup_features/data/book.py`
    @balderhub.data.register_for_data_item(BookDataItem)
    class UpdateFieldExampleProvider(balderhub.crud.lib.scenario_features.SingleUpdateFieldExampleProvider):
        single_example = balderhub.crud.lib.scenario_features.SingleReadExampleProvider()

        def get_valid_new_value_for_field(self, field: str):
            data_item = self.single_example.get_first_valid_example().data_item
            if field == 'title':
                return [
                    self.NamedExample(
                        name='New title',
                        data_item=data_item,
                        field_name=field,
                        new_field_value="An updated book title"
                    )
                ]
            ...

        def get_invalid_new_value_for_field(self, field: str):
            data_item = self.single_example.get_first_valid_example().data_item
            if field == 'title':
                return [
                    self.NamedExample(
                        name='Title too long',
                        data_item=data_item,
                        field_name=field,
                        new_field_value="way too long " * 100
                    )
                ]
            ...

.. note::
    You can reuse these example configuration features for other CRUD feature implementations, like GUI testing or
    desktop application testing if that makes sense for your specific test requirement.

For READ operations you usually don't need to write anything yourself - the
``AutoSingleReadExampleFactory`` of ``balderhub-crud`` can generate a read example provider directly from your data
environment (see the setup below).

Assemble the setup
------------------

Now everything comes together in a Balder setup. The setup consists of a ``Server`` device (holding the data
environment and the global configuration) and a client device that communicates with the server over HTTP. The
factories of this package (``AutoRestMultipleReaderFactory``, ``AutoRestSingleReaderFactory``,
``AutoRestSingleCreatorFactory`` and ``AutoRestSingleUpdaterFactory``) create ready-to-use setup feature classes for
your data item with a single ``get_for(..)`` call:

.. code-block:: python

    # file `suites/data/setup_book.py`
    import balder

    import balderhub.crud.lib.setup_features.factories
    import balderhub.data.lib.setup_features.factories
    import balderhub.http.lib.setup_features.client
    import balderhub.rest.contrib.crud.setup_features.factories as rest_factories

    from tests.lib.setup_features.data import book
    from tests.lib.setup_features.basic_data_environment_feature import BasicDataEnvironmentFeature
    from tests.lib.setup_features.global_rest_api_config import GlobalRestApiConfig
    from tests.lib.utils.data import BookDataItem


    class SetupBook(balder.Setup):

        class Server(balder.Device):
            env = BasicDataEnvironmentFeature()
            initial_data = balderhub.data.lib.setup_features.factories.AutoInitialDataConfigFactory.get_for(BookDataItem)()

            #: global REST API configuration (server side)
            rest_global_config = GlobalRestApiConfig()

        @balder.connect(Server, over_connection=balder.Connection)
        class Client(balder.Device):
            websession = balderhub.http.lib.setup_features.client.WebSessionWithRequestsFeature()

            # the endpoint configuration and the example providers from above
            endpoint_config = book.BookRestEndpointConfig(Server="Server")
            example_create = book.CreateExampleProvider(Server='Server')
            example_update = book.UpdateFieldExampleProvider()
            example_single_read = balderhub.crud.lib.setup_features.factories.AutoSingleReadExampleFactory.get_for(BookDataItem)()

            # the auto-generated REST CRUD setup features of this package
            multiple_reader = rest_factories.AutoRestMultipleReaderFactory.get_for(BookDataItem)()
            single_reader = rest_factories.AutoRestSingleReaderFactory.get_for(BookDataItem)()
            single_creator = rest_factories.AutoRestSingleCreatorFactory.get_for(BookDataItem)()
            single_updater = rest_factories.AutoRestSingleUpdaterFactory.get_for(BookDataItem)()

            multiple_data_with_auth = balderhub.data.lib.setup_features.factories.AutoAccessibleInitialDataConfigFactory.get_for(BookDataItem)(Master="Server")

Note how the factories only need the data item class - they look up the registered
``RestEndpointConfig`` (that we registered with ``@balderhub.data.register_for_data_item(BookDataItem)``) and bind
everything automatically. If your API deviates from the default behaviour, you can always subclass the setup
features (:class:`RestMultipleReader <balderhub.rest.contrib.crud.setup_features.RestMultipleReader>`,
:class:`RestSingleReader <balderhub.rest.contrib.crud.setup_features.RestSingleReader>`,
:class:`RestSingleCreator <balderhub.rest.contrib.crud.setup_features.RestSingleCreator>` and
:class:`RestSingleUpdater <balderhub.rest.contrib.crud.setup_features.RestSingleUpdater>`) directly and overwrite
the relevant methods instead of using the factories.

Activate the ready-made scenarios
---------------------------------

The last step is to activate the scenarios you want to run. Since the scenarios are already implemented in
``balderhub-crud``, it is enough to import them somewhere inside your test directory - Balder will collect them
automatically and match them against your setup:

.. code-block:: python

    # file `suites/data/scenario_balderhub.py`
    from balderhub.crud.scenarios import (
        ScenarioSingleRead,
        ScenarioMultipleRead,
        ScenarioSingleUpdate,
        ScenarioSingleCreate,
    )

That's it. Now you can run your tests:

.. code-block:: none

    >>> balder

Balder matches the imported scenarios with your ``SetupBook``, resolves all variations and executes the CRUD tests
against your REST API - listing books, reading a single book, creating the example book and updating the individual
fields, all without writing a single test method yourself.
