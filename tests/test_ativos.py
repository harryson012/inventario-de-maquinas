import base64
import copy
import io
import json
import threading
import time
import urllib.request

import pytest
from openpyxl import Workbook, load_workbook

from inventario import ativos, config
from inventario.maquina import interpretar
from inventario.servidor import Servidor
from tests.test_botoes import logado, post
from tests.test_relatorio import INVENTARIO_FALSO


def pc(nome, serie, modelo="OptiPlex 3080", usuario="ana"):
    inv = copy.deepcopy(INVENTARIO_FALSO)
    inv["sistema"].update(maquina=nome, usuario=usuario)
    inv["maquina"].update(serie=serie, modelo=modelo, uuid="")
    return inv


def importar(texto, nome="lista.csv"):
    return ativos.importar(nome, base64.b64encode(texto.encode()).decode())


def test_identifica_modelos_de_verdade():
    dell = interpretar({"fabricante": "Dell Inc.", "modelo": "Latitude 5420", "serie": "7XK2P93", "chassi": 10})
    assert (dell["tipo"], dell["fabricante"], dell["modelo"]) == ("Notebook", "Dell", "Latitude 5420")
    lenovo = interpretar({"fabricante": "LENOVO", "modelo": "20W1S0AB00", "nome_comercial": "ThinkPad T14 Gen 2i", "chassi": 10})
    assert lenovo["modelo"] == "ThinkPad T14 Gen 2i (20W1S0AB00)"
    montado = interpretar({"fabricante": "System manufacturer", "modelo": "System Product Name", "serie": "To be filled by O.E.M.",
                           "placa_fabricante": "ASUSTeK COMPUTER INC.", "placa_modelo": "PRIME B660M-A", "chassi": 3})
    assert (montado["tipo"], montado["fabricante"], montado["modelo"], montado["serie"]) == (
        "Desktop", "Montado", "Placa ASUS PRIME B660M-A", "")
    assert interpretar({"fabricante": "Microsoft Corporation", "modelo": "Virtual Machine", "chassi": 3})["tipo"] == "Máquina virtual"
    assert interpretar({"fabricante": "HP", "modelo": "X", "serie": "0000000"})["serie"] == ""


def test_contagem_certa_por_modelo():
    for nome, serie in (("PC-01", "AAA1"), ("PC-02", "AAA2"), ("PC-02-NOVO", "AAA2")):  # o PC-02 foi formatado e renomeado
        ativos.registrar_este_computador(pc(nome, serie))
    ativos.registrar_este_computador(pc("NOTE-01", "BBB1", "Latitude 5420"))
    ativos.salvar_ativo({"tipo": "Celular", "fabricante": "SAMSUNG ELECTRONICS", "modelo": "Galaxy A15", "quantidade": "5"})
    ativos.salvar_ativo({"tipo": "Celular", "fabricante": "samsung", "modelo": "Samsung galaxy a15", "serie": "3500 1", "quantidade": 9})
    total = ativos.contagem(ativos.ler_todos())
    assert total["total"] == 9
    assert [(m["modelo"], m["quantidade"]) for m in total["modelos"]] == [
        ("OptiPlex 3080", 2), ("Latitude 5420", 1), ("Galaxy A15", 6)]
    assert "PC-02-NOVO" in [a["nome"] for a in ativos.ler_todos()]


def test_nova_coleta_nao_apaga_o_que_a_pessoa_preencheu():
    ativos.registrar_este_computador(pc("PC-01", "AAA1"))
    a = ativos.ler_todos()[0]
    ativos.salvar_ativo(dict(a, setor="Financeiro", patrimonio="0042", responsavel="Maria", tipo="Servidor", modelo="Mudado à mão"))
    ativos.registrar_este_computador(pc("PC-01", "AAA1", usuario="outro"))
    a = ativos.ler_todos()[0]
    assert (a["setor"], a["patrimonio"], a["responsavel"], a["tipo"], a["modelo"]) == (
        "Financeiro", "0042", "Maria", "Servidor", "OptiPlex 3080")


def test_serie_repetida_e_recusada_e_baixa_sai_da_contagem():
    ativos.salvar_ativo({"tipo": "Tablet", "modelo": "Tab A9", "serie": "R9-1"})
    with pytest.raises(ValueError):
        ativos.salvar_ativo({"tipo": "Tablet", "modelo": "Tab A9", "serie": "r91"})
    codigo = ativos.ler_todos()[0]["id"]
    ativos.dar_baixa(codigo)
    assert ativos.contagem(ativos.ler_todos())["total"] == 0
    ativos.dar_baixa(codigo, False)
    assert ativos.contagem(ativos.ler_todos())["total"] == 1


def test_codigo_nao_sai_da_pasta():
    for ruim in ("../config", "pc-..", "", "m-zz/../../x"):
        with pytest.raises(ValueError):
            ativos.dar_baixa(ruim)


def test_importar_duas_vezes_nao_duplica():
    texto = ("Tipo;Marca;Modelo;IMEI;Usuário;Setor\nSmartphone;Motorola;Moto G84;351111;João;Vendas\n"
             "Celular;Motorola;Moto G84;;;Estoque\nCelular;Motorola;Moto G84;;;Estoque\nTablet;Apple;;;;\n")
    assert importar(texto) == {"importados": 2, "ignoradas": 1}
    importar(texto)
    total = ativos.contagem(ativos.ler_todos())
    assert total["modelos"] == [{"tipo": "Celular", "fabricante": "Motorola", "modelo": "Moto G84", "quantidade": 3}]
    with pytest.raises(ValueError):
        importar("nome,serie\na,b\n")


def test_importar_excel_com_imei_numerico():
    livro = Workbook()
    livro.active.append(["Tipo", "Fabricante", "Modelo", "IMEI"])
    livro.active.append(["Celular", "Apple", "iPhone 13", 356789012345678])
    saida = io.BytesIO()
    livro.save(saida)
    ativos.importar("a.xlsx", base64.b64encode(saida.getvalue()).decode())
    assert ativos.ler_todos()[0]["serie"] == "356789012345678"


def test_planilha_traz_a_contagem_e_nao_executa_formula():
    ativos.salvar_ativo({"tipo": "Celular", "fabricante": "X", "modelo": "=1+1", "quantidade": 3})
    livro = load_workbook(io.BytesIO(ativos.planilha(ativos.ler_todos())))
    assert livro.sheetnames == ["Por modelo", "Por tipo", "Ativos", "Entregas", "Quando trocar", "Programas", "Estoque", "Movimentos", "Licenças"]
    folha = livro["Por modelo"]
    assert [c.value for c in folha[2]] == ["Celular", "X", "=1+1", 3] and folha["C2"].data_type == "s"
    assert folha["D3"].value == "=SUM(D2:D2)"
    ativos.planilha([])


def test_pasta_da_equipe_junta_computadores(tmp_path, monkeypatch):
    equipe = tmp_path / "equipe"
    equipe.mkdir()
    for n in range(3):
        monkeypatch.setenv("INVENTARIO_DADOS", str(tmp_path / f"pc{n}"))
        ativos.registrar_este_computador(pc(f"PC-{n}", f"S{n}X"))  # antes de configurar
        ativos.escolher_pasta(str(equipe))
    assert ativos.contagem(ativos.ler_todos())["total"] == 3
    with pytest.raises(ValueError):
        ativos.escolher_pasta(str(tmp_path / "nao-existe"))
    (equipe / "ativos").rename(equipe / "x")
    equipe.rename(tmp_path / "sumiu")
    with pytest.raises(RuntimeError):
        ativos.ler_todos()


def test_paginas_do_programa(monkeypatch):
    s = logado(perguntar_instalar=False)
    monkeypatch.setattr("inventario.instalar.exe_instalado", lambda: config.pasta_dados() / "nao-tem.exe")
    url = s.iniciar()
    ler = lambda rota="": urllib.request.urlopen(url + rota).read()
    assert "Montando o inventário" in ler().decode()
    s.coletar()
    for _ in range(6000):  # no Windows consulta o Windows Update de verdade
        if post(url + "coleta")["fase"] == "pronto":
            break
        time.sleep(0.05)
    pagina = ler().decode()
    assert "id='v-ativos'" in pagina and "id='v-ajuda'" in pagina and "id='v-ajustes'" in pagina
    post(url + "config", {"cor": "verde", "modo": "escuro", "pasta_equipe": "/x"})
    assert config.carregar() == dict(config.PADRAO, cor="verde", modo="escuro")
    assert 'data-cor="verde" data-modo="escuro"' in ler().decode()
    post(url + "ativo", {"tipo": "Celular", "modelo": "<b>x</b>"})
    assert "<b>x</b>" not in ler().decode()
    assert ler("ativos.xlsx")[:2] == b"PK"
    s.perguntar_instalar = True
    assert "Instalar no computador" in ler().decode()


def test_fecha_quando_a_janela_fecha(monkeypatch):
    monkeypatch.setattr("inventario.servidor.ESPERA_FECHAR", 1)
    config.salvar(relogio="nao")
    s = Servidor(INVENTARIO_FALSO)
    conexao = urllib.request.urlopen(s.iniciar() + "vivo")
    conexao.readline()
    assert s.janelas == 1
    conexao.close()
    inicio = time.monotonic()
    s.esperar_fechar()
    assert time.monotonic() - inicio < 10


class BandejaFalsa:
    def __init__(self):
        self.visivel, self.avisos, self.ultimo_aviso = False, [], ""

    def mostrar(self):
        self.visivel = True

    def esconder(self):
        self.visivel = False

    def avisar(self, titulo, texto):
        self.avisos.append(titulo)


def test_avisa_toda_vez_que_a_janela_fecha(monkeypatch):
    abertas = []
    monkeypatch.setattr("inventario.servidor.ESPERA_FECHAR", 0)
    monkeypatch.setattr("inventario.servidor.ESPERA_AVISO", -1)
    monkeypatch.setattr("inventario.janelas.abertas", lambda: abertas)
    s = Servidor(INVENTARIO_FALSO)
    s.bandeja, s.sem_janela_desde = BandejaFalsa(), 0
    espera = threading.Thread(target=s.esperar_fechar, daemon=True)
    espera.start()
    time.sleep(1.5)
    assert not s.bandeja.avisos  # abriu junto com o Windows, sem janela: não incomoda
    for vez in (1, 2):
        abertas.append(1)
        s.avisar_ao_fechar = True
        time.sleep(1.5)
        assert len(s.bandeja.avisos) == vez - 1  # a página recarregou, mas a janela continua
        abertas.clear()
        time.sleep(2.5)
        assert len(s.bandeja.avisos) == vez and "ainda está aberto" in s.bandeja.avisos[-1]
    assert espera.is_alive() and s.bandeja.visivel
    s.sair({})
    espera.join(10)
    assert not espera.is_alive() and not s.bandeja.visivel


def test_abrir_pelo_relogio_le_a_maquina(monkeypatch):
    leituras = []
    s = Servidor()
    s.ler_ao_abrir = True
    monkeypatch.setattr(s, "_coletar", lambda: leituras.append(1))
    s.pagina(), s.pagina()
    time.sleep(0.3)
    assert len(leituras) == 1
    s.inv, s.coleta = INVENTARIO_FALSO, {"fase": "pronto", "etapas": [], "mensagem": ""}
    s.pagina()
    s.lido_em -= 3600
    s.pagina()
    time.sleep(0.3)
    assert len(leituras) == 2 and s.inv["drivers"]["verificacao"] == "consultando"


def test_deixa_a_lista_para_o_sistema_de_chamados():
    s = Servidor(INVENTARIO_FALSO)
    ativos.registrar_este_computador(pc("PC-1", "S1X"))
    s.salvar_ativo({"tipo": "Celular", "modelo": "Galaxy A15", "serie": "R58"})
    maquinas = config.ler_json(config.pasta_dados() / "para-chamados.json")["maquinas"]
    assert {m["modelo"]: m["automatica"] for m in maquinas} == {"OptiPlex 3080": True, "Galaxy A15": False}


def test_entrega_e_devolucao():
    from inventario import termo
    ativos.registrar_este_computador(pc("NOTE-1", "S1X"))
    codigo = ativos.ler_todos()[0]["id"]
    url = logado(pc("NOTE-1", "S1X")).iniciar()
    with pytest.raises(ValueError):
        ativos.devolver(codigo, {})
    post(url + "entregar", {"id": codigo, "pessoa": "Ana <b>", "setor": "RH", "data": "2026-01-10", "obs": "carregador"})
    ativos.registrar_este_computador(pc("NOTE-1", "S1X", usuario="outro"))  # a leitura seguinte não apaga
    a, = ativos.ler_todos()
    assert a["responsavel"] == "Ana <b>" and a["entregas"][0]["entregue"] == "2026-01-10"
    for ruim in ({"pessoa": "Bia", "data": "2025-01-01"}, {"pessoa": "Bia", "data": "2999-01-01"}, {"pessoa": ""}):
        with pytest.raises(ValueError):
            ativos.entregar(codigo, ruim)
    post(url + "entregar", {"id": codigo, "pessoa": "Bia", "setor": "Vendas", "data": "2026-03-01"})
    a, = ativos.ler_todos()
    assert [(e["pessoa"], e["devolvido"]) for e in a["entregas"]] == [("Bia", ""), ("Ana <b>", "2026-03-01")]
    post(url + "devolver", {"id": codigo, "data": "2026-04-01", "obs": "tela riscada"})
    a, = ativos.ler_todos()
    assert a["entregas"][0]["devolvido"] == "2026-04-01" and a["setor"] == ""
    entrega = termo.pagina(*ativos.buscar_entrega(codigo, 1))
    assert "Termo de entrega" in entrega and "Ana &lt;b&gt;, RH" in entrega and "10 de janeiro de 2026" in entrega and "S1X" in entrega
    devolucao = termo.pagina(*ativos.buscar_entrega(codigo, 0), devolucao=True)
    assert "Termo de devolução" in devolucao and "tela riscada" in devolucao
    folha = load_workbook(io.BytesIO(ativos.planilha(ativos.ler_todos())))["Entregas"]
    assert [c.value for c in folha["D"]] == ["Pessoa", "Bia", "Ana <b>"]
    for ruim in (9, -1):
        with pytest.raises(ValueError):
            ativos.buscar_entrega(codigo, ruim)


def test_cor_que_deixou_de_existir():
    config.salvar(cor="petroleo")
    assert config.carregar()["cor"] == "azul"
