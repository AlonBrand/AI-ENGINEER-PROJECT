"""The skeleton installs and every subpackage imports."""

import importlib

import pytest


@pytest.mark.parametrize("name", ["db", "retrieval", "server", "agent"])
def test_subpackage_imports(name):
    importlib.import_module(f"novaops.{name}")
