.. _SCHEMAS/CTest-JUnit:

CTest JUnit
###########

JUnit XML as written by CTest (``ctest --output-junit``).

Read by :class:`pyEDAA.Reports.Unittesting.JUnit.CTestJUnit.Document` - see :ref:`UNITTEST/SpecificDataModel/JUnit/Dialect/CTest`.

.. grid:: 2

   .. grid-item::
      :columns: 6

      .. admonition:: Download

         :download:`CTest-JUnit.xsd <../../pyEDAA/Reports/Resources/CTest-JUnit.xsd>`

   .. grid-item::
      :columns: 6

      .. admonition:: Validate a report

         .. code-block:: bash

            xmllint --schema CTest-JUnit.xsd --noout report.xml

.. _SCHEMAS/CTest-JUnit/Diagram:

Diagram
*******

Every type is a box, and an edge leads from a row to the type it refers to; see :external+pyToolSphinx:ref:`how to read
a box <DIR/XMLSchemaGraph/Box>`. The buttons zoom and move the diagram.

.. pytooling:zoom-box::
   :caption: The types of :file:`CTest-JUnit.xsd`.

   .. xmlschema-graph:: ../../pyEDAA/Reports/Resources/CTest-JUnit.xsd
      :direction: left-to-right

.. _SCHEMAS/CTest-JUnit/Source:

Source
******

.. literalinclude:: ../../pyEDAA/Reports/Resources/CTest-JUnit.xsd
   :language: xml
   :linenos:
