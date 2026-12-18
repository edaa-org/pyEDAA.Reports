# ==================================================================================================================== #
#              _____ ____    _        _      ____                       _                                              #
#  _ __  _   _| ____|  _ \  / \      / \    |  _ \ ___ _ __   ___  _ __| |_ ___                                        #
# | '_ \| | | |  _| | | | |/ _ \    / _ \   | |_) / _ \ '_ \ / _ \| '__| __/ __|                                       #
# | |_) | |_| | |___| |_| / ___ \  / ___ \ _|  _ <  __/ |_) | (_) | |  | |_\__ \                                       #
# | .__/ \__, |_____|____/_/   \_\/_/   \_(_)_| \_\___| .__/ \___/|_|   \__|___/                                       #
# |_|    |___/                                        |_|                                                              #
# ==================================================================================================================== #
# Authors:                                                                                                             #
#   Patrick Lehmann                                                                                                    #
#                                                                                                                      #
# License:                                                                                                             #
# ==================================================================================================================== #
# Copyright 2024-2026 Electronic Design Automation Abstraction (EDA²)                                                  #
#                                                                                                                      #
# Licensed under the Apache License, Version 2.0 (the "License");                                                      #
# you may not use this file except in compliance with the License.                                                     #
# You may obtain a copy of the License at                                                                              #
#                                                                                                                      #
#   http://www.apache.org/licenses/LICENSE-2.0                                                                         #
#                                                                                                                      #
# Unless required by applicable law or agreed to in writing, software                                                  #
# distributed under the License is distributed on an "AS IS" BASIS,                                                    #
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.                                             #
# See the License for the specific language governing permissions and                                                  #
# limitations under the License.                                                                                       #
#                                                                                                                      #
# SPDX-License-Identifier: Apache-2.0                                                                                  #
# ==================================================================================================================== #
#
from datetime                                     import timedelta, datetime
from pathlib                                      import Path
from textwrap                                     import dedent
from unittest                                     import TestCase as py_TestCase, mock

from lxml.etree                                   import XMLSchemaParseError

from pyEDAA.Reports.Unittesting                   import TestcaseStatus, TestsuiteStatus, TestsuiteKind, \
                                                         TestsuiteSummary as ut_TestsuiteSummary, \
                                                         Testsuite as ut_Testsuite, Testcase as ut_Testcase
from pyEDAA.Reports.Unittesting.JUnit             import UnittestError, AlreadyInTestsuiteError, \
                                                         DuplicateTestcaseError, Testcase, Testclass, Testsuite, \
                                                         TestsuiteSummary, Document as JUnitDocument
from pyEDAA.Reports.Unittesting.JUnit.PyTestJUnit import Testsuite as PyTestTestsuite

from .                                            import OUTPUT_DIRECTORY


class Instantiation(py_TestCase):
	def test_Testcase(self) -> None:
		tc = Testcase("tc")

		self.assertEqual("tc", tc.Name)
		with self.assertRaises(UnittestError):
			_ = tc.Classname
		self.assertEqual(TestcaseStatus.Unknown, tc.Status)
		self.assertIsNone(tc.Duration)
		self.assertEqual(0, tc.AssertionCount)

	def test_Class(self) -> None:
		cls = Testclass("cls")

		self.assertEqual("cls", cls.Name)
		self.assertEqual("cls", cls.Classname)
		# self.assertEqual(TestcaseStatus.Unknown, cls.Status)
		# self.assertIsNone(cls.Duration)
		self.assertEqual(0, cls.AssertionCount)

	def test_Testsuite(self) -> None:
		ts = Testsuite("ts")

		self.assertEqual("ts", ts.Name)
		self.assertIsNone(ts.Hostname)
		self.assertEqual(TestsuiteStatus.Unknown, ts.Status)
		self.assertIsNone(ts.StartTime)
		self.assertIsNone(ts.Duration)
		self.assertEqual(0, ts.TestcaseCount)
		self.assertEqual(0, ts.AssertionCount)

	def test_TestsuiteSummary(self) -> None:
		tss = TestsuiteSummary("tss")

		self.assertEqual("tss", tss.Name)
		# self.assertIsNone(tss.Hostname)
		self.assertIsNone(tss.StartTime)
		self.assertIsNone(tss.Duration)
		self.assertEqual(0, tss.TestsuiteCount)
		self.assertEqual(0, tss.AssertionCount)


class TestcasesInTestclass(py_TestCase):
	def test_TestcaseConstructor(self) -> None:
		cls = Testclass("cls")
		self.assertEqual(0, cls.TestcaseCount)

		tc1 = Testcase("tc1", parent=cls)
		testcases1 = (tc1,)
		self.assertEqual(1, cls.TestcaseCount)
		self.assertTupleEqual(testcases1, tuple(cls.Testcases.values()))

		tc2 = Testcase("tc2", parent=cls)
		testcases2 = (tc1, tc2)
		self.assertEqual(2, cls.TestcaseCount)
		self.assertTupleEqual(testcases2, tuple(cls.Testcases.values()))

		for testcase in testcases2:
			self.assertEqual(cls, testcase.Parent)

	def test_ClassConstructor(self) -> None:
		tc1 = Testcase("tc1")
		tc2 = Testcase("tc2")
		testcases2 = (tc1, tc2)

		cls = Testclass("cls", testcases=testcases2)
		self.assertEqual(2, cls.TestcaseCount)
		self.assertTupleEqual(testcases2, tuple(cls.Testcases.values()))

		for testcase in testcases2:
			self.assertEqual(cls, testcase.Parent)

	def test_AddTestcase(self) -> None:
		tc1 = Testcase("tc1")
		tc2 = Testcase("tc2")

		testcases1 = (tc1,)
		testcases2 = (tc1, tc2)

		cls = Testclass("cls")
		self.assertEqual(0, cls.TestcaseCount)

		cls.AddTestcase(tc1)
		self.assertEqual(1, cls.TestcaseCount)
		self.assertTupleEqual(testcases1, tuple(cls.Testcases.values()))

		cls.AddTestcase(tc2)
		self.assertEqual(2, cls.TestcaseCount)
		self.assertTupleEqual(testcases2, tuple(cls.Testcases.values()))

		for testcase in testcases2:
			self.assertEqual(cls, testcase.Parent)

	def test_AddTestcases(self) -> None:
		tc1 = Testcase("tc1")
		tc2 = Testcase("tc2")
		tc3 = Testcase("tc3")

		testcases1 = (tc1,)
		testcases23 = (tc2, tc3)
		testcases3 = (tc1, tc2, tc3)

		cls = Testclass("cls")
		self.assertEqual(0, cls.TestcaseCount)

		cls.AddTestcases(testcases1)
		self.assertEqual(1, cls.TestcaseCount)
		self.assertTupleEqual(testcases1, tuple(cls.Testcases.values()))

		cls.AddTestcases(testcases23)
		self.assertEqual(3, cls.TestcaseCount)
		self.assertTupleEqual(testcases3, tuple(cls.Testcases.values()))

		for testcase in testcases3:
			self.assertEqual(cls, testcase.Parent)


class TestclassesInTestsuite(py_TestCase):
	def test_ClassConstructor(self) -> None:
		ts = Testsuite("ts")
		self.assertEqual(0, ts.TestcaseCount)

		cls1 = Testclass("cls1", parent=ts)
		classes1 = (cls1,)
		self.assertEqual(1, ts.TestclassCount)
		self.assertTupleEqual(classes1, tuple(ts.Testclasses.values()))

		cls2 = Testclass("cls2", parent=ts)
		classes2 = (cls1, cls2)
		self.assertEqual(2, ts.TestclassCount)
		self.assertTupleEqual(classes2, tuple(ts.Testclasses.values()))

		for testcase in classes2:
			self.assertEqual(ts, testcase.Parent)

	def test_TestsuiteConstructor(self) -> None:
		cls1 = Testclass("cls1")
		cls2 = Testclass("cls2")
		classes2 = (cls1, cls2)

		ts = Testsuite("ts", testclasses=classes2)
		self.assertEqual(2, ts.TestclassCount)
		self.assertTupleEqual(classes2, tuple(ts.Testclasses.values()))

		for testcase in classes2:
			self.assertEqual(ts, testcase.Parent)

	def test_AddTestcase(self) -> None:
		cls1 = Testclass("cls1")
		cls2 = Testclass("cls2")

		classes1 = (cls1,)
		classes2 = (cls1, cls2)

		ts = Testsuite("ts")
		self.assertEqual(0, ts.TestclassCount)

		ts.AddTestclass(cls1)
		self.assertEqual(1, ts.TestclassCount)
		self.assertTupleEqual(classes1, tuple(ts.Testclasses.values()))

		ts.AddTestclass(cls2)
		self.assertEqual(2, ts.TestclassCount)
		self.assertTupleEqual(classes2, tuple(ts.Testclasses.values()))

		for testcase in classes2:
			self.assertEqual(ts, testcase.Parent)

	def test_AddTestcases(self) -> None:
		cls1 = Testclass("cls1")
		cls2 = Testclass("cls2")
		cls3 = Testclass("cls3")

		classes1 = (cls1,)
		classes23 = (cls2, cls3)
		classes3 = (cls1, cls2, cls3)

		ts = Testsuite("ts")
		self.assertEqual(0, ts.TestclassCount)

		ts.AddTestclasses(classes1)
		self.assertEqual(1, ts.TestclassCount)
		self.assertTupleEqual(classes1, tuple(ts.Testclasses.values()))

		ts.AddTestclasses(classes23)
		self.assertEqual(3, ts.TestclassCount)
		self.assertTupleEqual(classes3, tuple(ts.Testclasses.values()))

		for testcase in classes3:
			self.assertEqual(ts, testcase.Parent)


