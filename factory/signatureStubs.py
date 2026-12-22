"""Write `humpyToolz._signatureStubs`, the call signatures that Python does not provide at runtime.

(AI generated docstring)

`humpyToolz._signatures` needs the signatures of the callables in `builtins`, `functools`, and
`itertools`, and of the compiled classes in `humpyToolz`. `inspect.signature` cannot read some of
them, so this module writes one stub for each callable, with only what a signature check needs: the
names and kinds of the parameters, and whether each parameter has a default.

You can regenerate the package with Python 3.14 from a checkout that has the `development` dependency
group.

	python factory/signatureStubs.py

Signature sources
-----------------
Each callable gets its signatures from the first of these sources that applies.

1. For a compiled class of `humpyToolz`, the `__cinit__` in the `*.pyx` file. Cython embeds a
	signature in every compiled function, so functions need no stub.
2. For a name in `lookupDocumentation`, the source of Python's documentation.
3. For a name in `lookupArgumentClinic`, the source of CPython.
4. For a callable that typeshed defines the same way for every version of Python, the
	`inspect.signature` of the Python version that runs this module.
5. For every other callable, typeshed, which `typeshed_client` provides.

Contents
--------
Functions
	writeSignatureStubs
		Write every module of `humpyToolz._signatureStubs`.
"""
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
"""Name the file of CPython's source that has the signature of each class that typeshed gets wrong.

(AI generated docstring)
"""
lookupDocumentation: dict[str, str] = {'int': 'Doc/builtins/functions.rst'}
"""Name the file of Python's documentation that has the signatures of a class.

(AI generated docstring)

A class belongs here when typeshed and Argument Clinic both have wrong signatures.
"""

class IfThis(astToolkit.IfThis):
	"""I use this to recognize the parts of a stub file that matter to a signature.

	(AI generated docstring)
	"""

	@staticmethod
	def isOverload(node: ast.AST) -> bool:
		"""I use this to recognize the decorator `overload` or `typing.overload`.

		(AI generated docstring)
		"""
		return IfThis.isAnyOf(IfThis.isNameIdentifier('overload'), IfThis.isAttributeNamespaceIdentifier('typing', 'overload'))(node)

	@staticmethod
	def isOverloaded(decorator_list: list[ast.expr]) -> bool:
		"""I use this to test whether a function's decorators include `overload`.

		(AI generated docstring)
		"""
		return any(map(IfThis.isOverload, decorator_list))

	@staticmethod
	def isStatementWithoutSignature(node: ast.AST) -> bool:
		"""I use this to recognize a statement that is not a function, a class, or an `if` statement.

		(AI generated docstring)
		"""
		return Be.stmt(node) and not IfThis.isAnyOf(Be.FunctionDef, Be.AsyncFunctionDef, Be.ClassDef, Be.If)(node)

	@staticmethod
	def isIfWithoutSignature(node: ast.AST) -> bool:
		"""I use this to recognize an `if` statement that contains no function and no class.

		(AI generated docstring)
		"""
		return Be.If(node) and IfThis.matchesNoDescendant(IfThis.isAnyOf(Be.FunctionDef, Be.AsyncFunctionDef, Be.ClassDef))(node)

def getNameOverloaded(ast_stmt: ast.stmt) -> str | None:
	"""I use this to get the name by which `addImplementations` groups consecutive overloads.

	(AI generated docstring)

	The result is `None` for a statement that is not an overload.
	"""
	if Be.FunctionDef(ast_stmt) and IfThis.isOverloaded(ast_stmt.decorator_list):
		return ast_stmt.name
	return None

def makeOverloadShorter(astFunctionDef: ast.FunctionDef, count: int) -> ast.FunctionDef:
	"""I use this to make the overload that accepts `count` fewer positional arguments.

	(AI generated docstring)

	`mergeArities` compares the result with the overloads that typeshed writes. The result also loses
	`*args`, because only the longest overload has it.

	Parameters
	----------
	astFunctionDef : ast.FunctionDef
		Overload that accepts the most arguments. It does not change.
	count : int
		Number of positional-only parameters to remove from the end. Supply at least 1.

	Returns
	-------
	overloadShorter : ast.FunctionDef
		Copy of `astFunctionDef` without `*args` and without its last `count` positional-only
		parameters.
	"""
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
	"""I use this to end a group of overloads with the function that `typing.get_overloads` needs.

	(AI generated docstring)

	At runtime, `typing.get_overloads` finds overloads through the function that follows them, but a
	stub file has only the overloads. Overloads that differed only in their annotations are identical
	after `makeSignatureStubs` removes the annotations, so I keep one of them.

	Parameters
	----------
	groupOverloads : tuple[str | None, Iterator[ast.stmt]]
		Name of the overloaded function and its consecutive overloads. When the name is `None`, the
		statements are not overloads.

	Returns
	-------
	boxOf_stmt : list[ast.stmt]
		The distinct overloads and one implementation, or the one function that `mergeArities` makes
		from the overloads. Statements that are not overloads return unchanged.
	"""
	nameOverloaded, boxOf_stmt = groupOverloads
	if nameOverloaded is None:
		return list(boxOf_stmt)
	boxOfOverloads: list[ast.stmt] = mergeArities(list(unique_everseen(boxOf_stmt, key=dump)))
	if not any(map(getNameOverloaded, boxOfOverloads)):
		return boxOfOverloads
	return [*boxOfOverloads
		, Make.FunctionDef(nameOverloaded, Make.arguments(vararg=Make.arg('args'), kwarg=Make.arg('kwargs')), [Make.Expr(astConstantEllipsis)])]

def addImplementations(boxOf_stmt: Iterable[ast.stmt]) -> list[ast.stmt]:
	"""I use this to apply `addImplementation` to each group of consecutive overloads in a block.

	(AI generated docstring)
	"""
	return list(chain.from_iterable(map(addImplementation, groupby(boxOf_stmt, key=getNameOverloaded))))

def makeFunctionDefSynchronous(astAsyncFunctionDef: ast.AsyncFunctionDef) -> ast.FunctionDef:
	"""I use this to convert an `async def` to a `def`, because both have the same signature.

	(AI generated docstring)
	"""
	return Make.FunctionDef(astAsyncFunctionDef.name, astAsyncFunctionDef.args, decorator_list=astAsyncFunctionDef.decorator_list)

def makeConstructorStub(astClassDef: ast.ClassDef) -> list[ast.stmt]:
	"""I use this to convert a class to the functions that have the signatures of its constructor.

	(AI generated docstring)

	A call to a class has the signature of `__init__`, or of `__new__` when the class defines no
	`__init__`. I prefer `__init__` because typeshed's `dict` has an `__init__` with precise overloads
	and a `__new__` that accepts anything.

	Parameters
	----------
	astClassDef : ast.ClassDef
		Class to convert. The conversion changes `astClassDef`.

	Returns
	-------
	boxOf_stmt : list[ast.stmt]
		The constructor and its overloads, with the name of the class and without the first parameter,
		`self` or `cls`. The `list` is empty when the class defines neither constructor.
	"""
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
	"""I use this to reduce a stub file to the parts that a signature check needs.

	(AI generated docstring)

	The result keeps functions, constructors, and the `if` statements that contain them, so the stubs
	keep the branches for different versions of Python. It has no annotations, return types, type
	parameters, or decorators other than `overload`. Each default becomes `...`, because a signature
	check asks only whether a default exists.

	Parameters
	----------
	astModule : ast.Module
		Parsed stub file. `makeSignatureStubs` changes `astModule`.

	Returns
	-------
	astModule : ast.Module
		The same object, which now imports `sys` and `typing` and contains only those functions and
		`if` statements.
	"""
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
		"""I use this to search the children of each node that has no method of its own here.

		(AI generated docstring)
		"""
		self.visitchildren(node)

	def visit_CClassDefNode(self, node: CClassDefNode) -> None:
		"""I use this to remember which class contains the next `__cinit__`.

		(AI generated docstring)
		"""
		self.class_name = node.class_name
		self.visitchildren(node)

	def visit_DefNode(self, node: DefNode) -> None:
		"""I use this to store the signature of each `__cinit__`.

		(AI generated docstring)

		I ignore a class whose name starts with `_`, because it is private.
		"""
		if node.name == '__cinit__' and not self.class_name.startswith('_'):
			self.lookupSignatures[self.class_name] = makeSignatureConstructor(node)

def makeParameterCython(argument: CArgDeclNode) -> Parameter:
	"""I use this to convert a named parameter of a Cython function to an `inspect.Parameter`.

	(AI generated docstring)

	Parameters
	----------
	argument : CArgDeclNode
		Cython's declaration of the parameter.

	Returns
	-------
	parameter : Parameter
		Parameter with the same name and kind. The default is `...` when `argument` has a default.
	"""
	kind: Any = Parameter.POSITIONAL_OR_KEYWORD
	if argument.pos_only:
		kind = Parameter.POSITIONAL_ONLY
	elif argument.kw_only:
		kind = Parameter.KEYWORD_ONLY
	return Parameter(argument.declared_name(), kind, default=(argument.default and ...) or Parameter.empty)

def makeParameterVariadic(argument: PyArgDeclNode | None, kind: Any) -> list[Parameter]:
	"""I use this to convert `*args` or `**kwargs` of a Cython function to an `inspect.Parameter`.

	(AI generated docstring)

	Parameters
	----------
	argument : PyArgDeclNode | None
		Cython's declaration of the parameter, or `None` when the function does not have it.
	kind : Any
		`Parameter.VAR_POSITIONAL` or `Parameter.VAR_KEYWORD`.

	Returns
	-------
	boxOfParameters : list[Parameter]
		The parameter, or an empty `list` when `argument` is `None`.
	"""
	if argument is None:
		return []
	return [Parameter(argument.name, kind)]

def makeSignatureConstructor(node: DefNode) -> Signature:
	"""I use this to convert a `__cinit__` to the signature of its class.

	(AI generated docstring)

	Cython lists the keyword-only parameters with the other named parameters. A `Signature` needs the
	keyword-only parameters after `*args`, so I put them there.

	Parameters
	----------
	node : DefNode
		Cython's definition of `__cinit__`.

	Returns
	-------
	sigspec : Signature
		Signature of a call to the class, without `self`.
	"""
	boxOfParameters: list[Parameter] = list(map(makeParameterCython, node.args[1:]))
	return Signature([
		*filterfalse(isKeywordOnly, boxOfParameters)
		, *makeParameterVariadic(node.star_arg, Parameter.VAR_POSITIONAL)
		, *filter(isKeywordOnly, boxOfParameters)
		, *makeParameterVariadic(node.starstar_arg, Parameter.VAR_KEYWORD)
	])

def isKeywordOnly(parameter: Parameter) -> bool:
	"""I use this to separate the keyword-only parameters from the parameters that precede `*args`.

	(AI generated docstring)
	"""
	return parameter.kind == parameter.KEYWORD_ONLY

def hasDefault(parameter: Parameter) -> bool:
	"""I use this to test whether a call can omit the argument for `parameter`.

	(AI generated docstring)
	"""
	return parameter.default is not parameter.empty

def make_arg(parameter: Parameter) -> ast.arg:
	"""I use this to convert the name of `parameter` to the node that a function definition needs.

	(AI generated docstring)
	"""
	return Make.arg(parameter.name)

def makeKeywordDefault(parameter: Parameter) -> ast.expr | None:
	"""I use this to make the default of a keyword-only parameter, or `None` when it has no default.

	(AI generated docstring)
	"""
	if hasDefault(parameter):
		return astConstantEllipsis
	return None

def makeFunctionDef(name: str, sigspec: Signature) -> ast.FunctionDef:
	"""I use this to convert a `Signature` to a function definition that has the same signature.

	(AI generated docstring)

	Parameters
	----------
	name : str
		Name of the function to define.
	sigspec : Signature
		Signature to convert.

	Returns
	-------
	astFunctionDef : ast.FunctionDef
		Function definition with the parameters of `sigspec`, without annotations. Each default is
		`...`.
	"""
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
	"""I use this to make the stubs of the public classes in the source of a Cython module.

	(AI generated docstring)

	Parameters
	----------
	source : str
		Text of a `*.pyx` file.

	Returns
	-------
	astModule : ast.Module
		One function definition for each class that `Constructors` finds, with the name of the class.
		The module has no body when no public class has a `__cinit__`.
	"""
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
	"""I use this to download a file of CPython's repository from GitHub.

	(AI generated docstring)

	The file comes from the release branch of the Python version that runs this module, such as
	`3.14`, so it can change until that version no longer gets fixes.

	Parameters
	----------
	pathFilename : str
		Path of the file from the root of the repository.

	Returns
	-------
	source : str
		Text of the file.
	"""
	with urlopen(f'https://raw.githubusercontent.com/python/cpython/{".".join(python_version_tuple()[:2])}/{pathFilename}') as response:
		return response.read().decode()

def getNamesUnbranched(astModule: ast.Module) -> list[str]:
	"""I use this to get the functions that typeshed defines the same way for every version of Python.

	(AI generated docstring)

	`makeSignatureStubsTypeshed` explains why only these functions can use the signature of the
	running version of Python.

	Parameters
	----------
	astModule : ast.Module
		Module of function definitions and `if` statements, from `makeSignatureStubs`.

	Returns
	-------
	boxOfNames : list[str]
		Name of each function that `astModule` defines outside `if` statements and never inside one.
		Each name appears once.
	"""
	boxOfNamesBranched: list[str] = []
	NodeTourist(Be.If, NodeTourist(Be.FunctionDef, compose(boxOfNamesBranched.append, DOT.name)).visit).visit(astModule)
	return list(filterfalse(boxOfNamesBranched.__contains__, unique_everseen(map(DOT.name, filter(Be.FunctionDef, astModule.body)))))

def getFunctionDefsPython(identifierModule: str, name: str) -> list[ast.stmt]:
	"""I use this to get the signatures of a callable from Python's documentation, source, or runtime.

	(AI generated docstring)

	`lookupDocumentation` and `lookupArgumentClinic` name the few callables that need the
	documentation or the source. For every other callable, `inspect.signature` answers.

	Parameters
	----------
	identifierModule : str
		Name of the module that has the callable.
	name : str
		Name of the callable.

	Returns
	-------
	boxOfFunctionDef : list[ast.stmt]
		Definitions that replace the definitions from typeshed. The `list` is empty when Python has no
		signature for the callable, so the definitions from typeshed remain.
	"""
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
	"""I use this to make the stubs of the compiled classes in one module of `humpyToolz`.

	(AI generated docstring)
	"""
	return makeSignatureStubsCython((packageSettings.pathPackage / f'{identifierModule}.pyx').read_text(encoding='utf-8'))

def writeSignatureStub(identifierStub: str, astModule: ast.Module) -> None:
	"""I use this to write `astModule` as the module `identifierStub` of `humpyToolz._signatureStubs`.

	(AI generated docstring)
	"""
	write_astModule(astModule, packageSettings.pathPackage / identifierPackageStubs / f'{identifierStub}.py')

def writeSignatureStubs() -> None:
	"""Write every module of `humpyToolz._signatureStubs`.

	(AI generated docstring)

	You can update the package after a change to the `__cinit__` of a compiled class, or to use a
	newer typeshed. The files that `writeSignatureStubs` writes replace the existing files, and
	downloads from GitHub supply part of the content.

	The package has one module for each module in `boxOfModulesStandard` and for each `*.pyx` file.
	Its `__init__.py` defines `lookupSignatureStubs`, which gives the stubs for the name of a runtime
	module.
	"""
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
