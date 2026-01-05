"""Tests for obfuscation strategies."""

import ast

import pytest

from src.obfuscation import HighObfuscation, LowObfuscation, MediumObfuscation, NoObfuscation


class TestNoObfuscation:
    """Tests for NoObfuscation strategy."""

    def test_name(self):
        strategy = NoObfuscation()
        assert strategy.name == "none"

    def test_returns_semantically_equivalent_code(self):
        strategy = NoObfuscation()
        code = "def foo(x):\n    y = x + 1\n    return y"
        result = strategy.obfuscate(code)
        # Result should be valid Python with same AST structure
        assert ast.dump(ast.parse(result)) == ast.dump(ast.parse(code))


class TestLowObfuscation:
    """Tests for LowObfuscation strategy."""

    def test_name(self):
        strategy = LowObfuscation()
        assert strategy.name == "low"

    def test_renames_local_variables(self):
        strategy = LowObfuscation()
        code = "def foo(x):\n    y = x + 1\n    return y"
        result = strategy.obfuscate(code)
        assert "v0" in result
        assert "def foo(x)" in result

    def test_produces_valid_python(self):
        strategy = LowObfuscation()
        code = "def foo(x):\n    y = x + 1\n    z = y * 2\n    return z"
        result = strategy.obfuscate(code)
        ast.parse(result)


class TestMediumObfuscation:
    """Tests for MediumObfuscation strategy."""

    def test_name(self):
        strategy = MediumObfuscation()
        assert strategy.name == "medium"

    def test_removes_docstrings(self):
        strategy = MediumObfuscation()
        code = 'def foo(x):\n    """This is a docstring."""\n    return x'
        result = strategy.obfuscate(code)
        assert "docstring" not in result.lower()

    def test_preserves_function_names(self):
        strategy = MediumObfuscation()
        code = 'def my_function(arg1):\n    """Docstring."""\n    return arg1'
        result = strategy.obfuscate(code)
        assert "my_function" in result

    def test_preserves_parameter_names(self):
        strategy = MediumObfuscation()
        code = 'def foo(my_param):\n    """Docstring."""\n    return my_param'
        result = strategy.obfuscate(code)
        assert "my_param" in result

    def test_preserves_variable_names(self):
        strategy = MediumObfuscation()
        code = 'def foo(x):\n    """Docstring."""\n    my_var = x + 1\n    return my_var'
        result = strategy.obfuscate(code)
        assert "my_var" in result

    def test_produces_valid_python(self):
        strategy = MediumObfuscation()
        code = 'def foo(a, b):\n    """Docstring."""\n    x = a + b\n    return x'
        result = strategy.obfuscate(code)
        ast.parse(result)


class TestHighObfuscation:
    """Tests for HighObfuscation strategy."""

    def test_name(self):
        strategy = HighObfuscation()
        assert strategy.name == "high"

    def test_renames_all_identifiers(self):
        strategy = HighObfuscation()
        code = "def my_function(arg1, arg2):\n    y = arg1 + arg2\n    return y"
        result = strategy.obfuscate(code)
        assert "func0" in result
        assert "p0" in result
        assert "p1" in result
        assert "v0" in result

    def test_removes_docstrings(self):
        strategy = HighObfuscation()
        code = 'def foo(x):\n    """This is a docstring."""\n    return x'
        result = strategy.obfuscate(code)
        assert "docstring" not in result.lower()

    def test_produces_valid_python(self):
        strategy = HighObfuscation()
        code = 'def foo(a, b):\n    """Docstring."""\n    x = a + b\n    return x'
        result = strategy.obfuscate(code)
        ast.parse(result)


class TestEdgeCases:
    """Edge case tests for all strategies."""

    @pytest.fixture
    def strategies(self):
        return [NoObfuscation(), LowObfuscation(), MediumObfuscation(), HighObfuscation()]

    def test_empty_function(self, strategies):
        code = "def foo():\n    pass"
        for strategy in strategies:
            result = strategy.obfuscate(code)
            ast.parse(result)

    def test_invalid_syntax_returns_original(self, strategies):
        code = "def foo( invalid syntax"
        for strategy in strategies:
            result = strategy.obfuscate(code)
            assert result == code
