.. _SCHEMAS/Nextest-JUnit:

cargo-nextest JUnit
###################

JUnit XML as written by cargo-nextest (``[profile.<name>.junit]`` in :file:`.config/nextest.toml`).

Read by :class:`pyEDAA.Reports.Unittesting.JUnit.NextestJUnit.Document` - see
:ref:`UNITTEST/SpecificDataModel/JUnit/Dialect/nextest`.

.. grid:: 2

   .. grid-item::
      :columns: 6

      .. admonition:: Download

         :download:`Nextest-JUnit.xsd <../../pyEDAA/Reports/Resources/Nextest-JUnit.xsd>`

   .. grid-item::
      :columns: 6

      .. admonition:: Validate a report

         .. code-block:: bash

            xmllint --schema Nextest-JUnit.xsd --noout report.xml

.. _SCHEMAS/Nextest-JUnit/Diagram:

Diagram
*******

Every type is a box, and an edge leads from a row to the type it refers to; see :external+pyToolSphinx:ref:`how to read
a box <DIR/XMLSchemaGraph/Box>`. The buttons zoom and move the diagram.

.. pytooling:zoom-box::
   :caption: The types of :file:`Nextest-JUnit.xsd`.

   .. xmlschema-graph:: ../../pyEDAA/Reports/Resources/Nextest-JUnit.xsd
      :direction: left-to-right

.. _SCHEMAS/Nextest-JUnit/Source:

Source
******

.. literalinclude:: ../../pyEDAA/Reports/Resources/Nextest-JUnit.xsd
   :language: xml
   :linenos:
