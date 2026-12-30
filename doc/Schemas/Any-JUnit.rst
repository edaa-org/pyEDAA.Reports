.. _SCHEMAS/Any-JUnit:

Any JUnit
#########

The common denominator of the JUnit XML dialects, read when a file's dialect isn't known.

Read by :class:`pyEDAA.Reports.Unittesting.JUnit.Document` - see :ref:`UNITTEST/SpecificDataModel/JUnit/Dialect/AnyJUnit`.

.. grid:: 2

   .. grid-item::
      :columns: 6

      .. admonition:: Download

         :download:`Any-JUnit.xsd <../../pyEDAA/Reports/Resources/Any-JUnit.xsd>`

   .. grid-item::
      :columns: 6

      .. admonition:: Validate a report

         .. code-block:: bash

            xmllint --schema Any-JUnit.xsd --noout report.xml

.. _SCHEMAS/Any-JUnit/Diagram:

Diagram
*******

Every type is a box, and an edge leads from a row to the type it refers to; see :external+pyToolSphinx:ref:`how to read
a box <DIR/XMLSchemaGraph/Box>`. The buttons zoom and move the diagram.

.. pytooling:zoom-box::
   :caption: The types of :file:`Any-JUnit.xsd`.

   .. xmlschema-graph:: ../../pyEDAA/Reports/Resources/Any-JUnit.xsd
      :direction: left-to-right

.. _SCHEMAS/Any-JUnit/Source:

Source
******

.. literalinclude:: ../../pyEDAA/Reports/Resources/Any-JUnit.xsd
   :language: xml
   :linenos:
