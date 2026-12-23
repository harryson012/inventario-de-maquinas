import hashlib
import json
import urllib.error
import urllib.request
from urllib.parse import unquote

import pytest

from inventario import atualizar, contas, enviar
from inventario.servidor import Servidor
from tests.test_relatorio import INVENTARIO_FALSO


def post(url, dados=None, **cabecalhos):
    pedido = urllib.request.Request(url, json.dumps(dados or {}).encode(), cabecalhos)
    return json.load(urllib.request.urlopen(pedido, timeout=10))


def logado(*args, **opcoes):
    """Servidor com um administrador conectado."""
    s = Servidor(*args, **opcoes)
    s.sessao = contas.entrar(contas.criar("Harry", "harry", "segredo-123", contas.ADMIN)[0]["id"])
    return s


def test_compara_versoes_como_numero():
    assert atualizar.e_mais_nova("1.10.0", "1.9.3")
    assert not atualizar.e_mais_nova("1.3.0", "1.3.0")
    assert not atualizar.e_mais_nova("1.2.9", "1.3.0")


def test_download_adulterado_e_recusado(tmp_path):
    origem, destino = tmp_path / "a.exe", tmp_path / "b.exe"
    origem.write_bytes(b"programa")
    info = {"url": origem.as_uri(), "sha256": hashlib.sha256(b"programa").hexdigest()}
    atualizar.baixar(info, destino)
    assert destino.read_bytes() == b"programa"
    with pytest.raises(RuntimeError):
        atualizar.baixar(dict(info, sha256="0" * 64), destino)
    assert not destino.exists()


def test_troca_do_exe(tmp_path):
    atual, novo = tmp_path / "P.exe", tmp_path / "P.novo.exe"
    atual.write_text("velho")
    novo.write_text("novo")
    atualizar.trocar(atual, novo)
    assert atual.read_text() == "novo"
    assert (tmp_path / "P.antigo.exe").read_text() == "velho"


def test_relatorio_nao_leva_dados_pessoais():
    from inventario.relatorio import gerar_html
    url = unquote(enviar.endereco_github(INVENTARIO_FALSO, "o vídeo está errado"))
    pagina = gerar_html(enviar.sem_dados_pessoais(INVENTARIO_FALSO))
    for segredo in ("ABC1234", "PC-SUPORTE-01", "192.168.0.10", "Google Chrome"):
        assert segredo not in url and segredo not in pagina
    assert "usuário harry" not in pagina
    assert "Intel UHD Graphics 630" in url and "o vídeo está errado" in url


def test_endereco_do_github_tem_tamanho_limitado():
    muitos = [dict(INVENTARIO_FALSO["drivers"]["lista"][0], dispositivo=f"Aparelho ç {n}") for n in range(300)]
    inv = dict(INVENTARIO_FALSO, drivers=dict(INVENTARIO_FALSO["drivers"], lista=muitos))
    assert len(enviar.endereco_github(inv, "ã" * 1500)) < 16000
    assert len(enviar.endereco_github(inv, "curto")) <= enviar.LIMITE_URL + 100


def test_servidor_so_atende_com_o_codigo_e_o_host_certos():
    s = Servidor(INVENTARIO_FALSO, abrir_navegador=lambda url: None)
    endereco = s.iniciar()
    assert b"PC-SUPORTE-01" in urllib.request.urlopen(endereco).read()
    assert post(endereco + "progresso")["fase"] == "parado"
    for url, cab in ((f"http://{s.host}/", {}), (f"http://{s.host}/errado/progresso", {}),
                     (endereco + "progresso", {"Host": "site-malicioso.com"})):
        with pytest.raises(urllib.error.HTTPError):
            post(url, **cab)


def test_botao_atualizar_mostra_erro_e_sucesso(monkeypatch):
    fim = []
    s = Servidor(INVENTARIO_FALSO, encerrar=lambda: fim.append(1))
    monkeypatch.setattr(atualizar, "instalar", lambda p: (_ for _ in ()).throw(OSError("sem internet")))
    s._instalar()
    assert s.estado["fase"] == "erro" and "sem internet" in s.estado["mensagem"]
    monkeypatch.setattr(atualizar, "instalar", lambda p: None)
    s._instalar()
    assert s.estado["fase"] == "em-dia" and not fim
