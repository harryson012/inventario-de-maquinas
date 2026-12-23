"""Estoque de peças, manutenção por máquina e licenças."""

import json
from datetime import date, timedelta

import pytest

from inventario import ativos, chamados, config, estoque, licencas, pedidos, troca
from tests.test_equipe import INVENTARIO_FALSO, ler, logado, pc, recusa


def soma(nome="SSD 480 GB"):
    return next(p for p in estoque.pecas() if p["nome"] == nome)


def test_dinheiro():
    for texto, valor in (("1.234,56", 1234.56), ("R$ 210,5", 210.5), ("1234.56", 1234.56), ("1.234", 1234), ("", 0), (None, 0), (32, 32)):
        assert estoque.dinheiro(texto) == valor
    for ruim in ("caro", "-5", "1e12"):
        with pytest.raises(ValueError):
            estoque.dinheiro(ruim)
    assert estoque.reais(1234.5) == "R$ 1.234,50"


def test_entrada_saida_e_acerto():
    estoque.salvar_peca({"nome": "SSD 480 GB", "minimo": "2", "custo": "200", "quantidade": "3"}, "Harry")
    p = soma()
    assert p["quantidade"] == 3 and not estoque.acabando(p)
    with pytest.raises(ValueError):
        estoque.salvar_peca({"nome": "ssd 480 gb"}, "Harry")
    estoque.movimentar({"id": p["id"], "tipo": "entrada", "quantidade": 2, "custo": "250,00"}, "Harry")
    assert soma()["quantidade"] == 5 and soma()["custo"] == 250
    ativos.registrar_este_computador(pc("PC-01", "A1"))
    maquina = ativos.ler_todos()[0]["id"]
    for ruim in ({"quantidade": 6}, {"quantidade": 0}, {"quantidade": "x"}, {"quantidade": 1, "maquina": "pc-nada"}, {"quantidade": 1, "data": (date.today() + timedelta(days=2)).isoformat()}):
        with pytest.raises(ValueError):
            estoque.movimentar({"id": p["id"], "tipo": "saida", **ruim}, "Harry")
    estoque.movimentar({"id": p["id"], "tipo": "saida", "quantidade": 3, "maquina": maquina}, "Harry")
    assert estoque.acabando(soma()) and estoque.custos() == {maquina: 750}
    estoque.movimentar({"id": p["id"], "tipo": "acerto", "quantidade": 4}, "Harry")
    assert soma()["quantidade"] == 4 and estoque.custos() == {maquina: 750}
    estoque.arquivar(p["id"])
    assert not estoque.pecas() and estoque.da_maquina(maquina)[0]["texto"] == "3 SSD 480 GB"
    for falso in ("../../x", "", "0" * 32):
        with pytest.raises(ValueError):
            estoque.movimentar({"id": falso, "tipo": "entrada", "quantidade": 1}, "Harry")


def test_le_a_baixa_do_sistema_de_chamados():
    estoque.salvar_peca({"nome": "Mouse", "quantidade": 5}, "Harry")
    config.gravar_json(estoque.pasta("movimentos") / ("d" * 32 + ".json"), {"tipo": "saida", "peca": soma("Mouse")["id"], "quantidade": -2, "custo": 64.0, "maquina": "", "data": date.today().isoformat(),
                                                                            "quem": "Bia", "chamado": 12, "descricao": "Mouse parado"})
    (estoque.pasta("movimentos") / ("e" * 32 + ".json")).write_text('{"tipo": "roubo", "quantidade": -99}')
    assert soma("Mouse")["quantidade"] == 3 and estoque.movimentos()[0]["chamado"] in (0, 12)


def test_servico_e_quando_trocar():
    ativos.registrar_este_computador(pc("PC-01", "A1"))
    a, = ativos.ler_todos()
    with pytest.raises(ValueError):
        estoque.anotar_servico({"id": a["id"], "custo": "380"}, "Harry")
    estoque.salvar_peca({"nome": "Fonte", "quantidade": 1, "custo": "100"}, "Harry")
    estoque.anotar_servico({"id": a["id"], "descricao": "Mão de obra", "custo": "1.000,00", "peca": soma("Fonte")["id"], "quantidade": "1"}, "Harry")
    assert estoque.custos(365)[a["id"]] == 1100 and soma("Fonte")["quantidade"] == 0
    estoque.anotar_servico({"id": a["id"], "descricao": "Antigo", "custo": "900", "data": (date.today() - timedelta(days=500)).isoformat()}, "Harry")
    assert estoque.custos(365)[a["id"]] == 1100 and estoque.custos()[a["id"]] == 2000
    ativos.salvar_ativo(dict(a, valor="2.000,00", compra="2020-01-01"))
    ativos.registrar_este_computador(pc("PC-01", "A1"))  # ler de novo não apaga o valor
    a, = ativos.ler_todos()
    assert a["valor"] == 2000
    t = troca.lista([a])[0][1]
    assert "R$ 1.100,00 em peças e serviços em 12 meses, 55% do que custou" in t["motivos"] and t["situacao"] == troca.AGORA
    assert any(c["tipo"] == "troca" and "PC-01" in c["texto"] for c in chamados.compras([a]))
    chamados.anotar([a])
    assert json.loads((config.pasta_dados() / chamados.ARQUIVO).read_text(encoding="utf-8"))["compras"]


def test_licencas():
    hoje = date(2026, 12, 23)
    inv = pc("PC-01", "A1")
    inv["programas"] = [{"nome": "Microsoft 365 Apps - pt-br", "versao": "16", "fabricante": "Microsoft"}]
    ativos.registrar_este_computador(inv)
    licencas.salvar({"nome": "Microsoft 365", "busca": "MICROSOFT 365", "quantidade": 1, "vence": "2027-01-10", "custo": "100", "ciclo": "mes"})
    licencas.salvar({"nome": "Antivírus", "quantidade": 2, "em_uso": 3, "vence": "2026-12-01", "custo": "600"})
    licencas.salvar({"nome": "Editor", "quantidade": 5, "em_uso": 1})
    todas = licencas.ler_todas(ativos.ler_todos(), hoje)
    assert [l["nome"] for l in todas] == ["Antivírus", "Microsoft 365", "Editor"] and licencas.por_ano(todas) == 1800
    assert [t for t, _ in todas[0]["avisos"]] == ["venceu", "falta"] and todas[1]["avisos"][0][1] == "vence em 18 dias, em 10/01/2027" and todas[1]["usadas"] == 1 and not todas[2]["avisos"]
    for ruim in ({"nome": ""}, {"nome": "X y", "quantidade": 0.5}, {"nome": "X y", "vence": "ontem"}, {"nome": "X y", "id": "../x"}):
        with pytest.raises(ValueError):
            licencas.salvar(ruim)
    licencas.excluir(todas[2]["id"])
    assert len(licencas.ler_todas([])) == 2


def test_telas_e_acoes_pedem_login():
    s = logado(INVENTARIO_FALSO)
    s.salvar_peca({"nome": "Cabo <b>", "quantidade": 1, "minimo": 3})
    s.salvar_licenca({"nome": "Antivírus <i>", "quantidade": 1, "em_uso": 2})
    pagina = s.pagina()
    assert "Cabo &lt;b&gt;" in pagina and "2 em uso, 1 comprada" in pagina and "Cabo <b>" not in pagina and "Antivírus <i>" not in pagina
    s.sair_da_conta({})
    fora = s.pagina()
    assert "Entre na sua conta" in fora and "id='v-estoque'" not in fora and "Cabo" not in fora and "Antivírus &lt;" not in fora
    url = s.iniciar()
    try:
        for acao in ("peca", "peca-arquivar", "movimento", "servico", "manutencao", "licenca", "licenca-excluir"):
            assert recusa(url + acao, {})[0] == 401, acao
    finally:
        s.http.shutdown()


def test_pasta_nova_leva_o_estoque(tmp_path):
    estoque.salvar_peca({"nome": "Mouse", "quantidade": 5}, "Harry")
    licencas.salvar({"nome": "Editor"})
    equipe = tmp_path / "equipe"
    equipe.mkdir()
    ativos.escolher_pasta(str(equipe))
    assert soma("Mouse")["quantidade"] == 5 and licencas.ler_todas([])[0]["nome"] == "Editor" and (equipe / "estoque" / "pecas").is_dir()


def test_resposta_com_o_que_o_chamado_espera():
    from inventario import telas
    r = pedidos._ler_resposta({"situacao": "em_atendimento", "tecnico": "Harry", "aguardando": "Peça (SSD)"})
    lista = telas.lista_pedidos([{"id": "a", "descricao": "Parou", "enviado": "2026-12-20T10:00:00", "resposta": r}])
    assert "Harry está atendendo. Aguardando: Peça (SSD)" in lista
