.. _SCHEMAS/GoogleTest-JUnit:

GoogleTest JUnit
################

JUnit XML as written by GoogleTest (``--gtest_output=xml``).

Read by :class:`pyEDAA.Reports.Unittesting.JUnit.GoogleTestJUnit.Document` - see :ref:`UNITTEST/SpecificDataModel/JUnit/Dialect/GoogleTest`.

.. grid:: 2

   .. grid-item::
      :columns: 6

      .. admonition:: Download

         :download:`GoogleTest-JUnit.xsd <../../pyEDAA/Reports/Resources/GoogleTest-JUnit.xsd>`

   .. grid-item::
      :columns: 6

      .. admonition:: Validate a report

         .. code-block:: bash

            xmllint --schema GoogleTest-JUnit.xsd --noout report.xml

.. _SCHEMAS/GoogleTest-JUnit/Diagram:

Diagram
*******

Every type is a box, and an edge leads from a row to the type it refers to; see :external+pyToolSphinx:ref:`how to read
a box <DIR/XMLSchemaGraph/Box>`. The buttons zoom and move the diagram.

.. pytooling:zoom-box::
   :caption: The types of :file:`GoogleTest-JUnit.xsd`.

   .. xmlschema-graph:: ../../pyEDAA/Reports/Resources/GoogleTest-JUnit.xsd
      :direction: left-to-right

.. _SCHEMAS/GoogleTest-JUnit/Source:

Source
******

.. literalinclude:: ../../pyEDAA/Reports/Resources/GoogleTest-JUnit.xsd
   :language: xml
   :linenos:
