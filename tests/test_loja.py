import pytest

from inventario import config, instalar, instalar_drivers, loja
from inventario.servidor import Servidor
from tests.test_botoes import logado, post
from tests.test_instalar_drivers import UID, inventario, lista_com_oferta


@pytest.fixture
def na_loja(monkeypatch):
    monkeypatch.setattr(loja, "familia", lambda: "teste_123")


def test_versao_comum_continua_completa():
    assert not loja.na_loja()
    pagina = Servidor(inventario(lista_com_oferta(), fabricante="Dell")).pagina()
    assert f"data-uid='{UID}'" in pagina and "class='btn mini ferramenta'" in pagina and 'id="b-atualizar" title' in pagina


def test_versao_da_loja_nao_instala_nada(na_loja):
    s = logado(inventario(lista_com_oferta(), fabricante="Dell"))
    pagina = s.pagina()
    assert "data-uid=" not in pagina and "class='btn mini ferramenta'" not in pagina
    assert "ms-settings:windowsupdate-optionalupdates" in pagina and "https://www.dell.com/support/drivers" in pagina
    assert 'id="b-atualizar" hidden' in pagina and "ms-settings:startupapps" in pagina and "Verificar de novo" in pagina
    url = s.iniciar()
    assert post(url + "versao")["nova"] is False
    for acao in ("atualizar", "distribuir", "drivers-instalar", "ferramenta", "inicio", "instalar"):
        with pytest.raises(Exception):
            post(url + acao, {"codigos": [UID], "id": "dell"})
    assert not s.instalando and s.estado["fase"] == "parado"
    with pytest.raises(RuntimeError):
        instalar_drivers.pedir([UID])
    with pytest.raises(RuntimeError):
        instalar.mudar_inicio("fundo")


def test_dados_ficam_na_pasta_do_pacote(na_loja, monkeypatch, tmp_path):
    monkeypatch.delenv("INVENTARIO_DADOS")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert config.pasta_dados() == tmp_path / "Packages/teste_123/LocalState"
