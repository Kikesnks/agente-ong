"""Tests unitarios de helpers de `ui/app.py`, sin `AppTest` (E2E cubierto en
`test_app_smoke.py`).

`_sync_streamlit_secrets_to_env` (T5e, R3.6): confirma que copia CUALQUIER clave de
`st.secrets` a `os.environ` sin lista blanca — en particular, las claves nuevas de LLM
(`DEEPSEEK_API_KEY`/`OPENAI_API_KEY`) entran por el mismo mecanismo que
`TAVILY_API_KEY`, sin necesidad de tocar la función.
"""

from __future__ import annotations

import os

from agente_ong.ui import app as app_module


def test_sync_streamlit_secrets_copies_new_llm_keys(monkeypatch) -> None:
    monkeypatch.setattr(app_module.st, "secrets", {"DEEPSEEK_API_KEY": "sk-deepseek-test"})
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    app_module._sync_streamlit_secrets_to_env()

    assert os.environ["DEEPSEEK_API_KEY"] == "sk-deepseek-test"


def test_sync_streamlit_secrets_copies_openai_key_too(monkeypatch) -> None:
    monkeypatch.setattr(app_module.st, "secrets", {"OPENAI_API_KEY": "sk-openai-test"})
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    app_module._sync_streamlit_secrets_to_env()

    assert os.environ["OPENAI_API_KEY"] == "sk-openai-test"


def test_sync_streamlit_secrets_does_not_override_existing_env_var(monkeypatch) -> None:
    """Contrato `if key not in os.environ` (app.py:88): una variable ya presente en el
    proceso gana sobre `st.secrets`, igual que ya vale para TAVILY_API_KEY."""
    monkeypatch.setattr(app_module.st, "secrets", {"DEEPSEEK_API_KEY": "sk-from-secrets"})
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-from-env")

    app_module._sync_streamlit_secrets_to_env()

    assert os.environ["DEEPSEEK_API_KEY"] == "sk-from-env"


def test_sync_streamlit_secrets_with_empty_secrets_does_nothing(monkeypatch) -> None:
    monkeypatch.setattr(app_module.st, "secrets", {})
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    app_module._sync_streamlit_secrets_to_env()  # no debe lanzar

    assert "DEEPSEEK_API_KEY" not in os.environ
