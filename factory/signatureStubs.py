from __future__ import annotations

from collections import deque
from copy import deepcopy
from Cython.Compiler.TreeFragment import parse_from_strings
from Cython.Compiler.Visitor import TreeVisitor
from astToolkit import Be, DOT, dump, Grab, Make, NodeChanger, NodeTourist, Then
from astToolkit.filesystem import parsePathFilename2astModule, write_astModule
from hunterMakesPy import PackageSettings, raiseIfNone
from humpyToolz import complement, compose, groupby as toolz_groupby
from humpyToolz._signatures import getSignaturePython
from importlib import import_module
from inspect import Parameter, Signature
from itertools import chain, filterfalse, groupby, repeat, starmap
from more_itertools import unique_everseen
from operator import attrgetter, not_
from platform import python_version_tuple
from typeshed_client import finder
from typing import Any, TYPE_CHECKING
from urllib.request import urlopen
import ast
import astToolkit
import re

if TYPE_CHECKING:
	from collections.abc import Iterable, Iterator
	from Cython.Compiler.Nodes import CArgDeclNode, CClassDefNode, DefNode, Node, PyArgDeclNode

boxOfModulesStandard: tuple[str, ...] = ('builtins', 'functools', 'itertools')
identifierPackageStubs: str = '_signatureStubs'
packageSettings: PackageSettings = PackageSettings(identifierPackageFALLBACK='humpyToolz')

astAttributeOverload: ast.Attribute = Make.Attribute(Make.Name('typing'), 'overload')
astConstantEllipsis: ast.Constant = Make.Constant(...)

lookupArgumentClinic: dict[str, str] = {'str': 'Objects/unicodeobject.c'}
lookupDocumentation: dict[str, str] = {'int': 'Doc/builtins/functions.rst'}

class IfThis(astToolkit.IfThis):

	@staticmethod
	def isOverload(node: ast.AST) -> bool:
		return IfThis.isAnyOf(IfThis.isNameIdentifier('overload'), IfThis.isAttributeNamespaceIdentifier('typing', 'overload'))(node)

	@staticmethod
	def isOverloaded(decorator_list: list[ast.expr]) -> bool:
		return any(map(IfThis.isOverload, decorator_list))

	@staticmethod
	def isStatementWithoutSignature(node: ast.AST) -> bool:
		return Be.stmt(node) and not IfThis.isAnyOf(Be.FunctionDef, Be.AsyncFunctionDef, Be.ClassDef, Be.If)(node)

	@staticmethod
	def isIfWithoutSignature(node: ast.AST) -> bool:
		return Be.If(node) and IfThis.matchesNoDescendant(IfThis.isAnyOf(Be.FunctionDef, Be.AsyncFunctionDef, Be.ClassDef))(node)

def getNameOverloaded(ast_stmt: ast.stmt) -> str | None:
	if Be.FunctionDef(ast_stmt) and IfThis.isOverloaded(ast_stmt.decorator_list):
		return ast_stmt.name
	return None

def makeOverloadShorter(astFunctionDef: ast.FunctionDef, count: int) -> ast.FunctionDef:
	overloadShorter: ast.FunctionDef = deepcopy(astFunctionDef)
	overloadShorter.args.vararg = None
	del overloadShorter.args.posonlyargs[-count:]
	return overloadShorter

def mergeArities(boxOfOverloads: list[ast.stmt]) -> list[ast.stmt]:
	"""Merge overloads that spell each number of positional arguments, up to a variadic overload, into one definition.

	(AI generated docstring)

	The definition accepts exactly the calls that the overloads accept. Other overloads return unchanged.
	"""
	*boxOfShorter, longest = boxOfOverloads
	if not (boxOfShorter and Be.FunctionDef(longest) and longest.args.vararg):
		return boxOfOverloads
	if list(map(dump, boxOfShorter)) != list(map(dump, map(makeOverloadShorter, repeat(longest), range(len(boxOfShorter), 0, -1)))):
		return boxOfOverloads
	merged: ast.FunctionDef = makeOverloadShorter(longest, len(boxOfShorter))
	merged.args.vararg = longest.args.vararg
	merged.decorator_list = []
	return [merged]

def addImplementation(groupOverloads: tuple[str | None, Iterator[ast.stmt]]) -> list[ast.stmt]:
	nameOverloaded, boxOf_stmt = groupOverloads
	if nameOverloaded is None:
		return list(boxOf_stmt)
	boxOfOverloads: list[ast.stmt] = mergeArities(list(unique_everseen(boxOf_stmt, key=dump)))
	if not any(map(getNameOverloaded, boxOfOverloads)):
		return boxOfOverloads
	return [*boxOfOverloads
		, Make.FunctionDef(nameOverloaded, Make.arguments(vararg=Make.arg('args'), kwarg=Make.arg('kwargs')), [Make.Expr(astConstantEllipsis)])]

def addImplementations(boxOf_stmt: Iterable[ast.stmt]) -> list[ast.stmt]:
	return list(chain.from_iterable(map(addImplementation, groupby(boxOf_stmt, key=getNameOverloaded))))

def makeFunctionDefSynchronous(astAsyncFunctionDef: ast.AsyncFunctionDef) -> ast.FunctionDef:
	return Make.FunctionDef(astAsyncFunctionDef.name, astAsyncFunctionDef.args, decorator_list=astAsyncFunctionDef.decorator_list)

def makeConstructorStub(astClassDef: ast.ClassDef) -> list[ast.stmt]:
	NodeChanger(Be.ClassDef.nameIs(complement(IfThis.isIdentifier(astClassDef.name))), Then.removeIt).visit(astClassDef)
	identifierConstructor: str = '__new__'
	if NodeTourist(IfThis.isFunctionDefIdentifier('__init__'), Then.extractIt).captureLastMatch(astClassDef) is not None:
		identifierConstructor = '__init__'
	NodeChanger(Be.FunctionDef.nameIs(complement(IfThis.isIdentifier(identifierConstructor))), Then.removeIt).visit(astClassDef)
	NodeChanger(Be.FunctionDef, Grab.nameAttribute(Then.replaceWith(astClassDef.name))).visit(astClassDef)
	NodeChanger(Be.arguments.posonlyargsIs(not_), Grab.argsAttribute(Grab.index(0, Then.removeIt))).visit(astClassDef)
	NodeChanger(Be.arguments.posonlyargsIs(bool), Grab.posonlyargsAttribute(Grab.index(0, Then.removeIt))).visit(astClassDef)
	return astClassDef.body

def makeSignatureStubs(astModule: ast.Module) -> ast.Module:
	NodeChanger(Be.ClassDef, makeConstructorStub).visit(astModule)
	NodeChanger(Be.AsyncFunctionDef, makeFunctionDefSynchronous).visit(astModule)
	NodeChanger(IfThis.isAnyOf(IfThis.isStatementWithoutSignature, IfThis.isIfWithoutSignature), Then.removeIt).visit(astModule)

	NodeChanger(Be.arg, Grab.annotationAttribute(Then.replaceWith(None))).visit(astModule)
	NodeChanger(Be.arguments, NodeChanger(Be.expr, Then.replaceWith(astConstantEllipsis)).visit).visit(astModule)
	NodeChanger(Be.FunctionDef, Grab.andDoAllOf([
		Grab.bodyAttribute(Then.replaceWith([Make.Expr(astConstantEllipsis)]))
		, Grab.returnsAttribute(Then.replaceWith(None))
		, Grab.type_paramsAttribute(Then.replaceWith([]))
	])).visit(astModule)
	NodeChanger(Be.FunctionDef.decorator_listIs(IfThis.isOverloaded), Grab.decorator_listAttribute(Then.replaceWith([astAttributeOverload]))).visit(astModule)
	NodeChanger(Be.FunctionDef.decorator_listIs(complement(IfThis.isOverloaded)), Grab.decorator_listAttribute(Then.replaceWith([]))).visit(astModule)

	NodeTourist(IfThis.isAnyOf(Be.Module, Be.If), Grab.bodyAttribute(addImplementations)).visit(astModule)
	NodeTourist(Be.If, Grab.orelseAttribute(addImplementations)).visit(astModule)
	NodeTourist(Be.If.bodyIs(not_), Grab.bodyAttribute(Then.replaceWith([Make.Pass()]))).visit(astModule)
	NodeChanger(Be.Module, Grab.bodyAttribute([Make.Import('sys'), Make.Import('typing')].__add__)).visit(astModule)
	return astModule

class Constructors(TreeVisitor):
	"""Collect the signature of each public compiled class in a Cython module from its `__cinit__`.

	(AI generated docstring)
	"""

	def __init__(self) -> None:
		super().__init__()
		self.lookupSignatures: dict[str, Signature] = {}
		self.class_name: str = ''

	def visit_Node(self, node: Node) -> None:
		self.visitchildren(node)

	def visit_CClassDefNode(self, node: CClassDefNode) -> None:
		self.class_name = node.class_name
		self.visitchildren(node)

	def visit_DefNode(self, node: DefNode) -> None:
		if node.name == '__cinit__' and not self.class_name.startswith('_'):
			self.lookupSignatures[self.class_name] = makeSignatureConstructor(node)

def makeParameterCython(argument: CArgDeclNode) -> Parameter:
	kind: Any = Parameter.POSITIONAL_OR_KEYWORD
	if argument.pos_only:
		kind = Parameter.POSITIONAL_ONLY
	elif argument.kw_only:
		kind = Parameter.KEYWORD_ONLY
	return Parameter(argument.declared_name(), kind, default=(argument.default and ...) or Parameter.empty)

def makeParameterVariadic(argument: PyArgDeclNode | None, kind: Any) -> list[Parameter]:
	if argument is None:
		return []
	return [Parameter(argument.name, kind)]

def makeSignatureConstructor(node: DefNode) -> Signature:
	boxOfParameters: list[Parameter] = list(map(makeParameterCython, node.args[1:]))
	return Signature([
		*filterfalse(isKeywordOnly, boxOfParameters)
		, *makeParameterVariadic(node.star_arg, Parameter.VAR_POSITIONAL)
		, *filter(isKeywordOnly, boxOfParameters)
		, *makeParameterVariadic(node.starstar_arg, Parameter.VAR_KEYWORD)
	])

def isKeywordOnly(parameter: Parameter) -> bool:
	return parameter.kind == parameter.KEYWORD_ONLY

def hasDefault(parameter: Parameter) -> bool:
	return parameter.default is not parameter.empty

def make_arg(parameter: Parameter) -> ast.arg:
	return Make.arg(parameter.name)

def makeKeywordDefault(parameter: Parameter) -> ast.expr | None:
	if hasDefault(parameter):
		return astConstantEllipsis
	return None

def makeFunctionDef(name: str, sigspec: Signature) -> ast.FunctionDef:
	lookupParameters: dict[Any, list[Parameter]] = toolz_groupby(attrgetter('kind'), sigspec.parameters.values())
	boxOfPositionalOnly: list[Parameter] = lookupParameters.get(Parameter.POSITIONAL_ONLY, [])
	boxOfPositional: list[Parameter] = lookupParameters.get(Parameter.POSITIONAL_OR_KEYWORD, [])
	boxOfKeywordOnly: list[Parameter] = lookupParameters.get(Parameter.KEYWORD_ONLY, [])
	return Make.FunctionDef(name, Make.arguments(
		posonlyargs=list(map(make_arg, boxOfPositionalOnly))
		, list_arg=list(map(make_arg, boxOfPositional))
		, vararg=next(map(make_arg, lookupParameters.get(Parameter.VAR_POSITIONAL, [])), None)
		, kwonlyargs=list(map(make_arg, boxOfKeywordOnly))
		, kw_defaults=list(map(makeKeywordDefault, boxOfKeywordOnly))
		, kwarg=next(map(make_arg, lookupParameters.get(Parameter.VAR_KEYWORD, [])), None)
		, defaults=[astConstantEllipsis] * sum(map(hasDefault, chain(boxOfPositionalOnly, boxOfPositional)))
	), [Make.Expr(astConstantEllipsis)])

def makeSignatureStubsCython(source: str) -> ast.Module:
	constructors: Constructors = Constructors()
	constructors.visit(parse_from_strings('constructors', source))
	return Make.Module(list(starmap(makeFunctionDef, constructors.lookupSignatures.items())))

def makeFunctionDefClinic(name: str, source: str) -> ast.FunctionDef:
	"""Convert the parameters of `name.__new__` from Argument Clinic, which CPython's C source contains, to a function definition.

	(AI generated docstring)
	"""
	clinic: str = source.partition(f'\n{name}.__new__ as ')[2].partition('[clinic start generated code]')[0]
	parameters: str = ', '.join(re.findall(r'^ {4}(\S.*)$', re.sub(r' as \w+', '', clinic), re.MULTILINE))
	return raiseIfNone(NodeTourist(Be.FunctionDef, Then.extractIt).captureLastMatch(makeSignatureStubs(ast.parse(f'def {name}({parameters}): ...'))))

