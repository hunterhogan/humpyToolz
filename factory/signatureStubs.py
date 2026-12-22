from __future__ import annotations

from astToolkit import Be, DOT, dump, Grab, Make, NodeChanger, NodeTourist, Then
from astToolkit.filesystem import parsePathFilename2astModule, write_astModule
from hunterMakesPy import PackageSettings, raiseIfNone
from humpyToolz import complement, compose
from importlib import import_module
from itertools import chain, compress, groupby, repeat
from more_itertools import unique_everseen
from operator import attrgetter, not_
from typeshed_client import finder
from typing import TYPE_CHECKING
import astToolkit

if TYPE_CHECKING:
	from collections.abc import Callable, Iterable, Iterator
	from pathlib import Path
	import ast

boxOfModulesTypeshed: tuple[str, ...] = ('builtins', 'functools', 'itertools')
identifierPackageStubs: str = '_signatureStubs'
packageSettings: PackageSettings = PackageSettings(identifierPackageFALLBACK='humpyToolz')

astAttributeOverload: ast.Attribute = Make.Attribute(Make.Name('typing'), 'overload')
astConstantEllipsis: ast.Constant = Make.Constant(...)

#=SIN= Python's signatures: the overloads in typeshed reject `str(encoding='ascii')` and `zip_longest()`, which Python accepts, and the overloads
#=SIN= of `excepts` in `functoolz.pyi` cannot give `handler` a default without leaving a type variable unsolved.
lookupSignaturesPython: dict[str, ast.FunctionDef] = {
	'str': Make.FunctionDef('str', Make.arguments(list_arg=[Make.arg('object'), Make.arg('encoding'), Make.arg('errors')], defaults=[astConstantEllipsis] * 3)
		, decorator_list=[astAttributeOverload]),
	'excepts': Make.FunctionDef('excepts', Make.arguments(list_arg=[Make.arg('exc'), Make.arg('func'), Make.arg('handler')], defaults=[astConstantEllipsis])
		, decorator_list=[astAttributeOverload]),
	'zip_longest': Make.FunctionDef('zip_longest', Make.arguments(vararg=Make.arg('iterables'), kwonlyargs=[Make.arg('fillvalue')], kw_defaults=[astConstantEllipsis])
		, decorator_list=[astAttributeOverload]),
}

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

def addImplementation(groupOverloads: tuple[str | None, Iterator[ast.stmt]]) -> list[ast.stmt]:
	nameOverloaded, boxOf_stmt = groupOverloads
	if nameOverloaded is None:
		return list(boxOf_stmt)
	return [*unique_everseen(boxOf_stmt, key=dump)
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

def makeSignatureStubs(astModule: ast.Module, isIdentifierKept: Callable[[str], bool]) -> ast.Module:
	NodeChanger(Be.ClassDef, makeConstructorStub).visit(astModule)
	NodeChanger(Be.AsyncFunctionDef, makeFunctionDefSynchronous).visit(astModule)
	NodeChanger(Be.FunctionDef.nameIs(complement(isIdentifierKept)), Then.removeIt).visit(astModule)
	NodeChanger(Be.FunctionDef.nameIs(lookupSignaturesPython.__contains__), compose(lookupSignaturesPython.__getitem__, DOT.name)).visit(astModule)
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

def getIdentifiersClass(identifierModule: str) -> frozenset[str]:
	module: object = import_module(identifierModule)
	boxOfIdentifiers: list[str] = dir(module)
	return frozenset(compress(boxOfIdentifiers, map(isinstance, map(getattr, repeat(module), boxOfIdentifiers), repeat(type))))

def getPathFilenameTypeshed(identifierModule: str) -> Path:
	return raiseIfNone(finder.get_stub_file(identifierModule))

def writeSignatureStub(identifierModule: str, pathFilenameStub: Path, isIdentifierKept: Callable[[str], bool]) -> str:
	identifierStub: str = identifierModule.rpartition('.')[2]
	write_astModule(makeSignatureStubs(parsePathFilename2astModule(pathFilenameStub), isIdentifierKept)
		, packageSettings.pathPackage / identifierPackageStubs / f'{identifierStub}.py')
	return identifierStub

def writeSignatureStubs() -> None:
	#=SIN= `sorted`: `Path.glob` yields in filesystem order, and the written modules must not change with the filesystem.
	boxOfPathFilenameStubsPackage: list[Path] = sorted(packageSettings.pathPackage.glob('*.pyi'))
	boxOfModulesPackage: list[str] = list(map(f'{packageSettings.identifierPackage}.{{}}'.format, map(attrgetter('stem'), boxOfPathFilenameStubsPackage)))
	boxOfModules: list[str] = [*boxOfModulesTypeshed, *boxOfModulesPackage]
	boxOfIdentifierStubs: list[str] = list(map(writeSignatureStub, boxOfModules
		, [*map(getPathFilenameTypeshed, boxOfModulesTypeshed), *boxOfPathFilenameStubsPackage]
		, [*repeat(str.isidentifier, len(boxOfModulesTypeshed)), *map(attrgetter('__contains__'), map(getIdentifiersClass, boxOfModulesPackage))]))
	write_astModule(Make.Module([
		Make.ImportFrom('types', [Make.alias('ModuleType')])
		, Make.ImportFrom(f'{packageSettings.identifierPackage}.{identifierPackageStubs}', list(map(Make.alias, boxOfIdentifierStubs)))
		, Make.AnnAssign(Make.Name('lookupSignatureStubs', Make.Store()), Make.Subscript(Make.Name('dict'), Make.Tuple([Make.Name('str'), Make.Name('ModuleType')]))
			, Make.Dict(list(map(Make.Constant, boxOfModules)), list(map(Make.Name, boxOfIdentifierStubs))))
	]), packageSettings.pathPackage / identifierPackageStubs / '__init__.py', keepImportsUnused=True)

if __name__ == '__main__':
	writeSignatureStubs()
