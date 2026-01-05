"""High obfuscation strategy - aggressive identifier renaming and comment removal."""

import ast


class AggressiveRenamer(ast.NodeTransformer):
    """AST transformer that renames all identifiers and removes docstrings."""

    def __init__(self):
        self.var_counter = 0
        self.param_counter = 0
        self.func_counter = 0
        self.scopes: list[dict[str, str]] = []
        self.func_renames: dict[str, str] = {}

    def _enter_scope(self):
        self.scopes.append({})

    def _exit_scope(self):
        self.scopes.pop()

    def _get_rename(self, name: str) -> str:
        """Get renamed version from any active scope."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return name

    def _add_var(self, name: str) -> str:
        """Add variable to current scope."""
        if not self.scopes:
            return name
        if name not in self.scopes[-1]:
            new_name = f"v{self.var_counter}"
            self.var_counter += 1
            self.scopes[-1][name] = new_name
        return self.scopes[-1][name]

    def _rename_param(self, name: str) -> str:
        """Rename a parameter."""
        if not self.scopes:
            return name
        new_name = f"p{self.param_counter}"
        self.param_counter += 1
        self.scopes[-1][name] = new_name
        return new_name

    def _rename_func(self, name: str) -> str:
        """Rename a function."""
        if name not in self.func_renames:
            new_name = f"func{self.func_counter}"
            self.func_counter += 1
            self.func_renames[name] = new_name
        return self.func_renames[name]

    def _remove_docstring(self, body: list) -> list:
        """Remove docstring from body if present."""
        if not body:
            return body
        first = body[0]
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
            if isinstance(first.value.value, str):
                return body[1:]
        return body

    def _process_args(self, args: ast.arguments) -> ast.arguments:
        """Rename all parameters in arguments."""
        for arg in args.args:
            arg.arg = self._rename_param(arg.arg)
        for arg in args.posonlyargs:
            arg.arg = self._rename_param(arg.arg)
        for arg in args.kwonlyargs:
            arg.arg = self._rename_param(arg.arg)
        if args.vararg:
            args.vararg.arg = self._rename_param(args.vararg.arg)
        if args.kwarg:
            args.kwarg.arg = self._rename_param(args.kwarg.arg)
        return args

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        node.name = self._rename_func(node.name)
        self._enter_scope()

        node.args = self._process_args(node.args)
        node.body = self._remove_docstring(node.body)
        node.body = [self.visit(stmt) for stmt in node.body]
        node.decorator_list = [self.visit(d) for d in node.decorator_list]

        self._exit_scope()
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AsyncFunctionDef:
        node.name = self._rename_func(node.name)
        self._enter_scope()

        node.args = self._process_args(node.args)
        node.body = self._remove_docstring(node.body)
        node.body = [self.visit(stmt) for stmt in node.body]
        node.decorator_list = [self.visit(d) for d in node.decorator_list]

        self._exit_scope()
        return node

    def visit_Lambda(self, node: ast.Lambda) -> ast.Lambda:
        self._enter_scope()
        node.args = self._process_args(node.args)
        node.body = self.visit(node.body)
        self._exit_scope()
        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.ClassDef:
        # Keep class names for simplicity
        node.body = self._remove_docstring(node.body)
        node.body = [self.visit(stmt) for stmt in node.body]
        node.decorator_list = [self.visit(d) for d in node.decorator_list]
        node.bases = [self.visit(b) for b in node.bases]
        node.keywords = [self.visit(k) for k in node.keywords]
        return node

    def visit_Name(self, node: ast.Name) -> ast.Name:
        # Check if it's a function call reference
        if node.id in self.func_renames:
            node.id = self.func_renames[node.id]
        elif isinstance(node.ctx, ast.Store):
            node.id = self._add_var(node.id)
        elif isinstance(node.ctx, (ast.Load, ast.Del)):
            node.id = self._get_rename(node.id)
        return node

    def visit_NamedExpr(self, node: ast.NamedExpr) -> ast.NamedExpr:
        node.target = self.visit(node.target)
        node.value = self.visit(node.value)
        return node

    def visit_Module(self, node: ast.Module) -> ast.Module:
        node.body = self._remove_docstring(node.body)
        node.body = [self.visit(stmt) for stmt in node.body]
        return node


class HighObfuscation:
    """Aggressive obfuscation: renames all identifiers, removes comments/docstrings."""

    @property
    def name(self) -> str:
        return "high"

    def obfuscate(self, code: str) -> str:
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return code

        transformer = AggressiveRenamer()
        transformed = transformer.visit(tree)
        ast.fix_missing_locations(transformed)

        # ast.unparse automatically removes comments
        return ast.unparse(transformed)
