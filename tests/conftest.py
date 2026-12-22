import pytest


@pytest.fixture(autouse=True)
def dados_do_teste(tmp_path_factory, monkeypatch):
    """Cada teste usa uma pasta de dados própria, nunca a do usuário."""
    monkeypatch.setenv("INVENTARIO_DADOS", str(tmp_path_factory.mktemp("dados")))
