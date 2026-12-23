"""Saúde do disco, antivírus, Windows, histórico, garantia e pedidos de ajuda."""

import base64
import copy
import json
import urllib.error
from datetime import date, timedelta

import pytest

from inventario import ativos, chamados, config, historico, pedidos, saude, telas
from inventario.enviar import sem_dados_pessoais
from inventario.painel import alertas_da_maquina
from inventario.relatorio import alertas, gerar_html, pontos
from inventario.servidor import Servidor
from tests.test_ativos import pc
from tests.test_botoes import post
from tests.test_relatorio import INVENTARIO_FALSO

HOJE = date.today()
RUIM = {"discos": {"nome": "Samsung SSD 870 EVO", "tipo": 4, "saude": 2, "barramento": 11}, "prever": None,
        "antivirus": [{"nome": "Windows Defender", "estado": 393472}], "defender": {"existe": True, "ligado": False, "assinatura": ""},
        "datas": ["1/5/2024 12:00:00 AM", "", "lixo", (HOJE - timedelta(days=74)).strftime("%m/%d/%Y")], "reiniciar": True}
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 30


def com(**partes):
    return dict(copy.deepcopy(INVENTARIO_FALSO), **partes)


def test_interpreta_o_que_o_windows_responde():
    s = saude.interpretar(RUIM)
    assert s["discos"] == [{"nome": "Samsung SSD 870 EVO", "tipo": "SSD", "situacao": "falha"}]
    assert not s["antivirus"][0]["ligado"] and saude.dias_sem_atualizar(s) == 74 and s["windows"]["reiniciar"]
    assert [c for c, _ in saude.problemas(s)] == ["disco_falha", "antivirus", "windows"]
    bom = saude.interpretar({"discos": [{"nome": "WD Blue", "tipo": 3, "saude": 0}, {"nome": "Pendrive", "tipo": 0, "saude": 0, "barramento": 7}],
                             "antivirus": [{"nome": "Windows Defender", "estado": 393472}, {"nome": "Avast", "estado": 266240}], "datas": HOJE.isoformat()})
    assert [d["nome"] for d in bom["discos"]] == ["WD Blue"] and bom["antivirus"][0]["nome"] == "Avast" and saude.problemas(bom) == []
    assert saude.interpretar({"prever": "WD Blue", "discos": {"nome": "WD Blue", "saude": 0}})["discos"][0]["situacao"] == "falha"


def test_sem_resposta_nao_inventa_problema():
    vazia = saude.interpretar({})
    assert saude.problemas(vazia) == [] and saude.dias_sem_atualizar(vazia) is None
    pagina = gerar_html(com(saude=vazia))
    assert "O Windows não informou" in pagina and "Antivírus desligado" not in pagina
    assert "O Windows não informou" in gerar_html(INVENTARIO_FALSO)  # leitura salva por uma versão antiga


def test_disco_falhando_vem_antes_de_tudo():
    inv = com(saude=saude.interpretar(RUIM))
    lista = pontos(inv)
    assert "pode parar" in lista[0]["titulo"] and "Disco C: quase cheio" == lista[1]["titulo"]
    assert "Saúde do disco: Samsung SSD 870 EVO com sinal de falha" in alertas(inv)
    limpo = com(discos=[], drivers={"verificacao": "ok", "mensagem": "", "lista": []})
    limpo["hardware"]["memoria_total_gb"] = 16
    assert "Tudo certo nesta máquina" in gerar_html(limpo)


def test_problemas_de_saude_chegam_ao_sistema_de_chamados():
    inv = pc("PC-1", "AAA1")
    inv["saude"] = saude.interpretar(RUIM)
    ativos.registrar_este_computador(inv)
    inv["saude"] = saude.VAZIA  # leitura que falhou não apaga o que já se sabia
    ativos.registrar_este_computador(inv)
    ativo, = ativos.ler_todos()
    assert {"Disco falhando", "Segurança"} <= {t for t, _ in alertas_da_maquina(ativo)}
    textos = chamados.montar([ativo])[0]["alertas"]
    assert any(t.startswith("Saúde do disco") for t in textos) and "Antivírus desligado" in textos and "Windows sem atualizar há 74 dias" in textos


def test_historico_mostra_o_que_mudou():
    inv = com(programas=[{"nome": "7-Zip 24.08 (x64)", "versao": "24", "fabricante": ""}, {"nome": "Chrome", "versao": "1", "fabricante": ""}])
    inv["hardware"]["memoria_total_gb"] = 7.9
    assert historico.anotar(inv)["mudancas"] == []
    inv["hardware"]["memoria_total_gb"] = 3.9
    inv["programas"] = [{"nome": "7-Zip 25.01 (x64)", "versao": "25", "fabricante": ""}, {"nome": "AnyDesk", "versao": "9", "fabricante": ""}]
    textos = [m["texto"] for m in historico.anotar(inv)["mudancas"]]
    assert textos == ["Memória caiu de 7,9 GB para 3,9 GB", "AnyDesk instalado", "Chrome removido"]
    inv["programas"] = []  # leitura que falhou
    assert len(historico.anotar(inv)["mudancas"]) == 3
    pagina = gerar_html(dict(inv, historico=historico.anotar(inv)))
    assert "AnyDesk instalado" in pagina and "AnyDesk" not in gerar_html(sem_dados_pessoais(dict(inv, historico=historico.anotar(inv))))


def test_ritmo_do_disco():
    inv = com()
    inv["discos"][0].update(total_gb=237.0, livre_gb=41.0, uso_pct=82.7)
    historico.anotar(inv, HOJE - timedelta(days=30))
    inv["discos"][0].update(livre_gb=11.0, uso_pct=95.4)
    r = historico.anotar(inv)["ritmo"]["C:\\"]
    assert (r["encheu_gb"], r["dias"], r["faltam"]) == (30, 30, 11)
    assert "fica sem espaço em cerca de 11 dias" in gerar_html(dict(inv, historico=historico.anotar(inv)))
    inv["discos"][0].update(livre_gb=60.0)  # esvaziou: não há previsão
    assert historico.anotar(inv)["ritmo"] == {}


def test_garantia():
    a = {"compra": "2024-02-02", "garantia_meses": 36}
    assert ativos.fim_da_garantia(a, date(2026, 12, 22)) == (date(2027, 2, 2), 42)
    assert ativos.fim_da_garantia({"compra": "2023-08-31", "garantia_meses": 6})[0] == date(2024, 2, 29)
    assert ativos.fim_da_garantia({"compra": "", "garantia_meses": 12}) is None
    ativos.registrar_este_computador(pc("PC-1", "AAA1"))
    ativo, = ativos.ler_todos()
    ativos.salvar_ativo(dict(ativo, compra=(HOJE - timedelta(days=340)).isoformat(), garantia_meses="12"))
    ativos.registrar_este_computador(pc("PC-1", "AAA1"))  # a leitura seguinte não apaga
    ativo, = ativos.ler_todos()
    assert ativo["garantia_meses"] == 12
    s = Servidor(pc("PC-1", "AAA1"))
    pagina = s.pagina()
    assert "A garantia está acabando" in pagina and "Vence em" in pagina
    assert not any("arantia" in t for t in chamados.montar([ativo])[0]["alertas"])  # não vira chamado sozinha
    texto = "Modelo;Série;Comprado em;Garantia (meses)\nGalaxy A15;R1;02/02/2024;24\n"
    ativos.importar("a.csv", base64.b64encode(texto.encode()).decode())
    assert next(a for a in ativos.ler_todos() if a["serie"] == "R1")["compra"] == "2024-02-02"
    assert ativos.planilha(ativos.ler_todos())


def test_pedir_ajuda_e_acompanhar(tmp_path):
    equipe = tmp_path / "equipe"
    equipe.mkdir()
    ativos.escolher_pasta(str(equipe))
    s = Servidor(INVENTARIO_FALSO)
    url = s.iniciar()
    post(url + "pedir", {"descricao": "A impressora <b>parou</b>", "nome": "Ana", "setor": "RH", "urgente": True, "print": "data:image/png;base64," + base64.b64encode(PNG).decode()})
    arquivo, = (equipe / "pedidos").glob("*.json")
    pedido = json.loads(arquivo.read_text(encoding="utf-8"))
    assert arquivo.with_suffix(".png").read_bytes() == PNG and len(arquivo.stem) == 32
    assert pedido["solicitante"] == "Ana" and pedido["urgente"] and pedido["identidade"].startswith("pc-") and pedido["maquina"] == "PC-SUPORTE-01"
    lista = post(url + "pedidos")["lista"]
    assert "esperando a equipe" in lista and "<b>parou" not in lista
    assert pedidos.quem("x", "y") == ("Ana", "RH") and pedidos.esperando()
    for situacao, texto in (("aberto", "A equipe recebeu"), ("em_atendimento", "Harry está atendendo"), ("fechado", "Papel trocado")):
        config.gravar_json(arquivo, dict(pedido, resposta={"chamado": 7, "situacao": situacao, "tecnico": "Harry", "solucao": "Papel trocado", "atualizado": "2026-12-22T10:00:00"}))
        mudou, = pedidos.meus()[1]
        assert texto in " ".join(pedidos.aviso(mudou)) or situacao == "aberto"
        assert pedidos.meus()[1] == [] and texto in telas.lista_pedidos(pedidos.meus()[0])
    arquivo.unlink()  # a equipe limpa os antigos, e a resposta continua aqui
    assert "Papel trocado" in telas.lista_pedidos(pedidos.meus()[0]) and not pedidos.esperando()


def test_pedido_incompleto_ou_com_arquivo_errado(tmp_path):
    url = Servidor(INVENTARIO_FALSO).iniciar()
    for dados, motivo in (({"nome": "Ana", "descricao": " "}, "acontecendo"), ({"descricao": "parou tudo"}, "seu nome"),
                          ({"nome": "Ana", "descricao": "parou", "print": base64.b64encode(b"MZ executavel").decode()}, "PNG ou JPG")):
        with pytest.raises(urllib.error.HTTPError) as erro:
            post(url + "pedir", dados)
        assert motivo in json.load(erro.value)["erro"]
    assert not list((config.pasta_dados() / "pedidos").glob("*")) if (config.pasta_dados() / "pedidos").exists() else True
    with pytest.raises(urllib.error.HTTPError):
        post(url + "abrir", {"qual": "calc.exe"})
