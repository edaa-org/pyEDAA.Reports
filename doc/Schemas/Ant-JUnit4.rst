.. _SCHEMAS/Ant-JUnit4:

Ant + JUnit4
############

JUnit XML as written by Ant's ``junit`` task running JUnit 4 tests.

Read by :class:`pyEDAA.Reports.Unittesting.JUnit.AntJUnit4.Document` - see :ref:`UNITTEST/SpecificDataModel/JUnit/Dialect/AntJUnit4`.

.. grid:: 2

   .. grid-item::
      :columns: 6

      .. admonition:: Download

         :download:`Ant-JUnit4.xsd <../../pyEDAA/Reports/Resources/Ant-JUnit4.xsd>`

   .. grid-item::
      :columns: 6

      .. admonition:: Validate a report

         .. code-block:: bash

            xmllint --schema Ant-JUnit4.xsd --noout report.xml

.. _SCHEMAS/Ant-JUnit4/Diagram:

Diagram
*******

Every type is a box, and an edge leads from a row to the type it refers to; see :external+pyToolSphinx:ref:`how to read
a box <DIR/XMLSchemaGraph/Box>`. The buttons zoom and move the diagram.

.. pytooling:zoom-box::
   :caption: The types of :file:`Ant-JUnit4.xsd`.

   .. xmlschema-graph:: ../../pyEDAA/Reports/Resources/Ant-JUnit4.xsd
      :direction: left-to-right

.. _SCHEMAS/Ant-JUnit4/Source:

Source
******

.. literalinclude:: ../../pyEDAA/Reports/Resources/Ant-JUnit4.xsd
   :language: xml
   :linenos:
