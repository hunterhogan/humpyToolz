from __future__ import annotations

from hunterMakesPy import PackageSettings, raiseIfNone
from hunterMakesPy.kitFilesystem import writePython
from itertools import chain, groupby, repeat
from more_itertools import unique_justseen
from operator import attrgetter
from typeshed_client import finder
from typing import override, TYPE_CHECKING
import ast

if TYPE_CHECKING:
	from collections.abc import Iterable, Iterator
	from pathlib import Path

boxOfModulesTypeshed: tuple[str, ...] = ('builtins', 'functools', 'itertools')
identifierPackageStubs: str = '_signatureStubs'
packageSettings: PackageSettings = PackageSettings(identifierPackageFALLBACK='humpyToolz')

def getNameOverloaded(ast_stmt: ast.stmt) -> str | None:
	if isinstance(ast_stmt, ast.FunctionDef) and any(map(isOverload, ast_stmt.decorator_list)):
		return ast_stmt.name
	return None

def isOverload(ast_expr: ast.expr) -> bool:
	return ast.unparse(ast_expr) in {'overload', 'typing.overload'}

def makeDefaultKeyword(ast_expr: ast.expr | None) -> ast.expr | None:
	if ast_expr is None:
		return None
	return ast.Constant(...)

def makeImplementation(groupOverloads: tuple[str | None, Iterator[ast.stmt]]) -> list[ast.stmt]:
	nameOverloaded, statements = groupOverloads
	if nameOverloaded is None:
		return list(statements)
	return [*statements, ast.FunctionDef(name=nameOverloaded
		, args=ast.arguments(posonlyargs=[], args=[], vararg=ast.arg('args'), kwonlyargs=[], kw_defaults=[], kwarg=ast.arg('kwargs'), defaults=[])
		, body=[ast.Expr(ast.Constant(...))], decorator_list=[], returns=None, type_params=[])]

def addImplementations(statements: Iterable[ast.stmt]) -> list[ast.stmt]:
	return list(chain.from_iterable(map(makeImplementation, groupby(unique_justseen(statements, key=ast.dump), key=getNameOverloaded))))

class SignatureStub(ast.NodeTransformer):

	@override
	def visit(self, node: ast.AST) -> ast.AST | list[ast.stmt] | None:
		if isinstance(node, ast.stmt) and not isinstance(node, (ast.AsyncFunctionDef, ast.ClassDef, ast.FunctionDef, ast.If)):
			return None
		return super().visit(node)

	@override
	def visit_Module(self, node: ast.Module) -> ast.Module:
		self.generic_visit(node)
		node.body = [ast.Import([ast.alias('sys')]), ast.Import([ast.alias('typing')]), *addImplementations(node.body)]
		return node

	@override
	def visit_If(self, node: ast.If) -> ast.If | None:
		self.generic_visit(node)
		node.body = addImplementations(node.body)
		node.orelse = addImplementations(node.orelse)
		if not node.body and not node.orelse:
			return None
		node.body = node.body or [ast.Pass()]
		return node

	@override
	def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef | None:
		self.generic_visit(node.args)
		node.args.defaults = list(repeat(ast.Constant(...), len(node.args.defaults)))
		node.args.kw_defaults = list(map(makeDefaultKeyword, node.args.kw_defaults))
		node.body = [ast.Expr(ast.Constant(...))]
		if any(map(isOverload, node.decorator_list)):
			node.decorator_list = [ast.Attribute(ast.Name('typing'), 'overload')]
		else:
			node.decorator_list = []
		node.returns = None
		node.type_params = []
		return node

	@override
	def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.FunctionDef | None:
		return self.visit_FunctionDef(ast.FunctionDef(name=node.name, args=node.args, body=node.body, decorator_list=node.decorator_list
			, returns=node.returns, type_params=node.type_params))

	@staticmethod
	@override
	def visit_arg(node: ast.arg) -> ast.arg:
		node.annotation = None
		return node

	@staticmethod
	@override
	def visit_ClassDef(node: ast.ClassDef) -> list[ast.stmt] | None:
		nameConstructor: str = '__new__'
		if any(map(ConstructorStub.isInitializer, ast.walk(node))):
			nameConstructor = '__init__'
		astModuleClass: ast.Module = ast.Module(node.body, [])
		ConstructorStub(node.name, nameConstructor).generic_visit(astModuleClass)
		return astModuleClass.body

class ConstructorStub(SignatureStub):

	def __init__(self, nameClass: str, nameConstructor: str) -> None:
		self.nameClass: str = nameClass
		self.nameConstructor: str = nameConstructor

	@staticmethod
	def isInitializer(node: ast.AST) -> bool:
		return isinstance(node, ast.FunctionDef) and node.name == '__init__'

	@override
	def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef | None:
		if node.name != self.nameConstructor:
			return None
		super().visit_FunctionDef(node)
		node.name = self.nameClass
		if node.args.posonlyargs:
			node.args.posonlyargs = node.args.posonlyargs[1:]
		else:
			node.args.args = node.args.args[1:]
		return node

	@staticmethod
	@override
	def visit_ClassDef(node: ast.ClassDef) -> None:
		return None

def getPathFilenameTypeshed(identifierModule: str) -> Path:
	return raiseIfNone(finder.get_stub_file(identifierModule))

def writeSignatureStub(identifierModule: str, pathFilenameStub: Path) -> str:
	identifierStub: str = identifierModule.rpartition('.')[2]
	writePython(ast.unparse(ast.fix_missing_locations(SignatureStub().visit_Module(ast.parse(pathFilenameStub.read_text(encoding='utf-8')))))
		, packageSettings.pathPackage / identifierPackageStubs / f'{identifierStub}.py')
	return identifierStub

def writeSignatureStubs() -> None:
	#=SIN= `sorted`: `Path.glob` yields in filesystem order, and the written modules must not change with the filesystem.
	boxOfPathFilenameStubsPackage: list[Path] = sorted(packageSettings.pathPackage.glob('*.pyi'))
	boxOfModules: list[str] = [*boxOfModulesTypeshed
		, *map(f'{packageSettings.identifierPackage}.{{}}'.format, map(attrgetter('stem'), boxOfPathFilenameStubsPackage))]
	boxOfIdentifierStubs: list[str] = list(map(writeSignatureStub, boxOfModules
		, [*map(getPathFilenameTypeshed, boxOfModulesTypeshed), *boxOfPathFilenameStubsPackage]))
	writePython(ast.unparse(ast.fix_missing_locations(ast.Module([
		ast.ImportFrom('types', [ast.alias('ModuleType')], 0)
		, ast.ImportFrom(f'{packageSettings.identifierPackage}.{identifierPackageStubs}', list(map(ast.alias, boxOfIdentifierStubs)), 0)
		, ast.AnnAssign(ast.Name('lookupSignatureStubs', ast.Store()), ast.Subscript(ast.Name('dict'), ast.Tuple([ast.Name('str'), ast.Name('ModuleType')]))
			, ast.Dict(list(map(ast.Constant, boxOfModules)), list(map(ast.Name, boxOfIdentifierStubs))), simple=1)
	], [])))
		, packageSettings.pathPackage / identifierPackageStubs / '__init__.py', keepImportsUnused=True)

if __name__ == '__main__':
	writeSignatureStubs()
