"""Cliente, técnico e administrador; o código de senha por e-mail; e os chamados cuidados pelo Inventário."""

import re
import threading
import time
from datetime import datetime, timedelta

import pytest

from inventario import ativos, config, contas, correio, fila, pedidos, recados, senhas, servidor
from inventario.servidor import DO_CLIENTE, PAGINAS_COM_LOGIN, SEM_LOGIN, Servidor
from tests.smtp_falso import Servidor as Correio
from tests.test_botoes import logado, post
from tests.test_equipe import ler, recusa
from tests.test_relatorio import INVENTARIO_FALSO

SENHA = "segredo-123"
ANA = {"nome": "Ana Lima", "email": "Ana@Empresa.com.br", "setor": "RH", "senha": SENHA, "repetir": SENHA}


@pytest.fixture(autouse=True)
def limpo():
    contas.tentativas.erros.clear()
    pedidos._lidos.clear()


@pytest.fixture
def equipe(tmp_path):
    pasta = tmp_path / "equipe"
    pasta.mkdir()
    ativos.escolher_pasta(str(pasta))
    return pasta


def cliente(**mudancas):
    s = Servidor(INVENTARIO_FALSO)
    url = s.iniciar()
    post(url + "cadastrar", dict(ANA, **mudancas))
    return s, url


def responder(pasta, codigo, situacao, quando="2026-12-22T10:00:00"):
    arquivo = pasta / "pedidos" / f"{codigo}.json"
    config.gravar_json(arquivo, dict(config.ler_json(arquivo), resposta={"chamado": 7, "situacao": situacao, "tecnico": "Harry", "solucao": "Papel trocado", "atualizado": quando}))


def test_criar_a_propria_conta():
    url = Servidor(INVENTARIO_FALSO).iniciar()
    assert "administrador precisa criar" in recusa(url + "cadastrar", ANA)[1]
    logado(INVENTARIO_FALSO)
    assert "data-login='cadastrar'" in ler(url)
    for ruim, motivo in ((dict(ANA, email="ana"), "e-mail"), (dict(ANA, email="ana@x.com\r\nBcc: b@x.com"), "e-mail"), (dict(ANA, repetir="x"), "diferentes"), (dict(ANA, nome=""), "nome")):
        assert motivo in recusa(url + "cadastrar", ruim)[1]
    post(url + "cadastrar", dict(ANA, papel="admin", usuario="chefe"))  # o papel nunca vem da página
    ana = next(c for c in contas.listar() if c["nome"] == "Ana Lima")
    assert (ana["papel"], ana["usuario"], ana["setor"]) == ("cliente", "ana@empresa.com.br", "RH")
    assert "já existe" in recusa(url + "cadastrar", ANA)[1]
    guardadas = config.ler_json(config.pasta_dados() / contas.ARQUIVO)["contas"]
    assert [c["usuario"] for c in guardadas] == ["harry"]  # a 2.2.0 não conhece clientes, e por isso eles ficam em outro arquivo


def test_cliente_so_alcanca_o_que_e_dele(equipe):
    logado(INVENTARIO_FALSO)
    s, url = cliente()
    pagina = ler(url)
    assert "Seus chamados" in pagina and "form-ajuda" in pagina and "Olá, Ana" in pagina
    for alheio in ("id='v-painel'", "id='v-ativos'", "id='v-chamados'", "Saúde e segurança", "harry", INVENTARIO_FALSO["programas"][0]["nome"]):
        assert alheio not in pagina, alheio
    for acao in set(s.acoes) - SEM_LOGIN - DO_CLIENTE:
        assert recusa(url + acao)[0] == 403, acao
    assert recusa(url + "config", {"cor": "azul"})[0] in (403, 500) and config.carregar()["cor"] == "padrao"
    for rota in PAGINAS_COM_LOGIN:
        with pytest.raises(Exception, match="401"):
            ler(url + rota)


def test_cliente_ve_e_reabre_so_os_dele(equipe):
    logado(INVENTARIO_FALSO)
    s, url = cliente()
    bia, dela = cliente(nome="Bia", email="bia@empresa.com.br")
    post(url + "pedir", {"descricao": "Impressora da Ana", "nome": "Outro nome", "setor": "RH"})
    post(dela + "pedir", {"descricao": "Senha da Bia", "setor": "TI"})
    da_ana = next(a.stem for a in (equipe / "pedidos").glob("*.json") if "Ana" in a.read_text(encoding="utf-8"))
    assert config.ler_json(equipe / "pedidos" / f"{da_ana}.json")["solicitante"] == "Ana Lima"
    (config.pasta_dados() / pedidos.MEUS).unlink()  # em outro computador, a lista vem da pasta da equipe
    lista = post(url + "pedidos")["lista"]
    assert "Impressora da Ana" in lista and "Senha da Bia" not in lista and "Impressora" not in post(dela + "pedidos")["lista"]
    responder(equipe, da_ana, "fechado")
    assert "não está mais fechado" in recusa(dela + "avaliar", {"id": da_ana, "resolvido": False, "comentario": "quero ver"})[1]
    assert "Não resolveu" in post(url + "pedidos")["lista"]
    post(url + "avaliar", {"id": da_ana, "resolvido": True, "nota": 5})
    assert "já foi avaliado" in recusa(url + "avaliar", {"id": da_ana, "resolvido": True, "nota": 1})[1]
    antes = config.ler_json(equipe / "pedidos" / f"{da_ana}.avaliacao")["quando"]
    assert ">Reabrir<" in post(url + "pedidos")["lista"]
    post(url + "avaliar", {"id": da_ana, "resolvido": False, "comentario": "parou de novo"})
    depois = config.ler_json(equipe / "pedidos" / f"{da_ana}.avaliacao")
    assert depois["resolvido"] is False and depois["quando"] > antes
    assert "já foi avisada" in recusa(url + "avaliar", {"id": da_ana, "resolvido": False, "comentario": "de novo"})[1]


def test_excluir_conta():
    s = logado(INVENTARIO_FALSO)
    url = s.iniciar()
    c, dela = cliente()
    ana = c.conta()["id"]
    assert recusa(dela + "conta-excluir", {"id": s.conta()["id"]})[0] == 403
    assert "própria conta" in recusa(url + "conta-excluir", {"id": s.conta()["id"]})[1]
    assert "data-excluir-conta" in ler(url)
    post(url + "conta-excluir", {"id": ana})
    assert c.conta() is None and [x["usuario"] for x in contas.listar()] == ["harry"] and "Entre na sua conta" in ler(dela)
    assert ana not in (config.pasta_dados() / contas.CLIENTES).read_text(encoding="utf-8")


def test_mudar_de_papel_troca_de_arquivo():
    url = logado(INVENTARIO_FALSO).iniciar()
    c, dela = cliente()
    post(url + "conta-mudar", {"id": c.conta()["id"], "papel": "tecnico"})
    assert c.conta()["papel"] == "tecnico" and "id='v-chamados'" in ler(dela)
    assert not config.ler_json(config.pasta_dados() / contas.CLIENTES)["contas"]


def test_codigo_por_email():
    caixa = Correio()
    s = logado(INVENTARIO_FALSO)
    url = s.iniciar()
    c, dela = cliente()
    assert "não foi configurado" in recusa(url + "esqueci", {"usuario": "ana@empresa.com.br"})[1]
    caixa.aceita = False
    assert "recusou o usuário ou a senha" in recusa(url + "correio", caixa.dados())[1] and not correio.configurado()
    caixa.aceita = True
    post(url + "correio", caixa.dados())
    assert caixa.caixa[-1][0] == ["ti@empresa.com.br"]
    guardado = (config.pasta_dados() / correio.ARQUIVO).read_text(encoding="utf-8")
    assert "senha-do-email" not in guardado and "senha-do-email" not in ler(url)
    quantos = len(caixa.caixa)
    assert post(dela + "esqueci", {"usuario": "ninguem@empresa.com.br"}) == post(dela + "esqueci", {"usuario": "ANA@empresa.com.br"})  # não conta se a conta existe
    assert len(caixa.caixa) == quantos + 1 and caixa.caixa[-1][0] == ["ana@empresa.com.br"]
    codigo = caixa.codigo()
    assert codigo not in (config.pasta_dados() / contas.CLIENTES).read_text(encoding="utf-8")
    post(dela + "esqueci", {"usuario": "ana@empresa.com.br"})
    assert len(caixa.caixa) == quantos + 1  # um por minuto
    errado = f"{(int(codigo) + 1) % 10 ** 6:06d}"
    assert "errado ou vencido" in recusa(dela + "redefinir", {"usuario": "ana@empresa.com.br", "codigo": errado, "senha": "nova-senha-9"})[1]
    assert "pelo menos 8" in recusa(dela + "redefinir", {"usuario": "ana@empresa.com.br", "codigo": codigo, "senha": "x"})[1]
    velha = c.sessao
    post(dela + "redefinir", {"usuario": "ana@empresa.com.br", "codigo": f" {codigo} ", "senha": "nova-senha-9"})
    assert contas.conferir_acesso("ana@empresa.com.br", "nova-senha-9") and contas.da_sessao(velha) is None and c.conta()
    assert "errado ou vencido" in recusa(dela + "redefinir", {"usuario": "ana@empresa.com.br", "codigo": codigo, "senha": "outra-senha-9"})[1]


def _com_codigo(minutos=0, erros=0):
    conta = next(c for c in contas.listar() if c["papel"] == "cliente")
    codigo = contas.preparar_codigo(conta["id"])[1]
    todas = contas._ler()
    r = next(c for c in todas if c["id"] == conta["id"])["redefinir"]
    r.update(vence=(datetime.now() + timedelta(minutes=minutos)).isoformat(), erros=erros)
    contas._gravar(todas)
    return codigo


def test_codigo_vence_e_aguenta_poucos_erros():
    logado(INVENTARIO_FALSO)
    cliente()
    for minutos, erros in ((-1, 0), (10, contas.MAXIMO_ERROS)):
        codigo = _com_codigo(minutos, erros)
        with pytest.raises(ValueError, match="errado ou vencido"):
            contas.usar_codigo("ana@empresa.com.br", codigo, "nova-senha-9")
        todas = contas._ler()
        [c.pop("redefinir", None) for c in todas]
        contas._gravar(todas)
    assert contas.usar_codigo("ana@empresa.com.br", _com_codigo(10), "nova-senha-9")


def test_codigo_antigo_vale_enquanto_nao_ha_email():
    conta = contas.criar("Harry", "harry", SENHA, contas.ADMIN)
    todas = contas._ler()
    todas[0]["recuperacao"] = contas.proteger("ABCDEFGHJKMNPQRSTUVW")
    contas._gravar(todas)
    contas.usar_codigo("harry", "abcde-fghjk-mnpqr-stuvw", "nova-senha-9")
    with pytest.raises(ValueError):
        contas.usar_codigo("harry", "abcde-fghjk-mnpqr-stuvw", "outra-senha-9")
    assert contas.conferir_acesso("harry", "nova-senha-9")["id"] == conta["id"]


def test_trocar_a_minha_senha():
    caixa = Correio()
    s = logado(INVENTARIO_FALSO)
    url = s.iniciar()
    assert "Cadastre o seu e-mail" in ler(url)
    assert "atual está errada" in recusa(url + "conta-dados", {"email": "harry@empresa.com.br", "atual": "x"})[1]
    post(url + "conta-dados", {"email": "harry@empresa.com.br", "atual": SENHA})
    assert "conta-senha" in ler(url)  # sem o envio, vale a senha atual
    post(url + "conta-senha", {"atual": SENHA, "nova": "nova-senha-8"})
    post(url + "correio", caixa.dados())
    pagina = ler(url)
    assert "data-conta='conta-senha'" not in pagina and "data-acao='conta-codigo'" in pagina
    assert "use o código" in recusa(url + "conta-senha", {"atual": "nova-senha-8", "nova": "nova-senha-9"})[1]
    post(url + "conta-codigo")
    post(url + "conta-redefinir", {"codigo": caixa.codigo(), "nova": "nova-senha-9"})
    assert s.conta() and contas.conferir_acesso("harry", "nova-senha-9")  # quem trocou continua conectado


def test_codigo_sai_por_outro_computador(equipe, monkeypatch):
    """Só um computador sabe a senha do e-mail. Os outros deixam o recado na pasta da equipe."""
    caixa = Correio()
    url = logado(INVENTARIO_FALSO).iniciar()
    cliente()
    post(url + "correio", caixa.dados())
    de_verdade = correio.configurado
    monkeypatch.setattr(correio, "configurado", lambda: threading.current_thread().name == "do-email" and de_verdade())
    assert senhas.disponivel()
    monkeypatch.setattr(senhas, "ESPERA", 1)
    with pytest.raises(RuntimeError, match="não respondeu"):
        senhas.pedir("ana@empresa.com.br")
    assert not list((equipe / recados.PASTA).iterdir())
    monkeypatch.setattr(senhas, "ESPERA", 15)

    def outro():
        fim = time.monotonic() + 10
        while time.monotonic() < fim and len(caixa.caixa) < 2:
            senhas.atender()
            time.sleep(0.1)
    t = threading.Thread(target=outro, name="do-email")
    t.start()
    senhas.pedir("ana@empresa.com.br")
    t.join()
    assert re.fullmatch(r"\d{6}", caixa.codigo()) and not list((equipe / recados.PASTA).iterdir())


def test_contas_criadas_ao_mesmo_tempo_nao_se_perdem():
    contas.criar("Harry", "harry", SENHA, contas.ADMIN)
    linhas = [threading.Thread(target=contas.criar, args=(f"Pessoa {n}", "", SENHA, contas.CLIENTE), kwargs={"email": f"p{n}@x.com"}) for n in range(6)]
    [t.start() for t in linhas]
    [t.join() for t in linhas]
    assert len(contas.listar()) == 7 and not (config.pasta_dados() / "contas.trava").exists()


def test_trava_esquecida_nao_prende_ninguem(monkeypatch):
    monkeypatch.setattr(contas.Trava, "PRESA", 0.3)
    (config.pasta_dados() / "contas.trava").write_text("")
    contas.criar("Harry", "harry", SENHA, contas.ADMIN)
    assert contas.tem_conta()


def lista_de_chamados(equipe, **mudancas):
    c = dict({"id": 7, "titulo": "Impressora <b>", "descricao": "Parou hoje", "solicitante": "Ana, RH", "prioridade": "media", "status": "aberto", "tecnico": "", "categoria": "Impressora",
              "maquina": "PC-1", "solucao": "", "aberto_em": "2026-12-22T09:00:00", "fechado_em": ""}, **mudancas)
    (equipe / "pedidos").mkdir(exist_ok=True)
    config.gravar_json(equipe / "pedidos" / "chamados-SERVIDOR.json", {"de": "SERVIDOR", "categorias": ["Impressora", "Outros"], "lista": [c, {"id": "x"}, dict(c, id=3, status="fechado", solucao="Trocado", titulo="Mouse")]})


def test_tecnico_cuida_dos_chamados(equipe, monkeypatch):
    monkeypatch.setattr(fila, "ESPERA", 5)
    url = logado(INVENTARIO_FALSO).iniciar()
    assert "ainda não deixou a lista" in ler(url)
    lista_de_chamados(equipe)
    pagina = ler(url)
    assert "Impressora &lt;b&gt;" in pagina and "Impressora <b><" not in pagina and "Abertos (1)" in pagina and "Fechados (1)" in pagina
    feitos = []

    def sistema_de_chamados():
        fim = time.monotonic() + 8
        while time.monotonic() < fim and len(feitos) < 4:
            recados.atender(recados.CHAMADO, fazer, para="SERVIDOR")
            time.sleep(0.05)

    def fazer(d):
        feitos.append(d)
        if len(feitos) == 4:
            raise ValueError("esse chamado já está fechado")
    t = threading.Thread(target=sistema_de_chamados)
    t.start()
    alvo = {"id": "7", "de": "SERVIDOR"}
    assert "o que foi feito" in recusa(url + "fila-fechar", dict(alvo, solucao=" "))[1]
    assert "não está fechado" in recusa(url + "fila-reabrir", alvo)[1]
    assert "Nada mudou" in post(url + "fila-editar", alvo)["recado"]
    assert "não está mais na lista" in recusa(url + "fila-fechar", {"id": "99", "de": "SERVIDOR", "solucao": "feito"})[1]
    post(url + "fila-fechar", dict(alvo, solucao="Cabo trocado"))
    post(url + "fila-editar", dict(alvo, titulo="Impressora nova", descricao="Parou hoje", prioridade="alta"))
    post(url + "fila-reabrir", {"id": "3", "de": "SERVIDOR", "motivo": "voltou"})
    assert "já está fechado" in recusa(url + "fila-fechar", dict(alvo, solucao="Outra vez"))[1]
    t.join()
    assert [(d["acao"], d["chamado"], d["por"]) for d in feitos] == [("fechar", 7, "Harry"), ("editar", 7, "Harry"), ("reabrir", 3, "Harry"), ("fechar", 7, "Harry")]
    assert feitos[1]["campos"] == {"titulo": "Impressora nova", "prioridade": "alta"}  # só o que mudou
    monkeypatch.setattr(fila, "ESPERA", 0.5)
    assert "quando o Sistema de Chamados do computador SERVIDOR abrir" in post(url + "fila-fechar", dict(alvo, solucao="Depois"))["recado"]
    assert len(list((equipe / recados.PASTA).glob("*.recado"))) == 1


def test_programa_atende_os_codigos_sozinho(equipe, monkeypatch):
    chamados = []
    monkeypatch.setattr(senhas, "atender", lambda: chamados.append(1))
    monkeypatch.setattr(servidor, "ESPERA_FECHAR", 0)
    s = Servidor(INVENTARIO_FALSO)
    s.sem_janela_desde = time.monotonic() + 1
    config.salvar(relogio="nao")
    s.esperar_fechar()
    assert chamados


def test_grava_mesmo_com_outro_computador_lendo(monkeypatch):
    from pathlib import Path
    contas.criar("Harry", "harry", SENHA, contas.ADMIN)
    trocar, falhas = Path.replace, [PermissionError()] * 3
    monkeypatch.setattr(Path, "replace", lambda de, para: (_ for _ in ()).throw(falhas.pop()) if falhas else trocar(de, para))
    contas.criar("Ana", "", SENHA, contas.CLIENTE, email="ana@x.com")
    ler_json, vazias = config.ler_json, [{}] * 2
    monkeypatch.setattr(config, "ler_json", lambda a: vazias.pop() if vazias else ler_json(a))
    assert len(contas.listar()) == 2 and not falhas and not vazias
