"""Medium obfuscation strategy - remove docstrings/comments, keep identifiers."""

import ast


class DocstringRemover(ast.NodeTransformer):
    """AST transformer that removes docstrings while preserving all identifiers."""

    def _remove_docstring(self, body: list) -> list:
        """Remove docstring from body if present."""
        if not body:
            return body
        first = body[0]
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
            if isinstance(first.value.value, str):
                return body[1:]
        return body

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        node.body = self._remove_docstring(node.body)
        node.body = [self.visit(stmt) for stmt in node.body]
        node.decorator_list = [self.visit(d) for d in node.decorator_list]
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AsyncFunctionDef:
        node.body = self._remove_docstring(node.body)
        node.body = [self.visit(stmt) for stmt in node.body]
        node.decorator_list = [self.visit(d) for d in node.decorator_list]
        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.ClassDef:
        node.body = self._remove_docstring(node.body)
        node.body = [self.visit(stmt) for stmt in node.body]
        node.decorator_list = [self.visit(d) for d in node.decorator_list]
        node.bases = [self.visit(b) for b in node.bases]
        node.keywords = [self.visit(k) for k in node.keywords]
        return node

    def visit_Module(self, node: ast.Module) -> ast.Module:
        node.body = self._remove_docstring(node.body)
        node.body = [self.visit(stmt) for stmt in node.body]
        return node


class MediumObfuscation:
    """Removes docstrings and comments while preserving all identifiers.

    This creates a middle ground between low (variable renaming only)
    and high (rename everything + strip docs) obfuscation.
    """

    @property
    def name(self) -> str:
        return "medium"

    def obfuscate(self, code: str) -> str:
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return code

        transformer = DocstringRemover()
        transformed = transformer.visit(tree)
        ast.fix_missing_locations(transformed)

        # ast.unparse automatically removes comments
        return ast.unparse(transformed)
