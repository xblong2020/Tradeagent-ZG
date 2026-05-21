import builtins
import importlib
import sys
import tomllib
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_google_genai_is_not_a_declared_dependency_because_mootdx_requires_old_httpx():
    with (ROOT / "pyproject.toml").open("rb") as f:
        pyproject = tomllib.load(f)

    dependencies = pyproject["project"]["dependencies"]
    optional_dependencies = pyproject["project"].get("optional-dependencies", {})

    assert not any(dep.startswith("langchain-google-genai") for dep in dependencies)
    assert not any(
        dep.startswith("langchain-google-genai")
        for extra_dependencies in optional_dependencies.values()
        for dep in extra_dependencies
    )


def test_google_client_imports_without_google_extra(monkeypatch):
    module_name = "tradingagents.llm_clients.google_client"
    original_module = sys.modules.pop(module_name, None)
    real_import = builtins.__import__

    def block_google_genai(name, *args, **kwargs):
        if name == "langchain_google_genai" or name.startswith(
            "langchain_google_genai."
        ):
            raise ImportError("blocked optional dependency")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", block_google_genai)

    try:
        module = importlib.import_module(module_name)
        client = module.GoogleClient("gemini-2.5-flash")

        with pytest.raises(ImportError, match="langchain-google-genai"):
            client.get_llm()
    finally:
        sys.modules.pop(module_name, None)
        if original_module is not None:
            sys.modules[module_name] = original_module
