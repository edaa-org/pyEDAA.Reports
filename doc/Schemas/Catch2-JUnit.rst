.. _SCHEMAS/Catch2-JUnit:

Catch2 JUnit
############

JUnit XML as written by Catch2's JUnit reporter (``--reporter JUnit``).

Read by :class:`pyEDAA.Reports.Unittesting.JUnit.Catch2JUnit.Document` - see
:ref:`UNITTEST/SpecificDataModel/JUnit/Dialect/Catch2`.

.. grid:: 2

   .. grid-item::
      :columns: 6

      .. admonition:: Download

         :download:`Catch2-JUnit.xsd <../../pyEDAA/Reports/Resources/Catch2-JUnit.xsd>`

   .. grid-item::
      :columns: 6

      .. admonition:: Validate a report

         .. code-block:: bash

            xmllint --schema Catch2-JUnit.xsd --noout report.xml

.. _SCHEMAS/Catch2-JUnit/Diagram:

Diagram
*******

Every type is a box, and an edge leads from a row to the type it refers to; see :external+pyToolSphinx:ref:`how to read
a box <DIR/XMLSchemaGraph/Box>`. The buttons zoom and move the diagram.

.. pytooling:zoom-box::
   :caption: The types of :file:`Catch2-JUnit.xsd`.

   .. xmlschema-graph:: ../../pyEDAA/Reports/Resources/Catch2-JUnit.xsd
      :direction: left-to-right

.. _SCHEMAS/Catch2-JUnit/Source:

Source
******

.. literalinclude:: ../../pyEDAA/Reports/Resources/Catch2-JUnit.xsd
   :language: xml
   :linenos:
