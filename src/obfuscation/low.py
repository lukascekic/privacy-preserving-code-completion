"""Low obfuscation strategy - rename local variables only."""

import ast
from typing import Set


class LocalVariableRenamer(ast.NodeTransformer):
    """AST transformer that renames local variables while preserving function signatures."""

    def __init__(self):
        self.scopes: list[dict[str, str]] = []
        self.var_counter = 0

    def _enter_scope(self, params: Set[str]):
        """Enter a new scope with the given parameter names preserved."""
        self.scopes.append({"params": params, "renames": {}})

    def _exit_scope(self):
        """Exit the current scope."""
        self.scopes.pop()

    def _get_rename(self, name: str) -> str:
        """Get the renamed version of a variable, or original if not renamed."""
        for scope in reversed(self.scopes):
            if name in scope["renames"]:
                return scope["renames"][name]
        return name

    def _is_param(self, name: str) -> bool:
        """Check if name is a parameter in any active scope."""
        for scope in reversed(self.scopes):
            if name in scope["params"]:
                return True
        return False

    def _add_local(self, name: str) -> str:
        """Add a local variable to current scope and return its new name."""
        if not self.scopes:
            return name
        if self._is_param(name):
            return name
        if name in self.scopes[-1]["renames"]:
            return self.scopes[-1]["renames"][name]

        new_name = f"v{self.var_counter}"
        self.var_counter += 1
        self.scopes[-1]["renames"][name] = new_name
        return new_name

    def _extract_params(self, args: ast.arguments) -> Set[str]:
        """Extract parameter names from function arguments."""
        params = set()
        for arg in args.args:
            params.add(arg.arg)
        for arg in args.posonlyargs:
            params.add(arg.arg)
        for arg in args.kwonlyargs:
            params.add(arg.arg)
        if args.vararg:
            params.add(args.vararg.arg)
        if args.kwarg:
            params.add(args.kwarg.arg)
        return params

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        params = self._extract_params(node.args)
        self._enter_scope(params)

        # Visit body but not the function name or args
        node.body = [self.visit(stmt) for stmt in node.body]
        node.decorator_list = [self.visit(d) for d in node.decorator_list]

        self._exit_scope()
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AsyncFunctionDef:
        params = self._extract_params(node.args)
        self._enter_scope(params)

        node.body = [self.visit(stmt) for stmt in node.body]
        node.decorator_list = [self.visit(d) for d in node.decorator_list]

        self._exit_scope()
        return node

    def visit_Lambda(self, node: ast.Lambda) -> ast.Lambda:
        params = self._extract_params(node.args)
        self._enter_scope(params)
        node.body = self.visit(node.body)
        self._exit_scope()
        return node

    def visit_Name(self, node: ast.Name) -> ast.Name:
        if isinstance(node.ctx, ast.Store):
            node.id = self._add_local(node.id)
        elif isinstance(node.ctx, (ast.Load, ast.Del)):
            node.id = self._get_rename(node.id)
        return node

    def visit_NamedExpr(self, node: ast.NamedExpr) -> ast.NamedExpr:
        # Walrus operator := assigns to target
        node.target = self.visit(node.target)
        node.value = self.visit(node.value)
        return node


class LowObfuscation:
    """Renames local variables while preserving function signatures."""

    @property
    def name(self) -> str:
        return "low"

    def obfuscate(self, code: str) -> str:
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return code

        transformer = LocalVariableRenamer()
        transformed = transformer.visit(tree)
        ast.fix_missing_locations(transformed)

        return ast.unparse(transformed)