def makeFunctionDefsDocumentation(name: str, source: str) -> list[ast.stmt]:
	"""Convert the signatures of the class `name` from the reStructuredText of Python's documentation to function definitions.

	(AI generated docstring)
	"""
	directive: str = source.partition(f'\n.. class:: {name}(')[2].partition('\n\n')[0]
	return makeSignatureStubs(ast.parse('\n'.join(map(f'@overload\ndef {name}({{}}): ...'.format
		, re.findall(rf'^ *{name}\((.*)\)$', f'{name}({directive}', re.MULTILINE))))).body[2:]

def readSourceCPython(pathFilename: str) -> str:
	with urlopen(f'https://raw.githubusercontent.com/python/cpython/{".".join(python_version_tuple()[:2])}/{pathFilename}') as response:
		return response.read().decode()

def getNamesUnbranched(astModule: ast.Module) -> list[str]:
	boxOfNamesBranched: list[str] = []
	NodeTourist(Be.If, NodeTourist(Be.FunctionDef, compose(boxOfNamesBranched.append, DOT.name)).visit).visit(astModule)
	return list(filterfalse(boxOfNamesBranched.__contains__, unique_everseen(map(DOT.name, filter(Be.FunctionDef, astModule.body)))))

def getFunctionDefsPython(identifierModule: str, name: str) -> list[ast.stmt]:
	if name in lookupDocumentation:
		return makeFunctionDefsDocumentation(name, readSourceCPython(lookupDocumentation[name]))
	if name in lookupArgumentClinic:
		return [makeFunctionDefClinic(name, readSourceCPython(lookupArgumentClinic[name]))]
	sigspec: Signature | None = getSignaturePython(getattr(import_module(identifierModule), name, None))
	if sigspec is None:
		return []
	return [makeFunctionDef(name, sigspec)]

def makeSignatureStubsTypeshed(identifierModule: str) -> ast.Module:
	"""Make the stubs of a standard module from Python's own signatures, and from typeshed where Python has none.

	(AI generated docstring)

	The interpreter that runs the generator speaks for every supported version of Python only when typeshed defines the callable
	without a `sys.version_info` branch, so a callable with a branch keeps typeshed's signatures.
	"""
	astModule: ast.Module = makeSignatureStubs(parsePathFilename2astModule(raiseIfNone(finder.get_stub_file(identifierModule))))
	boxOfFunctionDef: list[ast.stmt] = list(chain.from_iterable(map(getFunctionDefsPython, repeat(identifierModule), getNamesUnbranched(astModule))))
	NodeChanger(Be.FunctionDef.nameIs(set(map(DOT.name, filter(Be.FunctionDef, boxOfFunctionDef))).__contains__), Then.removeIt).visit(astModule)
	astModule.body.extend(boxOfFunctionDef)
	return astModule

def makeSignatureStubsPackage(identifierModule: str) -> ast.Module:
	return makeSignatureStubsCython((packageSettings.pathPackage / f'{identifierModule}.pyx').read_text(encoding='utf-8'))

def writeSignatureStub(identifierStub: str, astModule: ast.Module) -> None:
	write_astModule(astModule, packageSettings.pathPackage / identifierPackageStubs / f'{identifierStub}.py')

def writeSignatureStubs() -> None:
	#=SIN= `sorted`: `Path.glob` yields in filesystem order, and the written modules must not change with the filesystem.
	boxOfModulesPackage: list[str] = sorted(map(attrgetter('stem'), packageSettings.pathPackage.glob('*.pyx')))
	boxOfIdentifierStubs: list[str] = [*boxOfModulesStandard, *boxOfModulesPackage]
	deque(map(writeSignatureStub, boxOfIdentifierStubs
		, chain(map(makeSignatureStubsTypeshed, boxOfModulesStandard), map(makeSignatureStubsPackage, boxOfModulesPackage))), maxlen=0)
	write_astModule(Make.Module([
		Make.ImportFrom('types', [Make.alias('ModuleType')])
		, Make.ImportFrom(f'{packageSettings.identifierPackage}.{identifierPackageStubs}', list(map(Make.alias, boxOfIdentifierStubs)))
		, Make.AnnAssign(Make.Name('lookupSignatureStubs', Make.Store()), Make.Subscript(Make.Name('dict'), Make.Tuple([Make.Name('str'), Make.Name('ModuleType')]))
			, Make.Dict(list(map(Make.Constant, [*boxOfModulesStandard, *map(f'{packageSettings.identifierPackage}.{{}}'.format, boxOfModulesPackage)]))
				, list(map(Make.Name, boxOfIdentifierStubs))))
	]), packageSettings.pathPackage / identifierPackageStubs / '__init__.py', keepImportsUnused=True)

if __name__ == '__main__':
	writeSignatureStubs()