class TestcasesInTestsuite(py_TestCase):
	"""Test cases without a class (empty ``classname``) are contained in a test suite directly."""

	def test_TestcaseConstructor(self) -> None:
		ts = Testsuite("ts")
		tc1 = Testcase("tc1", parent=ts)
		tc2 = Testcase("tc2", parent=ts)

		self.assertTupleEqual((tc1, tc2), tuple(ts.Testcases.values()))
		self.assertEqual(2, ts.TestcaseCount)
		self.assertEqual(0, ts.TestclassCount)
		self.assertIs(ts, tc1.Parent)
		self.assertEqual("", tc1.Classname)

	def test_TestsuiteConstructor(self) -> None:
		tc1 = Testcase("tc1")
		tc2 = Testcase("tc2")

		ts = Testsuite("ts", testcases=(tc1, tc2))
		self.assertTupleEqual((tc1, tc2), tuple(ts.Testcases.values()))
		for testcase in (tc1, tc2):
			self.assertIs(ts, testcase.Parent)

	def test_AddTestcase(self) -> None:
		tc1 = Testcase("tc1")
		tc2 = Testcase("tc2")

		ts = Testsuite("ts")
		ts.AddTestcase(tc1)
		ts.AddTestcases((tc2,))

		self.assertTupleEqual((tc1, tc2), tuple(ts.Testcases.values()))
		for testcase in (tc1, tc2):
			self.assertIs(ts, testcase.Parent)

	def test_AddTestcase_AlreadyInHierarchy(self) -> None:
		ts = Testsuite("ts")
		tc = Testcase("tc", parent=Testclass("cls"))

		with self.assertRaises(AlreadyInTestsuiteError) as context:
			ts.AddTestcase(tc)

		self.assertEqual("Testcase 'tc' is already part of a testsuite hierarchy.", str(context.exception))

	def test_AddTestcase_Duplicate(self) -> None:
		ts = Testsuite("ts")
		Testcase("tc", parent=ts)

		with self.assertRaises(DuplicateTestcaseError) as context:
			ts.AddTestcase(Testcase("tc"))

		self.assertEqual("Testsuite already contains a testcase with same name 'tc'.", str(context.exception))

	def test_AddTestcase_None(self) -> None:
		with self.assertRaises(ValueError) as context:
			Testsuite("ts").AddTestcase(None)

		self.assertEqual("Parameter 'testcase' is None.", str(context.exception))

	def test_AddTestcase_WrongType(self) -> None:
		with self.assertRaises(TypeError) as context:
			Testsuite("ts").AddTestcase(Testclass("cls"))

		self.assertEqual("Parameter 'testcase' is not of type 'Testcase'.", str(context.exception))

	def test_AddTestcases_None(self) -> None:
		with self.assertRaises(ValueError) as context:
			Testsuite("ts").AddTestcases(None)

		self.assertEqual("Parameter 'testcases' is None.", str(context.exception))

	def test_AddTestcases_NotIterable(self) -> None:
		with self.assertRaises(TypeError) as context:
			Testsuite("ts").AddTestcases(1)

		self.assertEqual("Parameter 'testcases' is not iterable.", str(context.exception))

	def test_TestsuiteConstructor_NotIterable(self) -> None:
		with self.assertRaises(TypeError) as context:
			_ = Testsuite("ts", testcases=1)

		self.assertEqual("Parameter 'testcases' is not iterable.", str(context.exception))

	def test_TestsuiteConstructor_WrongElementType(self) -> None:
		with self.assertRaises(TypeError) as context:
			_ = Testsuite("ts", testcases=(Testclass("cls"),))

		self.assertEqual("Element of parameter 'testcases' is not of type 'Testcase'.", str(context.exception))

	def test_Parent_WrongType(self) -> None:
		with self.assertRaises(TypeError) as context:
			_ = Testcase("tc", parent=TestsuiteSummary("tss"))

		self.assertEqual("Parameter 'parent' is not of type 'Testclass' or 'Testsuite'.", str(context.exception))

	def test_Aggregate(self) -> None:
		"""Counters and assertions include the test cases without a class."""
		ts = Testsuite("ts")
		Testcase("tc1", status=TestcaseStatus.Skipped, assertionCount=2, parent=ts)
		cls = Testclass("cls", parent=ts)
		Testcase("tc2", status=TestcaseStatus.Passed, assertionCount=3, parent=cls)

		tests, skipped, errored, weak, failed, passed = ts.Aggregate()

		self.assertEqual(2, tests)
		self.assertEqual(1, skipped)
		self.assertEqual(1, passed)
		self.assertEqual(2, ts.TestcaseCount)
		self.assertEqual(5, ts.AssertionCount)


class TestsuiteInTestsuiteSummary(py_TestCase):
	def test_TestsuiteConstructor(self) -> None:
		tss = TestsuiteSummary("tss")
		self.assertEqual(0, tss.TestsuiteCount)

		ts1 = Testsuite("ts1", parent=tss)
		testsuites1 = (ts1,)
		self.assertEqual(1, tss.TestsuiteCount)
		self.assertTupleEqual(testsuites1, tuple(tss.Testsuites.values()))

		ts2 = Testsuite("ts2", parent=tss)
		testsuites2 = (ts1, ts2)
		self.assertEqual(2, tss.TestsuiteCount)
		self.assertTupleEqual(testsuites2, tuple(tss.Testsuites.values()))

		for testsuite in testsuites2:
			self.assertEqual(tss, testsuite.Parent)

	def test_TestsuitesConstructor(self) -> None:
		ts1 = Testsuite("ts1")
		ts2 = Testsuite("ts2")
		testsuites2 = (ts1, ts2)

		tss = TestsuiteSummary("tss", testsuites=testsuites2)
		self.assertEqual(2, tss.TestsuiteCount)
		self.assertTupleEqual(testsuites2, tuple(tss.Testsuites.values()))

		for testsuite in testsuites2:
			self.assertEqual(tss, testsuite.Parent)

	def test_AddTestsuite(self) -> None:
		ts1 = Testsuite("ts1")
		ts2 = Testsuite("ts2")

		testsuites1 = (ts1,)
		testsuites2 = (ts1, ts2)

		tss = TestsuiteSummary("tss")
		self.assertEqual(0, tss.TestsuiteCount)

		tss.AddTestsuite(ts1)
		self.assertEqual(1, tss.TestsuiteCount)
		self.assertTupleEqual(testsuites1, tuple(tss.Testsuites.values()))

		tss.AddTestsuite(ts2)
		self.assertEqual(2, tss.TestsuiteCount)
		self.assertTupleEqual(testsuites2, tuple(tss.Testsuites.values()))

		for testsuite in testsuites2:
			self.assertEqual(tss, testsuite.Parent)

	def test_AddTestsuites(self) -> None:
		ts1 = Testsuite("ts1")
		ts2 = Testsuite("ts2")
		ts3 = Testsuite("ts3")

		testsuites1 = (ts1,)
		testsuites23 = (ts2, ts3)
		testsuites3 = (ts1, ts2, ts3)

		tss = TestsuiteSummary("tss")
		self.assertEqual(0, tss.TestsuiteCount)

		tss.AddTestsuites(testsuites1)
		self.assertEqual(1, tss.TestsuiteCount)
		self.assertTupleEqual(testsuites1, tuple(tss.Testsuites.values()))

		tss.AddTestsuites(testsuites23)
		self.assertEqual(3, tss.TestsuiteCount)
		self.assertTupleEqual(testsuites3, tuple(tss.Testsuites.values()))

		for testsuite in testsuites3:
			self.assertEqual(tss, testsuite.Parent)


class Hierarchy(py_TestCase):
	def test_Simple(self) -> None:
		tss = TestsuiteSummary("tss")
		ts = Testsuite("ts", parent=tss)
		cls1 = Testclass("cls1", parent=ts)
		tc1_1 = Testcase("tc1", parent=cls1)
		tss.Aggregate()

		self.assertEqual(0, tc1_1.AssertionCount)
		self.assertEqual(0, ts.AssertionCount)
		self.assertEqual(0, tss.AssertionCount)
		self.assertEqual(1, ts.Tests)
		self.assertEqual(1, tss.Tests)

		tc2_1 = Testcase("tc2", parent=cls1)
		tss.Aggregate()

		self.assertEqual(2, ts.Tests)
		self.assertEqual(2, tss.Tests)

		cls2 = Testclass("cls2", parent=ts)
		tc3_2 = Testcase("tc3", parent=cls2)
		tc4_2 = Testcase("tc4", parent=cls2)
		tss.Aggregate()

		self.assertEqual(4, ts.Tests)
		self.assertEqual(4, tss.Tests)

	def test_Complex(self) -> None:
		tss = TestsuiteSummary("tss")
		ts1 = Testsuite("ts1", parent=tss)
		cls1 = Testclass("cls1", parent=ts1)
		tc1_1 = Testcase("tc1", parent=cls1)
		tc2_1 = Testcase("tc2", parent=cls1)
		cls2 = Testclass("cls2", parent=ts1)
		tc3_2 = Testcase("tc3", parent=cls2)
		tc4_2 = Testcase("tc4", parent=cls2)
		tss.Aggregate()

		self.assertEqual(4, ts1.Tests)
		self.assertEqual(4, tss.Tests)

		ts2 = Testsuite("ts2", parent=tss)
		cls3 = Testclass("cls1", parent=ts2)
		tc5_3 = Testcase("tc5", parent=cls3)
		tc6_3 = Testcase("tc6", parent=cls3)
		cls4 = Testclass("cls4", parent=ts2)
		tc7_4 = Testcase("tc7", parent=cls4)
		tc8_4 = Testcase("tc8", parent=cls4)
		tss.Aggregate()

		self.assertEqual(4, ts2.Tests)
		self.assertEqual(8, tss.Tests)


