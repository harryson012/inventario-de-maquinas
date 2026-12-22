import os

from inventario import __main__ as programa
from inventario import janelas
from inventario.atualizar import VARIAVEL


def test_so_fecha_a_janela_antiga_quando_vem_de_uma_atualizacao(monkeypatch, tmp_path):
    fechadas = []
    monkeypatch.setattr(programa, "fechar_anteriores", lambda: fechadas.append(1))
    monkeypatch.setattr(programa, "abrir_janela", lambda url: None)
    monkeypatch.setattr(programa.Servidor, "coletar", lambda self: None)
    monkeypatch.setattr(programa.Servidor, "esperar_fechar", lambda self: None)
    monkeypatch.delenv(VARIAVEL, raising=False)
    programa.abrir_programa()
    assert not fechadas
    os.environ[VARIAVEL] = "1.6.0"
    programa.abrir_programa()
    assert fechadas and VARIAVEL not in os.environ


def test_titulos_batem_com_as_paginas():
    from inventario import config, telas
    from inventario.relatorio import gerar_html
    from tests.test_relatorio import INVENTARIO_FALSO
    paginas = (telas.abertura(config.carregar()), telas.instalacao(config.carregar(), False, ""))
    assert all(any(f"<title>{t}</title>" in p for t in janelas.titulos()) for p in paginas)
    assert "<title>Inventário de PC-SUPORTE-01</title>" in gerar_html(INVENTARIO_FALSO)
