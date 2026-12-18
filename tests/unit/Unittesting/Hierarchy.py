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
# Copyright 2026-2026 Electronic Design Automation Abstraction (EDA²)                                                  #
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
"""
The test hierarchy of the unified data model, built from the JUnit reports of every example writer.

Each writer has its own convention how a test suite's name and the class names of its test cases relate: pytest writes
one test suite ``pytest`` and the test's module path as class name, Ant, Gradle and OSVVM write one test suite per test
class and repeat its name as class name, Catch2 prefixes the class name with the test suite's name.
"""
from pathlib                                          import Path
from textwrap                                         import dedent
from typing                                           import ClassVar

from pyTooling.Testing                                import Testcase

from pyEDAA.Reports.Unittesting                       import TestsuiteKind, Testsuite as ut_Testsuite
from pyEDAA.Reports.Unittesting.JUnit                 import Document as AnyJUnitDocument
from pyEDAA.Reports.Unittesting.JUnit.AntJUnit4       import Document as AntDocument
from pyEDAA.Reports.Unittesting.JUnit.Catch2JUnit     import Document as Catch2Document
from pyEDAA.Reports.Unittesting.JUnit.CTestJUnit      import Document as CTestDocument
from pyEDAA.Reports.Unittesting.JUnit.GoJUnitReport   import Document as GoJUnitReportDocument
from pyEDAA.Reports.Unittesting.JUnit.GoogleTestJUnit import Document as GoogleTestDocument
from pyEDAA.Reports.Unittesting.JUnit.NextestJUnit    import Document as NextestDocument
from pyEDAA.Reports.Unittesting.JUnit.PyTestJUnit     import Document as PyTestDocument
from pyEDAA.Reports.Unittesting.JUnit.TestLoggerJUnit import Document as TestLoggerDocument

from .                                                import OUTPUT_DIRECTORY


if __name__ == "__main__":  # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


EXAMPLES = Path("tests/data/JUnit/pyEDAA.Reports")


class RoundTripMixin:
	"""
	Classic mixin: read a JUnit report, convert it to the unified data model and back, and compare the class names.

	A plain class (no :class:`~pyTooling.MetaClasses.ExtendedType`), as it's combined with
	:class:`~pyTooling.Testing.Testcase`, which has no ``__slots__``.
	"""

	_documentClass: ClassVar[type[AnyJUnitDocument]]
	_exampleFile:   ClassVar[Path]

	@staticmethod
	def _Classnames(document: AnyJUnitDocument) -> dict[str, list[str]]:
		"""
		Collect the class names of all test cases per test suite.

		:param document: The JUnit document to read the test cases from.
		:returns:        A sorted list of ``<class name>::<test case name>`` per test suite name.
		"""
		classnames = {}
		for testsuiteName, testsuite in document.Testsuites.items():
			testcaseList = [f"{testcase.Classname}::{testcase.Name}" for testcase in testsuite.Testcases.values()]
			for testclass in testsuite.Testclasses.values():
				testcaseList.extend(f"{testcase.Classname}::{testcase.Name}" for testcase in testclass.Testcases.values())

			classnames[testsuiteName] = sorted(testcaseList)

		return classnames

	def test_RoundTrip(self) -> None:
		"""Each test case keeps its class name, when the report is converted to the unified data model and back."""
		outputFile = OUTPUT_DIRECTORY / "Hierarchy" / f"{self.__class__.__name__}.xml"
		outputFile.parent.mkdir(parents=True, exist_ok=True)

		document =        self._documentClass(self._exampleFile, analyzeAndConvert=True)
		writtenDocument = self._documentClass.FromTestsuiteSummary(outputFile, document.ToTestsuiteSummary())
		writtenDocument.Write(regenerate=True, overwrite=True)

		self.assertEqual(
			self._Classnames(document),
			self._Classnames(self._documentClass(outputFile, analyzeAndConvert=True))
		)


class AntSuiteClass(Testcase):
	"""A JUnit 4 suite class: the test suite is the suite class, the class names are the classes it runs."""

	def test_Hierarchy(self) -> None:
		exampleFile = EXAMPLES / "Java-Ant-JUnit4/TEST-my.AllTests.xml"
		summary =     AntDocument(exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["my.AllTests"], list(summary.Testsuites))
		testsuite = summary.Testsuites["my.AllTests"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testcases))
		self.assertEqual(["my"], list(testsuite.Testsuites))

		package = testsuite.Testsuites["my"]
		self.assertIs(TestsuiteKind.Package, package.Kind)
		self.assertEqual([], list(package.Testcases))
		self.assertEqual(["pack"], list(package.Testsuites))

		module = package.Testsuites["pack"]
		self.assertIs(TestsuiteKind.Module, module.Kind)
		self.assertEqual([], list(module.Testcases))
		self.assertEqual(["MyClassTest", "OtherClassTest"], list(module.Testsuites))

		testclass = module.Testsuites["MyClassTest"]
		self.assertIs(TestsuiteKind.Class, testclass.Kind)
		self.assertEqual([], list(testclass.Testsuites))
		self.assertEqual(["testReturnTrue"], list(testclass.Testcases))

		testclass = module.Testsuites["OtherClassTest"]
		self.assertIs(TestsuiteKind.Class, testclass.Kind)
		self.assertEqual([], list(testclass.Testsuites))
		self.assertEqual(["testReturnThree"], list(testclass.Testcases))


class AntTestsuitePerClass(RoundTripMixin, Testcase):
	"""Ant without a suite class writes one test suite per test class and repeats its name as class name."""

	_documentClass = AntDocument
	_exampleFile =   EXAMPLES / "Java-Ant-JUnit4/TEST-my.pack.MyClassTest.xml"

	def test_Hierarchy(self) -> None:
		summary = AntDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["my.pack.MyClassTest"], list(summary.Testsuites))
		testsuite = summary.Testsuites["my.pack.MyClassTest"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(["testReturnTrue"], list(testsuite.Testcases))


class GradleJUnit4(RoundTripMixin, Testcase):
	"""Gradle writes one test suite per test class and repeats its name as class name."""

	_documentClass = AntDocument
	_exampleFile =   EXAMPLES / "Java-Gradle-JUnit4/TEST-my.pack.MyClassTest.xml"

	def test_Hierarchy(self) -> None:
		summary = AntDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["my.pack.MyClassTest"], list(summary.Testsuites))
		testsuite = summary.Testsuites["my.pack.MyClassTest"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(
			["testAbsolute", "testAssumption", "testDivideByZero", "testReturnTrue", "testIgnored", "testReturnFalse"],
			list(testsuite.Testcases)
		)


class GradleJUnit5NestedClass(RoundTripMixin, Testcase):
	"""A nested JUnit 5 class (``@Nested``) is its own test suite, named with the ``$`` of the inner class."""

	_documentClass = AntDocument
	_exampleFile =   EXAMPLES / "Java-Gradle-JUnit5/TEST-my.pack.MyClassTest$Divide.xml"

	def test_Hierarchy(self) -> None:
		summary = AntDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["my.pack.MyClassTest$Divide"], list(summary.Testsuites))
		testsuite = summary.Testsuites["my.pack.MyClassTest$Divide"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(["testDivide()"], list(testsuite.Testcases))


class Catch2(RoundTripMixin, Testcase):
	"""Catch2 prefixes the class name with the test suite's name: ``unit_tests.global``, ``unit_tests.CounterFixture``."""

	_documentClass = Catch2Document
	_exampleFile =   EXAMPLES / "Cpp-Catch2/catch2-junit.xml"

	def test_Hierarchy(self) -> None:
		summary = Catch2Document(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["unit_tests"], list(summary.Testsuites))
		testsuite = summary.Testsuites["unit_tests"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testcases))
		self.assertEqual(["global", "CounterFixture"], list(testsuite.Testsuites))

		testclass = testsuite.Testsuites["global"]
		self.assertIs(TestsuiteKind.Class, testclass.Kind)
		self.assertEqual([], list(testclass.Testsuites))
		self.assertEqual(
			[
				"Init", "Operations", "Operations/Increment", "Operations/Decrement", "Operations/Decrement/Underflow",
				"Failing", "Skipped", "Exception"
			],
			list(testclass.Testcases)
		)

		testclass = testsuite.Testsuites["CounterFixture"]
		self.assertIs(TestsuiteKind.Class, testclass.Kind)
		self.assertEqual([], list(testclass.Testsuites))
		self.assertEqual(["Fixture"], list(testclass.Testcases))


class CTest(RoundTripMixin, Testcase):
	"""CTest names the test suite after the project and writes ``<test suite>.<test>`` of GoogleTest as class name."""

	_documentClass = CTestDocument
	_exampleFile =   EXAMPLES / "Cpp-GoogleTest/ctest.xml"

	def test_Hierarchy(self) -> None:
		summary = CTestDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["(empty)"], list(summary.Testsuites))
		testsuite = summary.Testsuites["(empty)"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testcases))
		self.assertEqual(["Counter"], list(testsuite.Testsuites))

		module = testsuite.Testsuites["Counter"]
		self.assertIs(TestsuiteKind.Module, module.Kind)
		self.assertEqual([], list(module.Testcases))
		self.assertEqual(["Init", "Increment", "Decrement"], list(module.Testsuites))

		for testcaseName in ("Init", "Increment", "Decrement"):
			testclass = module.Testsuites[testcaseName]
			self.assertIs(TestsuiteKind.Class, testclass.Kind)
			self.assertEqual([], list(testclass.Testsuites))
			self.assertEqual([f"Counter.{testcaseName}"], list(testclass.Testcases))


class GoogleTest(RoundTripMixin, Testcase):
	"""GoogleTest writes one test suite per ``TEST`` suite name and repeats it as class name."""

	_documentClass = GoogleTestDocument
	_exampleFile =   EXAMPLES / "Cpp-GoogleTest/gtest.xml"

	def test_Hierarchy(self) -> None:
		summary = GoogleTestDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["Counter"], list(summary.Testsuites))
		testsuite = summary.Testsuites["Counter"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(["Init", "Increment", "Decrement"], list(testsuite.Testcases))


class GoJUnitReport(RoundTripMixin, Testcase):
	"""go-junit-report writes one test suite per Go package and repeats the import path as class name."""

	_documentClass = GoJUnitReportDocument
	_exampleFile =   EXAMPLES / "Go-Test/go-junit-report.xml"

	def test_Hierarchy(self) -> None:
		summary = GoJUnitReportDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		prefix = "github.com/edaa-org/pyEDAA.Reports/examples/Go/testing"
		self.assertEqual([f"{prefix}/counter", f"{prefix}/stack", f"{prefix}/version"], list(summary.Testsuites))

		testsuite = summary.Testsuites[f"{prefix}/counter"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(
			[
				"TestNew", "TestOperations", "TestOperations/Increment", "TestOperations/Decrement",
				"TestOperations/Decrement/Underflow", "TestIncrementFrom", "TestIncrementFrom/start=0",
				"TestIncrementFrom/start=1", "TestIncrementFrom/start=41", "TestFailing", "TestSkipped", "ExampleCounter"
			],
			list(testsuite.Testcases)
		)

		testsuite = summary.Testsuites[f"{prefix}/stack"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(
			["TestPushPop", "TestPushPop/one_item", "TestPushPop/two_items", "TestPushPop/sorted", "TestLen", "TestPopEmpty"],
			list(testsuite.Testcases)
		)

		testsuite = summary.Testsuites[f"{prefix}/version"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual([], list(testsuite.Testcases))


class GoTestsum(RoundTripMixin, Testcase):
	"""gotestsum, read as Any-JUnit: the import path as class name, which contains ``.``, isn't split into packages."""

	_documentClass = AnyJUnitDocument
	_exampleFile =   EXAMPLES / "Go-Test/gotestsum.xml"

	def test_Hierarchy(self) -> None:
		summary = AnyJUnitDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		prefix = "github.com/edaa-org/pyEDAA.Reports/examples/Go/testing"
		self.assertEqual([f"{prefix}/counter", f"{prefix}/stack", f"{prefix}/version"], list(summary.Testsuites))

		for packageName in ("counter", "stack", "version"):
			testsuite = summary.Testsuites[f"{prefix}/{packageName}"]
			self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
			self.assertEqual([], list(testsuite.Testsuites))

		self.assertIn("TestNew", summary.Testsuites[f"{prefix}/counter"].Testcases)
		self.assertIn("TestPushPop/sorted", summary.Testsuites[f"{prefix}/stack"].Testcases)
		self.assertEqual([], list(summary.Testsuites[f"{prefix}/version"].Testcases))


class TestLogger(RoundTripMixin, Testcase):
	"""JunitXml.TestLogger (.NET) names the test suite after the assembly; the namespaces become test suites."""

	_documentClass = TestLoggerDocument
	_exampleFile =   EXAMPLES / "CSharp-xUnit/MyLibrary.Tests.junit.xml"

	def test_Hierarchy(self) -> None:
		summary = TestLoggerDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["MyLibrary.Tests.dll"], list(summary.Testsuites))
		testsuite = summary.Testsuites["MyLibrary.Tests.dll"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testcases))
		self.assertEqual(["MyLibrary"], list(testsuite.Testsuites))

		namespace = testsuite.Testsuites["MyLibrary"]
		self.assertIs(TestsuiteKind.Namespace, namespace.Kind)
		self.assertEqual([], list(namespace.Testcases))
		self.assertEqual(["Tests"], list(namespace.Testsuites))

		namespace = namespace.Testsuites["Tests"]
		self.assertIs(TestsuiteKind.Namespace, namespace.Kind)
		self.assertEqual([], list(namespace.Testcases))
		self.assertEqual(["CalculatorTests", "CounterTests"], list(namespace.Testsuites))

		testclass = namespace.Testsuites["CounterTests"]
		self.assertIs(TestsuiteKind.Class, testclass.Kind)
		self.assertEqual([], list(testclass.Testsuites))
		self.assertEqual(["Decrement", "IncrementAsync", "Increment"], list(testclass.Testcases))

		testclass = namespace.Testsuites["CalculatorTests"]
		self.assertIs(TestsuiteKind.Class, testclass.Kind)
		self.assertEqual([], list(testclass.Testsuites))
		self.assertIn("Add", testclass.Testcases)


class Nextest(RoundTripMixin, Testcase):
	"""cargo-nextest writes one test suite per test binary and repeats its name as class name."""

	_documentClass = NextestDocument
	_exampleFile =   EXAMPLES / "Rust-Cargo/nextest-junit.xml"

	def test_Hierarchy(self) -> None:
		summary = NextestDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["counter::sequence", "counter"], list(summary.Testsuites))

		testsuite = summary.Testsuites["counter::sequence"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(["printing_test", "count_up_and_down", "underflow"], list(testsuite.Testcases))

		testsuite = summary.Testsuites["counter"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(
			[
				"tests::decrement_underflow", "tests::increment", "tests::init", "tests::not_panicking",
				"tests::failing_result", "tests::failing", "tests::decrement", "tests::panicking",
				"tests::try_decrement_underflow"
			],
			list(testsuite.Testcases)
		)


class PyTest(RoundTripMixin, Testcase):
	"""pytest writes one test suite ``pytest``; the class name is the test's module path and class."""

	_documentClass = PyTestDocument
	_exampleFile =   EXAMPLES / "Python-pytest/TestReportSummary.xml"

	def test_Hierarchy(self) -> None:
		summary = PyTestDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(["pytest"], list(summary.Testsuites))
		testsuite = summary.Testsuites["pytest"]
		self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
		self.assertEqual([], list(testsuite.Testcases))
		self.assertEqual(["examples"], list(testsuite.Testsuites))

		package = testsuite.Testsuites["examples"]
		self.assertIs(TestsuiteKind.Package, package.Kind)
		self.assertEqual([], list(package.Testcases))
		self.assertEqual(["Python"], list(package.Testsuites))

		package = package.Testsuites["Python"]
		self.assertIs(TestsuiteKind.Package, package.Kind)
		self.assertEqual([], list(package.Testcases))
		self.assertEqual(["pytest"], list(package.Testsuites))

		package = package.Testsuites["pytest"]
		self.assertIs(TestsuiteKind.Package, package.Kind)
		self.assertEqual([], list(package.Testcases))
		self.assertEqual(["TestModuleA", "TestModuleB"], list(package.Testsuites))

		module = package.Testsuites["TestModuleA"]
		self.assertIs(TestsuiteKind.Module, module.Kind)
		self.assertEqual([], list(module.Testcases))
		self.assertEqual(["Instantiation", "Properties"], list(module.Testsuites))
		self.assertEqual(["test_NoParameter", "test_Parameter"], list(module.Testsuites["Instantiation"].Testcases))
		self.assertEqual(["test_Getter", "test_Setter"], list(module.Testsuites["Properties"].Testcases))

		module = package.Testsuites["TestModuleB"]
		self.assertIs(TestsuiteKind.Module, module.Kind)
		self.assertEqual([], list(module.Testcases))
		self.assertEqual(["Instantiation", "Operations"], list(module.Testsuites))
		self.assertEqual(["test_NoParameter", "test_Parameter"], list(module.Testsuites["Instantiation"].Testcases))
		self.assertEqual(["test_Add", "test_Sub"], list(module.Testsuites["Operations"].Testcases))

		for moduleName in ("TestModuleA", "TestModuleB"):
			for testclass in package.Testsuites[moduleName].Testsuites.values():
				self.assertIs(TestsuiteKind.Class, testclass.Kind)
				self.assertEqual([], list(testclass.Testsuites))


class OSVVM(RoundTripMixin, Testcase):
	"""OSVVM writes one test suite per test suite of its build and repeats its name as class name."""

	_documentClass = AnyJUnitDocument
	_exampleFile =   Path("tests/data/JUnit/OsvvmLibraries/OSVVMLibraries_RunAllTests.xml")

	def test_Hierarchy(self) -> None:
		summary = AnyJUnitDocument(self._exampleFile, analyzeAndConvert=True).ToTestsuiteSummary()

		self.assertEqual(
			[
				"StreamTransactionPkg", "StreamTransactionArrayPkg", "AddressBusTransactionPkg",
				"AddressBusTransactionArrayPkg", "InterruptHandler_Gen", "ModelParams", "ModelParams_PT", "Axi4Lite",
				"Axi4Full", "AxiStream", "Uart", "DpRam", "Ethernet", "VideoBus"
			],
			list(summary.Testsuites)
		)

		for testsuite in summary.Testsuites.values():
			self.assertIs(TestsuiteKind.Logical, testsuite.Kind)
			self.assertEqual([], list(testsuite.Testsuites))

		self.assertEqual(
			[
				"TbAb_Interrupt1", "TbAb_Interrupt2", "TbAb_Interrupt3_NUM_INTERRUPTS_2", "TbAb_InterruptBurst1",
				"TbAb_InterruptBurst2", "TbAb_InterruptNoHandler1"
			],
			list(summary.Testsuites["InterruptHandler_Gen"].Testcases)
		)
		self.assertEqual(["TbVideoBus_SendGet"], list(summary.Testsuites["VideoBus"].Testcases))
		self.assertEqual(287, summary.TestcaseCount)


class ClassnameRules(Testcase):
	"""How a class name relative to its test suite's name becomes test suites of the unified data model."""

	_outputDirectory = OUTPUT_DIRECTORY / "Hierarchy"

	def _ReadTestsuite(self, fileName: str, testsuiteName: str, classname: str) -> ut_Testsuite:
		"""
		Write a JUnit file with one test suite and one test case, then read it into the unified data model.

		:param fileName:      Name of the JUnit file to write.
		:param testsuiteName: The test suite's name.
		:param classname:     The test case's class name.
		:returns:             The test suite of the unified data model.
		"""
		self._outputDirectory.mkdir(parents=True, exist_ok=True)
		inputFile = self._outputDirectory / fileName
		with inputFile.open("w", encoding="utf-8") as file:
			file.write(dedent(f"""\
				<?xml version="1.0" encoding="utf-8"?>
				<testsuites name="tests">
				  <testsuite name="{testsuiteName}" tests="1">
				    <testcase classname="{classname}" name="test_A" time="0.001"/>
				  </testsuite>
				</testsuites>
				"""))

		return AnyJUnitDocument(inputFile, analyzeAndConvert=True).ToTestsuiteSummary().Testsuites[testsuiteName]

	def test_Equal(self) -> None:
		"""A class name equal to the test suite's name adds no test suite."""
		testsuite = self._ReadTestsuite("Equal.xml", "pkg.Cls", "pkg.Cls")

		self.assertEqual([], list(testsuite.Testsuites))
		self.assertEqual(["test_A"], list(testsuite.Testcases))

	def test_Prefixed(self) -> None:
		"""A class name continuing the test suite's name adds its remaining parts only."""
		testsuite = self._ReadTestsuite("Prefixed.xml", "app", "app.module.Cls")

		self.assertEqual(["module"], list(testsuite.Testsuites))
		module = testsuite.Testsuites["module"]
		self.assertIs(TestsuiteKind.Module, module.Kind)
		self.assertEqual(["Cls"], list(module.Testsuites))
		self.assertIs(TestsuiteKind.Class, module.Testsuites["Cls"].Kind)
		self.assertEqual(["test_A"], list(module.Testsuites["Cls"].Testcases))

	def test_PrefixWithoutDot(self) -> None:
		"""A class name starting with the test suite's name, but not at a ``.``, is split completely."""
		testsuite = self._ReadTestsuite("PrefixWithoutDot.xml", "app", "application.Cls")

		self.assertEqual(["application"], list(testsuite.Testsuites))
		self.assertEqual(["Cls"], list(testsuite.Testsuites["application"].Testsuites))

	def test_Unrelated(self) -> None:
		"""A class name unrelated to the test suite's name is split completely, as pytest writes it."""
		testsuite = self._ReadTestsuite("Unrelated.xml", "pytest", "tests.unit.Cls")

		self.assertEqual(["tests"], list(testsuite.Testsuites))
		package = testsuite.Testsuites["tests"]
		self.assertIs(TestsuiteKind.Package, package.Kind)
		module = package.Testsuites["unit"]
		self.assertIs(TestsuiteKind.Module, module.Kind)
		self.assertIs(TestsuiteKind.Class, module.Testsuites["Cls"].Kind)
		self.assertEqual(["test_A"], list(module.Testsuites["Cls"].Testcases))

	def test_SingleLevel(self) -> None:
		"""A class name of one part becomes a test class directly below the test suite."""
		testsuite = self._ReadTestsuite("SingleLevel.xml", "suite", "Cls")

		self.assertEqual(["Cls"], list(testsuite.Testsuites))
		self.assertIs(TestsuiteKind.Class, testsuite.Testsuites["Cls"].Kind)
		self.assertEqual(["test_A"], list(testsuite.Testsuites["Cls"].Testcases))
