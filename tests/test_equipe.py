"""Login, programas da equipe, bateria, etiquetas, quando trocar, limpeza de disco e nota do atendimento."""

import json
import os
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta

import pytest

from inventario import ativos, bateria, config, contas, espaco, etiqueta, pedidos, programas, telas, troca
from inventario.painel import dos_ativos, gerar_painel
from inventario.servidor import PAGINAS_COM_LOGIN, SEM_LOGIN, Servidor
from tests.test_ativos import pc
from tests.test_botoes import logado, post
from tests.test_relatorio import INVENTARIO_FALSO

SENHA = "segredo-123"


@pytest.fixture(autouse=True)
def sem_espera():
    contas.tentativas.erros.clear()


def recusa(url, dados=None):
    """(código, mensagem) de um pedido que precisa ser recusado."""
    with pytest.raises(urllib.error.HTTPError) as erro:
        post(url, dados)
    return erro.value.code, json.load(erro.value)["erro"]


def ler(url):
    return urllib.request.urlopen(url).read().decode()


def test_nada_aparece_antes_do_login():
    ativos.registrar_este_computador(pc("PC-DO-CHEFE", "S9"))
    ativos.salvar_ativo({"tipo": "Celular", "modelo": "Aparelho secreto"})
    s = Servidor(INVENTARIO_FALSO)
    url = s.iniciar()
    pagina = ler(url)
    assert "Crie a sua conta" in pagina and "data-login='criar'" in pagina
    for segredo in ("PC-DO-CHEFE", "Aparelho secreto", "id='v-painel'", "Saúde e segurança", "form-ajuda", INVENTARIO_FALSO["programas"][0]["nome"]):
        assert segredo not in pagina, segredo
    fechadas = set(s.acoes) - SEM_LOGIN
    assert {"abrir", "verificar-drivers", "drivers-instalar", "limpar", "lixeira", "reiniciar", "print", "relatorio", "ativo"} <= fechadas and SEM_LOGIN <= set(s.acoes)
    for acao in fechadas:
        assert recusa(url + acao) == (401, "entre com a sua conta"), acao
    for rota in PAGINAS_COM_LOGIN:
        with pytest.raises(urllib.error.HTTPError) as erro:
            urllib.request.urlopen(url + rota)
        assert erro.value.code == 401, rota
    assert recusa(url + "config", {"cor": "azul"})[1] == "entre com a sua conta"
    assert post(url + "config", {"modo": "escuro"})["modo"] == "escuro"


def test_pedir_ajuda_sem_conta():
    s = Servidor(INVENTARIO_FALSO)
    url = s.iniciar()
    pagina = ler(url + "?ajuda")
    assert "id='form-ajuda'" in pagina and "Entrar na conta" in pagina and "id='v-painel'" not in pagina and "id='v-ativos'" not in pagina
    post(url + "pedir", {"descricao": "Teste", "nome": "Ana"})
    assert "Teste" in post(url + "pedidos")["lista"]
    assert "Lendo os dados" in Servidor().pagina(ajuda=True)


def test_fechar_a_janela_pede_login_de_novo(monkeypatch):
    from inventario import servidor
    monkeypatch.setattr(servidor, "ESPERA_FECHAR", 0)
    contas.criar("Harry", "harry", "segredo-123", contas.ADMIN)
    for lembrar in (False, True):
        s = Servidor(INVENTARIO_FALSO)
        s.entrar({"usuario": "harry", "senha": "segredo-123", "lembrar": lembrar})
        assert s.conta()
        s.sem_janela_desde = 0
        config.salvar(relogio="nao")
        s.esperar_fechar()
        assert bool(s.conta()) == lembrar
    guardada = config.pasta_dados() / contas.SESSAO
    config.gravar_json(guardada, {"codigo": contas.lembrada()})  # como a 2.1.0 deixava
    assert not contas.lembrada()


def test_criar_entrar_sair_e_recuperar():
    url = Servidor(INVENTARIO_FALSO).iniciar()
    dados = {"nome": "Harry", "usuario": "Harry", "senha": SENHA, "repetir": SENHA}
    assert "diferentes" in recusa(url + "criar", dict(dados, repetir="x"))[1]
    assert "fácil" in recusa(url + "criar", dict(dados, senha="12345678", repetir="12345678"))[1]
    codigo = post(url + "criar", dados)["codigo"]
    assert "Todos os ativos" in ler(url) and "Contas da equipe" in ler(url)
    assert "já existe" in recusa(url + "criar", dict(dados, usuario="invasor"))[1]
    assert not contas.lembrada()
    post(url + "entrar", {"usuario": "harry", "senha": SENHA, "lembrar": True})
    guardado = (config.pasta_dados() / contas.ARQUIVO).read_text(encoding="utf-8")
    assert SENHA not in guardado and codigo not in guardado and contas.lembrada() not in guardado
    outro = Servidor(INVENTARIO_FALSO)  # o programa abriu de novo: continua conectado
    assert outro.conta()["usuario"] == "harry"
    velha = outro.sessao
    post(url + "conta-sair")
    assert contas.da_sessao(velha) is None and "Entre na sua conta" in ler(url) and "Todos os ativos" not in ler(url)
    assert recusa(url + "entrar", {"usuario": "harry", "senha": "errada-123"})[1] == recusa(url + "entrar", {"usuario": "ninguem", "senha": "errada-123"})[1]
    post(url + "entrar", {"usuario": " HARRY ", "senha": SENHA})
    assert "Todos os ativos" in ler(url) and not contas.lembrada()  # sem marcar, vale só enquanto o programa está aberto
    novo = post(url + "recuperar", {"usuario": "harry", "codigo": codigo.lower().replace("-", " "), "senha": "nova-senha-9"})["codigo"]
    assert novo != codigo and "código" in recusa(url + "recuperar", {"usuario": "harry", "codigo": codigo, "senha": "outra-senha-9"})[1]
    assert contas.conferir_acesso("harry", "nova-senha-9")


def test_muitos_erros_fazem_esperar():
    url = logado(INVENTARIO_FALSO).iniciar()
    for _ in range(5):
        recusa(url + "entrar", {"usuario": "harry", "senha": "errada-123"})
    assert "Espere" in recusa(url + "entrar", {"usuario": "harry", "senha": SENHA})[1]


def test_tecnico_nao_mexe_nas_contas():
    s = logado(INVENTARIO_FALSO)
    url = s.iniciar()
    r = post(url + "conta-nova", {"nome": "Bia <b>", "usuario": "bia", "senha": "senha-da-bia", "papel": "tecnico"})
    assert r["de"] == "Bia <b>" and "Bia <b>" not in ler(url)
    bia = Servidor(INVENTARIO_FALSO)
    dela = bia.iniciar()
    post(dela + "entrar", {"usuario": "bia", "senha": "senha-da-bia"})
    assert "Todos os ativos" in ler(dela) and "Contas da equipe" not in ler(dela)
    for acao in ("conta-nova", "conta-mudar", "conta-trocar"):
        assert recusa(dela + acao) == (401, "só o administrador pode fazer isso")
    assert "atual está errada" in recusa(dela + "conta-senha", {"atual": "x", "nova": "nova-senha-9"})[1]
    codigo = next(c["id"] for c in contas.listar() if c["usuario"] == "bia")
    post(url + "conta-mudar", {"id": codigo, "ativa": False})
    assert bia.conta() is None and recusa(dela + "entrar", {"usuario": "bia", "senha": "senha-da-bia"})[0] == 500
    assert "pelo menos um administrador" in recusa(url + "conta-mudar", {"id": s.conta()["id"], "papel": "tecnico"})[1]


def test_contas_valem_na_pasta_da_equipe(tmp_path):
    nova, com_contas = tmp_path / "nova", tmp_path / "com"
    nova.mkdir()
    com_contas.mkdir()
    s = logado(INVENTARIO_FALSO)
    s.escolher_pasta({"caminho": str(nova)})
    assert (nova / contas.ARQUIVO).is_file() and s.conta()["usuario"] == "harry"
    nova.rename(tmp_path / "fora-do-ar")
    assert s.conta()["usuario"] == "harry"  # pela última cópia
    with pytest.raises(RuntimeError):
        contas.criar("Bia", "bia", "senha-da-bia")
    (config.pasta_dados() / contas.COPIA).unlink()
    pagina = s.pagina()  # sem cópia, não oferece criar outra conta de administrador
    assert "é nela que ficam as contas" in pagina and "Crie a sua conta" not in pagina
    (tmp_path / "fora-do-ar").rename(nova)
    (com_contas / contas.ARQUIVO).write_text('{"contas": [estragado', encoding="utf-8")
    s.escolher_pasta({"caminho": str(com_contas)})
    assert "não abre" in s.pagina() and "Crie a sua conta" not in s.pagina()


def test_programas_da_equipe():
    um, dois = pc("PC-01", "A1"), pc("PC-02", "A2")
    um["programas"] = [{"nome": "uTorrent 3.5.5", "versao": "3.5.5", "fabricante": "BitTorrent"}, {"nome": "7-Zip 24.08 (x64)", "versao": "24.08", "fabricante": "Igor"}]
    dois["programas"] = [{"nome": "7-Zip 25.01 (x64)", "versao": "25.01", "fabricante": "Igor"}, {"nome": "<b>x</b>", "versao": "1", "fabricante": ""}]
    for inv in (um, dois):
        ativos.registrar_este_computador(inv)
    ativos.registrar_este_computador(dict(um, programas=[]))  # leitura que falhou não apaga
    s = logado(um)
    url = s.iniciar()
    lista = programas.da_equipe(ativos.ler_todos())
    zip_, = (p for p in lista if p["nome"].startswith("7-Zip"))
    assert zip_["computadores"] == 2 and set(zip_["versoes"]) == {"24.08", "25.01"}
    assert [o["maquina"] for o in post(url + "programa-quem", {"chave": zip_["chave"]})["onde"]] == ["PC-01", "PC-02"]
    chave = next(p["chave"] for p in lista if "Torrent" in p["nome"])
    post(url + "programa-permitir", {"chave": chave, "permitido": False})
    html = post(url + "programas-equipe")["lista"]
    assert "1 computador tem programa que não deveria" in html and "Não permitidos (1)" in html and "Mais de uma versão (1)" in html and "<b>x</b><" not in html
    assert "Não deveria estar instalado: uTorrent" in ler(url + "painel.html")
    from inventario import chamados
    assert not any("deveria" in a for m in chamados.montar(ativos.ler_todos()) for a in m["alertas"])
    post(url + "programa-permitir", {"chave": chave, "permitido": True})
    assert "não deveria" not in post(url + "programas-equipe")["lista"]


XML = """<?xml version="1.0" encoding="utf-8"?><BatteryReport xmlns="http://schemas.microsoft.com/battery/2012"><Batteries><Battery><Id>DELL</Id>
<DesignCapacity>{0}</DesignCapacity><FullChargeCapacity>{1}</FullChargeCapacity><CycleCount>{2}</CycleCount></Battery></Batteries></BatteryReport>"""


def test_bateria():
    assert bateria.interpretar(XML.format(50000, 27500, 412)) == {"pct": 55, "ciclos": 412}
    assert bateria.interpretar(XML.format(50000, 52000, 0)) == {"pct": 100, "ciclos": 0}
    assert bateria.interpretar(XML.format(0, 0, 0)) is None
    assert bateria.interpretar("<BatteryReport><Batteries/></BatteryReport>") is None
    inv = pc("NOTE-1", "N1")
    inv["saude"] = dict(inv.get("saude") or {"discos": [], "antivirus": [], "windows": {"ultima": "", "reiniciar": False}}, lida=True, bateria={"pct": 55, "ciclos": 412})
    ativos.registrar_este_computador(inv)
    s = logado(inv)
    assert "guarda 55% da capacidade original, depois de 412 cargas completas" in s.pagina()
    assert "Bateria com 55%" in gerar_painel(dos_ativos(ativos.ler_todos()))
    ativos.registrar_este_computador(pc("NOTE-1", "N1"))  # sem ler de novo, vale a última
    assert ativos.ler_todos()[0]["saude"]["bateria_pct"] == 55


def test_quando_trocar():
    hoje = date(2026, 12, 22)
    base = {"compra": "", "saude": {"memoria_gb": 16}}
    assert troca.avaliar(base, hoje=hoje)["situacao"] == troca.MANTER
    velho = troca.avaliar({"compra": "2020-01-10", "saude": {"memoria_gb": 4, "disco_hd": 1}}, 7, hoje)
    assert velho["situacao"] == troca.AGORA and velho["motivos"] == ["6 anos de uso", "memória de 4 GB", "disco HD, mais lento que SSD", "7 chamados em 12 meses"] and not velho["conselho"]
    novo = troca.avaliar({"compra": "2026-01-10", "saude": {"memoria_gb": 4, "disco_hd": 1}}, 0, hoje)
    assert novo["situacao"] == troca.PLANEJAR and novo["conselho"] == "Antes de trocar, avalie mais memória e um SSD"
    ativos.registrar_este_computador(pc("PC-01", "A1"))
    a, = ativos.ler_todos()
    ativos.salvar_ativo(dict(a, compra="2015-01-10"))
    config.gravar_json(pedidos.pasta() / "contagem-SUPORTE.json", {"maquinas": {a["id"]: 9, "outro": "x"}})
    assert troca.chamados_por_maquina() == {a["id"]: 9}
    pagina = logado(INVENTARIO_FALSO).pagina()
    assert "Quando trocar" in pagina and "9 chamados em 12 meses" in pagina


def test_etiquetas(monkeypatch):
    ativos.registrar_este_computador(pc("PC-<01>", "A1", usuario="ana"))
    ativos.salvar_ativo({"tipo": "Celular", "modelo": "Lote", "quantidade": 5})
    a = next(a for a in ativos.ler_todos() if a["serie"])
    assert etiqueta.texto(a).splitlines()[:3] == ["PC-<01>", "Dell OptiPlex 3080", "Série: A1"] and "ana" not in etiqueta.texto(a)
    html = etiqueta.pagina([a] * 25)
    assert html.count("<svg") == 25 and html.count("class='folha'") == 2 and "PC-<01>" not in html
    paginas = []
    monkeypatch.setattr("inventario.termo.pdf", lambda p: paginas.append(p) or b"%PDF-1")
    url = logado(INVENTARIO_FALSO).iniciar()
    assert urllib.request.urlopen(url + "etiquetas.pdf").read() == b"%PDF-1" and paginas[0].count("<svg") == 1  # o lote fica de fora
    assert urllib.request.urlopen(url + f"etiquetas.pdf?id={a['id']}").headers["Content-Disposition"].endswith('"etiqueta.pdf"')


def test_limpeza_so_apaga_temporario_parado(tmp_path, monkeypatch):
    temp, fora = tmp_path / "Temp", tmp_path / "Documentos"
    monkeypatch.setattr(espaco, "pasta_temporaria", lambda: temp)
    velho = time.time() - 30 * 86400
    (temp / "velha" / "dentro").mkdir(parents=True)
    fora.mkdir()
    for arquivo, quando in ((temp / "a.tmp", velho), (temp / "velha/dentro/b.log", velho), (temp / "novo.tmp", time.time()), (fora / "contrato.docx", velho)):
        arquivo.write_bytes(b"x" * 100)
        os.utime(arquivo, (quando, quando))
    (temp / "_MEI123").mkdir()
    (temp / "_MEI123" / "python.dll").write_bytes(b"x")
    os.utime(temp / "_MEI123" / "python.dll", (velho, velho))
    try:
        (temp / "atalho").symlink_to(fora, target_is_directory=True)
    except OSError:
        pass  # Windows sem permissão para criar atalhos
    monkeypatch.setattr(espaco, "_pode_apagar", lambda c, info, raiz, limite, de=espaco._pode_apagar: de(c, os.stat_result((*info[:9], info.st_mtime)), raiz, limite))  # a data de criação não dá para mudar no teste
    feito = espaco.limpar()
    assert feito == {"arquivos": 2, "bytes": 200, "ficaram": 0}
    assert (fora / "contrato.docx").exists() and (temp / "novo.tmp").exists() and (temp / "_MEI123/python.dll").exists() and not (temp / "velha").exists() and temp.exists()


def test_pasta_temporaria_estranha_nao_e_limpa(monkeypatch, tmp_path):
    from pathlib import Path
    for ruim in (Path.home(), Path(Path.home().anchor), Path.home() / "Documents"):
        monkeypatch.setattr("tempfile.gettempdir", lambda r=ruim: str(r))
        assert espaco.pasta_temporaria() is None, ruim


def test_medir_espaco(tmp_path, monkeypatch):
    downloads = tmp_path / "Downloads"
    downloads.mkdir()
    (downloads / "grande.iso").write_bytes(b"x" * 5000)
    monkeypatch.setattr(espaco, "MINIMO_GRANDE", 1000)
    monkeypatch.setattr(espaco, "_pasta_do_windows", lambda chave, padrao: tmp_path / padrao)
    monkeypatch.setattr(espaco.sys, "platform", "linux")
    s = Servidor(INVENTARIO_FALSO)
    s._medir_espaco()
    assert s.estado_espaco["fase"] == "fim" and s.estado_espaco["pastas"] == [{"nome": "Downloads", "bytes": 5000}]
    assert s.estado_espaco["maiores"][0]["nome"] == "grande.iso"


def test_nota_do_atendimento():
    pedidos.enviar({"descricao": "A impressora parou", "nome": "Ana"}, "pc-1", "PC-1")
    p, = pedidos.meus()[0]
    with pytest.raises(ValueError):
        pedidos.avaliar(p["id"], {"resolvido": True, "nota": 5})  # ainda aberto
    arquivo = pedidos.pasta() / f"{p['id']}.json"

    def responder(situacao, quando):
        config.gravar_json(arquivo, dict(config.ler_json(arquivo), resposta={"chamado": 4, "situacao": situacao, "tecnico": "Harry", "solucao": "Papel trocado", "atualizado": quando.isoformat(timespec="seconds")}))
        return telas.lista_pedidos(pedidos.meus()[0])
    adiantado = datetime.now() + timedelta(minutes=10)  # o relógio de quem atende está na frente
    assert "Não resolveu" in responder("fechado", adiantado) and not pedidos.esperando()
    with pytest.raises(ValueError):
        pedidos.avaliar(p["id"], {"resolvido": True, "nota": 0})
    with pytest.raises(ValueError):
        pedidos.avaliar(p["id"], {"resolvido": False})
    pedidos.avaliar(p["id"], {"resolvido": False, "comentario": "Parou de novo"})
    gravado = json.loads(arquivo.with_suffix(".avaliacao").read_text(encoding="utf-8"))
    assert gravado["resolvido"] is False and gravado["quando"] >= adiantado.isoformat(timespec="seconds")
    assert "A equipe foi avisada" in telas.lista_pedidos(pedidos.meus()[0]) and pedidos.esperando()
    assert "data-avaliar" not in responder("aberto", datetime.now())
    assert "data-avaliar" in responder("fechado", adiantado + timedelta(minutes=5))  # fechado outra vez: avalia de novo
    pedidos.avaliar(p["id"], {"resolvido": True, "nota": 5})
    with pytest.raises(ValueError):
        pedidos.avaliar(p["id"], {"resolvido": True, "nota": 1})
    assert "Você deu nota 5" in telas.lista_pedidos(pedidos.meus()[0])


def test_formularios_da_conta_acham_onde_escrever_o_recado():
    """O script procura o recado na seção em volta do formulário. Trocar a classe da seção já quebrou isso uma vez."""
    from pathlib import Path
    fontes = [Path("inventario") / n for n in ("visual.py", "telas.py")]
    script, telas = (f.read_text(encoding="utf-8") for f in fontes)
    assert "closest('.cartao')" not in script and "class='item'><h3>Minha conta" in telas and "closest('.item, .cartao')" in script
