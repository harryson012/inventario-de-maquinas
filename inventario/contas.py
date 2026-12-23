"""Contas de quem usa o programa: senha protegida com scrypt, sessão e código de senha enviado por e-mail.

Três papéis: o cliente abre chamados e só vê os dele, o técnico cuida dos chamados e das máquinas, e o administrador
vê tudo e cuida das contas. Elas ficam na pasta da equipe e valem em todos os computadores que usam a mesma pasta.
Nenhuma senha, código ou sessão é guardada de forma que dê para ler de volta. O login fecha as telas do programa; quem
consegue abrir a pasta da equipe pelo Windows continua alcançando os arquivos, e por isso o acesso a ela também
precisa ser limitado.
"""

import base64
import hashlib
import hmac
import os
import re
import secrets
import threading
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from . import config, correio

ADMIN, TECNICO, CLIENTE = "admin", "tecnico", "cliente"
PAPEIS = {ADMIN: "Administrador", TECNICO: "Técnico", CLIENTE: "Cliente"}
MINIMO_SENHA = 8
DIAS_LEMBRADO, HORAS_SESSAO = 30, 12
MAXIMO_SESSOES = 20  # por conta: uma em cada computador que ela usa
ARQUIVO = "contas.json"
CLIENTES = "clientes.json"  # separado: até a 2.2.0 o programa apagaria contas de um papel que não conhece
VALE_MINUTOS, MAXIMO_ERROS = 15, 5  # do código que vai por e-mail
ENTRE_ENVIOS, ENVIOS_POR_HORA = 60, 5  # segundos entre um código e outro, por conta
COPIA = "contas-da-equipe.json"  # para entrar mesmo com a rede fora do ar
SESSAO = "sessao-da-conta.json"
OBVIAS = {"12345678", "123456789", "1234567890", "senha123", "password", "qwertyui", "11111111", "00000000", "admin123", "87654321"}


class Trava:
    """Uma mudança por vez, também entre computadores: quem vai gravar cria um arquivo ao lado das contas."""
    PRESA, DESISTE = 8, 15  # segundos: até valer como esquecida por quem caiu no meio, e até desistir

    def __init__(self):
        self.aqui, self.voltas, self.arquivo = threading.RLock(), 0, None

    def __enter__(self):
        self.aqui.acquire()
        self.voltas += 1
        if self.voltas == 1:
            try:
                self.arquivo = self._pegar()
            except BaseException:
                self.voltas -= 1
                self.aqui.release()
                raise

    def __exit__(self, *_):
        self.voltas -= 1
        if not self.voltas and self.arquivo:
            self.arquivo.unlink(missing_ok=True)
            self.arquivo = None
        self.aqui.release()

    def _pegar(self):
        arquivo, comeco, visto = _caminho().with_name("contas.trava"), time.monotonic(), (None, 0)
        while True:
            try:
                os.close(os.open(arquivo, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                return arquivo
            except FileNotFoundError:
                return None  # a pasta sumiu: quem for gravar avisa
            except (FileExistsError, PermissionError):  # no Windows, um arquivo sendo apagado responde "sem permissão"
                try:
                    marca = arquivo.stat().st_mtime_ns
                except OSError:
                    marca = None
                agora = time.monotonic()
                if marca != visto[0]:
                    visto = (marca, agora)
                elif marca and agora - visto[1] > self.PRESA:
                    arquivo.unlink(missing_ok=True)
                if agora - comeco > self.DESISTE:
                    raise RuntimeError("não deu para gravar na pasta da equipe. Confira a rede e a permissão, e tente de novo") from None
                time.sleep(0.05)


trava = Trava()


# ---------- senha ----------

def _derivar(senha, sal):
    return hashlib.scrypt(senha.encode("utf-8"), salt=sal, n=2 ** 14, r=8, p=1, dklen=32)


def proteger(senha):
    sal = secrets.token_bytes(16)
    return base64.b64encode(sal).decode() + "$" + base64.b64encode(_derivar(senha, sal)).decode()


_FALSA = proteger(secrets.token_hex(8))  # usuário que não existe gasta o mesmo tempo de um que existe


def confere(senha, protegida):
    try:
        sal, certo = (base64.b64decode(p) for p in protegida.split("$"))
    except ValueError:
        return False
    return hmac.compare_digest(_derivar(str(senha)[:200], sal), certo)


def validar_senha(senha, usuario=""):
    if len(senha) < MINIMO_SENHA:
        raise ValueError(f"a senha precisa ter pelo menos {MINIMO_SENHA} caracteres")
    if len(senha) > 200:
        raise ValueError("a senha é longa demais")
    if senha.lower() in OBVIAS or len(set(senha)) < 3 or (usuario and senha.lower() == usuario):
        raise ValueError("essa senha é fácil de adivinhar. Escolha outra")


# ---------- tentativas ----------

class Tentativas:
    """Depois de cinco erros seguidos, cada novo erro faz esperar mais, até quinze minutos."""

    def __init__(self):
        self.erros, self.trava = {}, threading.Lock()

    def espera(self, *chaves):
        agora = time.monotonic()
        with self.trava:
            return max(0, *(int(self.erros.get(c, (0, 0))[1] - agora + 0.999) for c in chaves))

    def errou(self, *chaves):
        agora = time.monotonic()
        with self.trava:
            if len(self.erros) > 5000:
                self.erros = {c: v for c, v in self.erros.items() if v[1] > agora}
            for c in chaves:
                n = self.erros.get(c, (0, 0))[0] + 1
                self.erros[c] = (n, agora + (min(900, 30 * 2 ** (n - 5)) if n >= 5 else 0))

    def acertou(self, *chaves):
        with self.trava:
            for c in chaves:
                self.erros.pop(c, None)


tentativas = Tentativas()


class Bloqueado(ValueError):
    pass


class MuitosCodigos(ValueError):
    pass


def _barrar(*chaves):
    falta = tentativas.espera(*chaves)
    if falta:
        raise Bloqueado(f"muitas tentativas erradas. Espere {falta} segundos" if falta < 90 else f"muitas tentativas erradas. Espere {falta // 60 + 1} minutos")


# ---------- arquivo ----------

def _caminho():
    equipe = config.carregar()["pasta_equipe"]
    return (Path(equipe) if equipe else config.pasta_dados()) / ARQUIVO


def _valida(c):
    return isinstance(c, dict) and all(isinstance(c.get(k), str) and c[k] for k in ("id", "nome", "usuario", "senha")) and c.get("papel") in PAPEIS


def _ler():
    """Contas da equipe. Com a pasta fora do ar, vale a última cópia; sem cópia, avisa em vez de fingir que não há conta."""
    caminho, copia = _caminho(), config.pasta_dados() / COPIA
    equipe = config.carregar()["pasta_equipe"]
    if equipe and not Path(equipe).is_dir():
        salvo = config.ler_json(copia)
        if salvo.get("de") == equipe:
            return [c for c in salvo.get("contas") or [] if _valida(c)]
        raise RuntimeError("a pasta da equipe não está acessível, e é nela que ficam as contas")
    contas = {}
    for arquivo in (caminho, caminho.with_name(CLIENTES)):
        if not arquivo.is_file():
            continue
        for _ in range(10):
            dados = config.ler_json(arquivo)
            if isinstance(dados.get("contas"), list):
                break
            time.sleep(0.05)  # no Windows, o arquivo pode estar sendo trocado neste instante
        else:  # estragado: não pode virar "crie a primeira conta"
            raise RuntimeError(f"o arquivo das contas não abre: {arquivo}")
        for c in filter(_valida, dados["contas"]):
            contas.setdefault(c["id"], c)
    contas = list(contas.values())
    if equipe:
        nova = {"de": equipe, "contas": contas}
        if config.ler_json(copia) != nova:
            config.gravar_json(copia, nova)
    return contas


def _gravar(contas):
    equipe = config.carregar()["pasta_equipe"]
    if equipe and not Path(equipe).is_dir():
        raise RuntimeError("a pasta da equipe não está acessível. Confira a rede e tente de novo")
    caminho = _caminho()
    partes = {caminho: [c for c in contas if c["papel"] != CLIENTE], caminho.with_name(CLIENTES): [c for c in contas if c["papel"] == CLIENTE]}
    antes = {a: config.ler_json(a).get("contas") or [] for a in partes}
    # Quem muda de papel troca de arquivo: primeiro entra no novo e só depois sai do antigo.
    for arquivo in sorted(partes, key=lambda a: len(partes[a]) <= len(antes[a])):
        if partes[arquivo] != antes[arquivo] or (arquivo == caminho and not arquivo.is_file()):
            config.gravar_json(arquivo, {"contas": partes[arquivo]})


def trocar_pasta(trocar):
    """Escolhe outra pasta da equipe. Se ela ainda não tem contas, as de agora vão junto; se tem, valem as dela."""
    with trava:
        try:
            contas = _ler()
        except RuntimeError:
            contas = []  # a pasta antiga sumiu e não há cópia
        trocar()
        if contas and not _caminho().exists() and not _caminho().with_name(CLIENTES).exists():
            _gravar(contas)


# ---------- contas ----------

def _limpa(c):
    return {k: str(c.get(k) or "") for k in ("id", "nome", "usuario", "papel", "email", "setor")} | {"ativa": c.get("ativa") is not False}


def listar():
    return sorted(map(_limpa, _ler()), key=lambda c: (not c["ativa"], list(PAPEIS).index(c["papel"]), c["nome"].lower()))


def tem_conta():
    """Se já há alguém da equipe. Só clientes não contam: falta quem cuide do programa."""
    return any(c["papel"] != CLIENTE for c in _ler())


def _achar(contas, conta_id):
    conta = next((c for c in contas if c["id"] == conta_id), None)
    if not conta:
        raise ValueError("essa conta não existe mais")
    return conta


def _livre(contas, menos="", **campos):
    for campo, valor in campos.items():
        if valor and any(valor in (c["usuario"], c.get("email")) and c["id"] != menos for c in contas):
            raise ValueError("já existe uma conta com esse e-mail" if campo == "email" else "já existe uma conta com esse usuário")


def criar(nome, usuario, senha, papel=TECNICO, primeira=False, email="", setor=""):
    """Conta da equipe tem usuário; a do cliente entra com o e-mail."""
    nome, setor = (" ".join(str(t or "").split())[:n] for t, n in ((nome, 80), (setor, 80)))
    if len(nome) < 2:
        raise ValueError("escreva o nome")
    if papel not in PAPEIS:
        raise ValueError("escolha cliente, técnico ou administrador")
    email = correio.endereco(email) if email or papel == CLIENTE else ""
    usuario = email if papel == CLIENTE else str(usuario or "").strip().lower()
    if papel != CLIENTE and not re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,39}", usuario):
        raise ValueError("o usuário precisa ter de 2 a 40 letras sem acento, números, ponto ou traço")
    validar_senha(str(senha or ""), usuario)
    protegida = proteger(senha)
    with trava:
        contas = _ler()
        if primeira and any(c["papel"] != CLIENTE for c in contas):
            raise ValueError("a conta do administrador já existe. Entre com ela")
        _livre(contas, email=email, usuario=usuario)
        conta = {"id": uuid.uuid4().hex, "nome": nome, "usuario": usuario, "email": email, "setor": setor, "senha": protegida, "papel": papel, "ativa": True,
                 "criado_em": datetime.now().isoformat(timespec="seconds"), "sessoes": []}
        _gravar([*contas, conta])
    return _limpa(conta)


def _ativa(contas, quem):
    """Por usuário ou por e-mail."""
    return next((c for c in contas if quem and quem in (c["usuario"], c.get("email")) and c.get("ativa") is not False), None)


def _quem(texto):
    return str(texto or "").strip().lower()[:120]


def conferir_acesso(usuario, senha):
    """A conta, ou ValueError sem dizer se o errado foi o usuário ou a senha."""
    usuario = _quem(usuario)
    _barrar(usuario, "todos")
    conta = _ativa(_ler(), usuario)
    if not confere(senha, conta["senha"] if conta else _FALSA) or not conta:
        tentativas.errou(usuario, "todos")
        raise ValueError("usuário ou senha errados")
    tentativas.acertou(usuario, "todos")
    return _limpa(conta)


def trocar_senha(conta_id, nova, manter=""):
    """Troca a senha e encerra as outras sessões da conta."""
    with trava:
        contas = _ler()
        conta = _achar(contas, conta_id)
        validar_senha(str(nova or ""), conta["usuario"])
        conta.update(senha=proteger(nova), sessoes=[s for s in conta.get("sessoes") or [] if manter and s.get("codigo") == _marca(manter)])
        conta.pop("redefinir", None)
        conta.pop("recuperacao", None)  # o código que aparecia na tela, até a 2.2.0
        _gravar(contas)


def mudar_dados(conta_id, email, setor=None):
    with trava:
        contas = _ler()
        conta, email = _achar(contas, conta_id), correio.endereco(email)
        _livre(contas, conta_id, email=email)
        conta["email"] = email
        if conta["papel"] == CLIENTE:
            conta["usuario"] = email
        if setor is not None:
            conta["setor"] = " ".join(str(setor).split())[:80]
        _gravar(contas)


# ---------- código por e-mail ----------

def achar(quem):
    """A conta ativa com esse usuário ou e-mail, ou None. Só para uso interno: a tela nunca diz se ela existe."""
    conta = _ativa(_ler(), _quem(quem))
    return _limpa(conta) if conta else None


def preparar_codigo(conta_id):
    """(conta, código de seis números). Vale por alguns minutos, e só o último enviado."""
    codigo, agora = f"{secrets.randbelow(10 ** 6):06d}", datetime.now()
    protegido = proteger(codigo)
    with trava:
        contas = _ler()
        conta = _achar(contas, conta_id)
        if not conta.get("email") or conta.get("ativa") is False:
            raise ValueError("essa conta não tem e-mail")
        envios = [e for e in (conta.get("redefinir") or {}).get("envios") or [] if str(e) > (agora - timedelta(hours=1)).isoformat()]
        if envios and envios[-1] > (agora - timedelta(seconds=ENTRE_ENVIOS)).isoformat():
            raise MuitosCodigos("um código acabou de ser enviado. Espere um minuto para pedir outro")
        if len(envios) >= ENVIOS_POR_HORA:
            raise MuitosCodigos("já foram enviados muitos códigos. Tente de novo daqui a uma hora")
        conta["redefinir"] = {"codigo": protegido, "vence": (agora + timedelta(minutes=VALE_MINUTOS)).isoformat(), "erros": 0, "envios": [*envios, agora.isoformat()]}
        _gravar(contas)
    return _limpa(conta), codigo


def usar_codigo(quem, codigo, nova, manter=""):
    """Troca a senha com o código do e-mail. Cinco erros, e ele deixa de valer.

    Quem ainda não cadastrou o e-mail pode usar, uma última vez, o código que anotou até a versão 2.2.0.
    """
    quem, antigo = _quem(quem), re.sub(r"[^A-Z0-9]", "", str(codigo or "").upper())
    codigo = re.sub(r"\D", "", antigo)
    _barrar("c:" + quem, "c:todos")
    with trava:
        contas = _ler()
        conta = _ativa(contas, quem)
        r = (conta or {}).get("redefinir") or {}
        vale = bool(r.get("codigo")) and str(r.get("vence")) > datetime.now().isoformat() and int(r.get("erros") or 0) < MAXIMO_ERROS
        if len(antigo) == 20 and conta and not conta.get("email") and conta.get("recuperacao"):
            certo = confere(antigo, conta["recuperacao"])
        else:
            certo = confere(codigo, r["codigo"] if vale else _FALSA) and vale
        if not certo:
            tentativas.errou("c:" + quem, "c:todos")
            if vale:
                r["erros"] = int(r.get("erros") or 0) + 1
                _gravar(contas)
            raise ValueError("código errado ou vencido. Confira o último e-mail, ou peça outro")
        trocar_senha(conta["id"], nova, manter)
    tentativas.acertou("c:" + quem, "c:todos")
    return _limpa(conta)


def _sobra_admin(contas):
    if not any(c["papel"] == ADMIN and c.get("ativa") is not False for c in contas):
        raise ValueError("precisa sobrar pelo menos um administrador ativo")


def mudar(conta_id, papel=None, ativa=None):
    """Muda o papel ou desativa. Sempre sobra um administrador que consegue entrar."""
    with trava:
        contas = _ler()
        conta = _achar(contas, conta_id)
        if papel is not None and papel not in PAPEIS:
            raise ValueError("escolha cliente, técnico ou administrador")
        conta.update(papel=papel or conta["papel"], ativa=conta.get("ativa") is not False if ativa is None else bool(ativa))
        _sobra_admin(contas)
        if not conta["ativa"]:
            conta["sessoes"] = []
        _gravar(contas)


def excluir(conta_id, quem_pede):
    """Apaga a conta de vez. Os chamados que ela abriu continuam."""
    if conta_id == quem_pede:
        raise ValueError("você não pode excluir a sua própria conta. Peça a outro administrador")
    with trava:
        contas = _ler()
        conta = _achar(contas, conta_id)
        sobram = [c for c in contas if c["id"] != conta_id]
        _sobra_admin(sobram)
        _gravar(sobram)
    return _limpa(conta)


# ---------- sessão deste computador ----------

def _marca(codigo):
    return hashlib.sha256(str(codigo).encode()).hexdigest()


def entrar(conta_id, lembrar=False):
    """Deixa este usuário do Windows conectado. Devolve o código da sessão."""
    codigo, agora = secrets.token_urlsafe(32), datetime.now()
    vence = (agora + (timedelta(days=DIAS_LEMBRADO) if lembrar else timedelta(hours=HORAS_SESSAO))).isoformat(timespec="seconds")
    with trava:
        contas = _ler()
        conta = _achar(contas, conta_id)
        validas = [s for s in conta.get("sessoes") or [] if isinstance(s, dict) and str(s.get("vence")) > agora.isoformat()]
        conta["sessoes"] = [*validas, {"codigo": _marca(codigo), "vence": vence}][-MAXIMO_SESSOES:]
        _gravar(contas)
    if lembrar:
        config.gravar_json(config.pasta_dados() / SESSAO, {"codigo": codigo, "da": PORTA})
    return codigo


PORTA = 2


def lembrada():
    """A sessão guardada neste computador. A de antes do login na entrada (2.2.0) não vale: a pessoa entra uma vez."""
    salva = config.ler_json(config.pasta_dados() / SESSAO)
    return str(salva.get("codigo") or "") if salva.get("da") == PORTA else ""


def da_sessao(codigo):
    """A conta conectada, ou None."""
    if not codigo:
        return None
    marca, agora = _marca(codigo), datetime.now().isoformat(timespec="seconds")
    for c in _ler():
        if c.get("ativa") is not False and any(isinstance(s, dict) and s.get("codigo") == marca and str(s.get("vence")) > agora for s in c.get("sessoes") or []):
            return _limpa(c)
    return None


def sair(codigo):
    (config.pasta_dados() / SESSAO).unlink(missing_ok=True)
    with trava:
        contas = _ler()
        for c in contas:
            c["sessoes"] = [s for s in c.get("sessoes") or [] if isinstance(s, dict) and s.get("codigo") != _marca(codigo)]
        _gravar(contas)