class Conversion(py_TestCase):
	def test_TestcaseToTestcase(self) -> None:
		juTC = Testcase("tc", duration=timedelta(seconds=0.023))
		tc = juTC.ToTestcase()

		self.assertEqual("tc", tc.Name)
		self.assertEqual(timedelta(seconds=0.023), tc.TestDuration)

	def test_ClassToTestsuite(self) -> None:
		juC = Testclass("cls")
		ts = juC.ToTestsuite()

		self.assertEqual("cls", ts.Name)
		self.assertEqual(TestsuiteKind.Class, ts.Kind)

	def test_TestsuiteToTestsuite(self) -> None:
		juTS = Testsuite("ts", duration=timedelta(seconds=0.024))
		ts = juTS.ToTestsuite()

		self.assertEqual("ts", ts.Name)
		self.assertEqual(TestsuiteKind.Logical, ts.Kind)
		self.assertEqual(timedelta(seconds=0.024), ts.TotalDuration)

	def test_TestsuiteSummaryToTestsuiteSummary(self) -> None:
		juTSS = TestsuiteSummary("tss", duration=timedelta(seconds=0.025))
		tss = juTSS.ToTestsuiteSummary()

		self.assertEqual("tss", tss.Name)
		self.assertEqual(timedelta(seconds=0.025), tss.TotalDuration)

	def test_FromTestcase(self) -> None:
		tc = ut_Testcase("tc")
		juTC = Testcase.FromTestcase(tc)

		self.assertEqual("tc", juTC.Name)

	def test_FromTestsuite(self) -> None:
		ts = ut_Testsuite("ts")
		juTS = Testsuite.FromTestsuite(ts)

		self.assertEqual("ts", juTS.Name)

	def test_TestsuiteToTestsuite_TestcaseWithoutClass(self) -> None:
		"""A test case without a class belongs to the logical test suite of the unified model."""
		juTS = Testsuite("ts")
		Testcase("tests.unit.Module", status=TestcaseStatus.Skipped, parent=juTS)
		ts = juTS.ToTestsuite()

		self.assertIn("tests.unit.Module", ts.Testcases)
		self.assertEqual(0, len(ts.Testsuites))

	def test_FromTestsuite_TestcaseWithoutClass(self) -> None:
		"""A test case directly in the converted test suite gets the test suite's name as class name."""
		ts = ut_Testsuite("ts")
		ut_Testcase("tests.unit.Module", status=TestcaseStatus.Skipped, parent=ts)
		juTS = Testsuite.FromTestsuite(ts)

		self.assertEqual(0, len(juTS.Testcases))
		self.assertEqual(["ts"], list(juTS.Testclasses))
		self.assertIn("tests.unit.Module", juTS.Testclasses["ts"].Testcases)
		self.assertEqual("ts", juTS.Testclasses["ts"].Testcases["tests.unit.Module"].Classname)

	def test_FromTestsuite_TestcaseWithoutClass_PyTest(self) -> None:
		"""pyTest-JUnit writes a test case directly in the converted test suite without a class, as pytest does."""
		ts = ut_Testsuite("pytest")
		ut_Testcase("tests.unit.Module", status=TestcaseStatus.Skipped, parent=ts)
		juTS = PyTestTestsuite.FromTestsuite(ts)

		self.assertIn("tests.unit.Module", juTS.Testcases)
		self.assertEqual(0, juTS.TestclassCount)
		self.assertEqual("", juTS.Testcases["tests.unit.Module"].Classname)

	def test_FromTestsuiteSummary(self) -> None:
		tss = ut_TestsuiteSummary("tss")
		juTSS = TestsuiteSummary.FromTestsuiteSummary(tss)

		self.assertEqual("tss", juTSS.Name)


class Document(py_TestCase):
	_outputDirectory = OUTPUT_DIRECTORY / "JUnit_Document"

	@classmethod
	def setUpClass(cls):
		print()
		print(f"Cleaning XML files from '{cls._outputDirectory}' ...")
		cls._outputDirectory.mkdir(parents=True, exist_ok=True)
		for file in cls._outputDirectory.glob("*.xml"):
			print(f"  unlinking file: {file}")
			file.unlink()

	def test_Create_WithoutParse(self) -> None:
		zeroTime = timedelta()

		junitExampleFile = Path("tests/data/JUnit/pyAttributes/pytest.pyAttributes.xml")
		doc = JUnitDocument(junitExampleFile)

		self.assertEqual(junitExampleFile, doc.Path)
		self.assertIsNone(doc.AnalysisDuration)
		self.assertIsNone(doc.ModelConversionDuration)

		doc.Analyze()
		self.assertGreater(doc.AnalysisDuration, zeroTime)

		doc.Convert()
		self.assertGreater(doc.ModelConversionDuration, zeroTime)
		self.assertIsInstance(doc.AnalysisDuration, timedelta)
		self.assertIsInstance(doc.ModelConversionDuration, timedelta)

	def test_Create_WithParse(self) -> None:
		zeroTime = timedelta()

		junitExampleFile = Path("tests/data/JUnit/pyAttributes/pytest.pyAttributes.xml")
		doc = JUnitDocument(junitExampleFile, analyzeAndConvert=True)

		self.assertEqual(junitExampleFile, doc.Path)
		self.assertGreater(doc.AnalysisDuration, zeroTime)
		self.assertGreater(doc.ModelConversionDuration, zeroTime)

	def test_Unreadable(self) -> None:
		"""A directory can't be read as a file."""
		directory = Path("tests/data")
		with self.assertRaises(UnittestError) as context:
			_ = JUnitDocument(directory, analyzeAndConvert=True)

		self.assertEqual(f"Couldn't read JUnit XML file '{directory}'.", str(context.exception))
		self.assertIsInstance(context.exception.__cause__, OSError)

	def test_Analyze_SchemaParseError(self) -> None:
		"""The error parsing the XML schema is the cause of the raised exception."""
		junitExampleFile = Path("tests/data/JUnit/pyAttributes/pytest.pyAttributes.xml")
		doc = JUnitDocument(junitExampleFile)

		with mock.patch("pyEDAA.Reports.Unittesting.JUnit.XMLSchema", side_effect=XMLSchemaParseError("broken")):
			with self.assertRaises(UnittestError) as context:
				doc.Analyze()

		self.assertEqual("Error while parsing XML Schema 'Any-JUnit.xsd'.", str(context.exception))
		self.assertIsInstance(context.exception.__cause__, XMLSchemaParseError)

	def test_ReadWrite(self) -> None:
		junitExampleFile = Path("tests/data/JUnit/pyAttributes/pytest.pyAttributes.xml")
		doc = JUnitDocument(junitExampleFile, analyzeAndConvert=True)

		doc.Write(self._outputDirectory / "ReadWrite.xml")

	def test_TestcaseWithoutClass(self) -> None:
		"""pytest writes a skipped test module with an empty ``classname``; it's read and written back as such."""
		inputFile = self._outputDirectory / "TestcaseWithoutClass.xml"
		with inputFile.open("w", encoding="utf-8") as file:
			file.write(dedent("""\
				<?xml version="1.0" encoding="utf-8"?>
				<testsuites name="pytest tests">
				  <testsuite name="pytest" errors="0" failures="0" skipped="1" tests="2" time="0.002"
				             timestamp="2024-10-06T11:28:52.276577+00:00" hostname="localhost">
				    <testcase classname="" name="tests.unit.Skipped" time="0.000">
				      <skipped message="collection skipped">Skipped: needs a tool.</skipped>
				    </testcase>
				    <testcase classname="tests.unit.Cls" name="test_A" time="0.001"/>
				  </testsuite>
				</testsuites>
				"""))

		doc = JUnitDocument(inputFile, analyzeAndConvert=True)
		doc.Aggregate()

		testsuite = doc.Testsuites["pytest"]
		self.assertIn("tests.unit.Skipped", testsuite.Testcases)
		self.assertEqual(TestcaseStatus.Skipped, testsuite.Testcases["tests.unit.Skipped"].Status)
		self.assertEqual(2, doc.TestcaseCount)
		self.assertEqual(1, doc.Skipped)

		summary = doc.ToTestsuiteSummary()
		self.assertIn("tests.unit.Skipped", summary.Testsuites["pytest"].Testcases)

		outputFile = self._outputDirectory / "TestcaseWithoutClass.written.xml"
		doc.Write(outputFile, regenerate=True)
		self.assertIn('<testcase classname="" name="tests.unit.Skipped"', outputFile.read_text(encoding="utf-8"))

	def test_Generate(self) -> None:
		print()
		doc = JUnitDocument(self._outputDirectory / "Generate.xml")
		doc._name = "root"
		doc._startTime = datetime.fromisoformat("2024-02-24T12:12:12+01:00")
		ts1 = Testsuite("ts1", startTime=datetime.fromisoformat("2024-02-24T12:12:12+01:00"))
		cls1 = Testclass("cls1", parent=ts1)
		tc11 = Testcase("tc11", assertionCount=10, duration=timedelta(seconds=0.005), parent=cls1)
		cls2 = Testclass("cls2", parent=ts1)
		tc12 = Testcase("tc12", assertionCount=24, duration=timedelta(seconds=0.859), parent=cls2)
		tc13 = Testcase("tc13", assertionCount=24, duration=timedelta(seconds=0.859), parent=cls2)
		ts2 = Testsuite("ts2", startTime=datetime.fromisoformat("2024-02-24T12:12:13+01:00"))
		cls3 = Testclass("cls3", parent=ts2)
		tc21 = Testcase("tc21", assertionCount=13, duration=timedelta(seconds=3.637), parent=cls3)
		tc22 = Testcase("tc22", assertionCount=48, duration=timedelta(seconds=2.473), parent=cls3)
		cls4 = Testclass("cls4", parent=ts2)
		tc23 = Testcase("tc23", assertionCount=48, duration=timedelta(seconds=2.473), parent=cls4)
		doc.AddTestsuite(ts1)
		doc.AddTestsuite(ts2)
		doc.Aggregate()

		# tree = doc.ToTree()
		# print(tree.Render())

		doc.Write(regenerate=True)
