"""Contas de quem cuida do inventário: senha protegida com scrypt, sessão e código de recuperação.

As contas ficam num arquivo na pasta da equipe, e valem em todos os computadores que usam a mesma pasta.
A primeira é a do administrador, que cadastra as outras. Nenhuma senha, código ou sessão é guardada de
forma que dê para ler de volta. O login fecha as telas do programa; quem consegue abrir a pasta da equipe
pelo Windows continua alcançando os arquivos, e por isso o acesso à pasta também precisa ser limitado.
"""

import base64
import hashlib
import hmac
import re
import secrets
import threading
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from . import config

ADMIN, TECNICO = "admin", "tecnico"
PAPEIS = {ADMIN: "Administrador", TECNICO: "Técnico"}
MINIMO_SENHA = 8
DIAS_LEMBRADO, HORAS_SESSAO = 30, 12
MAXIMO_SESSOES = 20  # por conta: uma em cada computador que ela usa
ARQUIVO = "contas.json"
COPIA = "contas-da-equipe.json"  # para entrar mesmo com a rede fora do ar
SESSAO = "sessao-da-conta.json"
OBVIAS = {"12345678", "123456789", "1234567890", "senha123", "password", "qwertyui", "11111111", "00000000", "admin123", "87654321"}
trava = threading.RLock()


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


def _novo_codigo():
    """Vinte letras e números sem os que se confundem, em quatro grupos."""
    letras = "".join(secrets.choice("ABCDEFGHJKMNPQRSTUVWXYZ23456789") for _ in range(20))
    return "-".join(letras[i:i + 5] for i in range(0, 20, 5))


def _limpar_codigo(codigo):
    return re.sub(r"[^A-Z0-9]", "", str(codigo).upper())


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
    if not caminho.is_file():
        return []
    dados = config.ler_json(caminho)
    if not isinstance(dados.get("contas"), list):  # estragado: não pode virar "crie a primeira conta"
        raise RuntimeError(f"o arquivo das contas não abre: {caminho}")
    contas = [c for c in dados["contas"] if _valida(c)]
    if equipe:
        nova = {"de": equipe, "contas": contas}
        if config.ler_json(copia) != nova:
            config.gravar_json(copia, nova)
    return contas


def _gravar(contas):
    equipe = config.carregar()["pasta_equipe"]
    if equipe and not Path(equipe).is_dir():
        raise RuntimeError("a pasta da equipe não está acessível. Confira a rede e tente de novo")
    config.gravar_json(_caminho(), {"contas": contas})


def trocar_pasta(trocar):
    """Escolhe outra pasta da equipe. Se ela ainda não tem contas, as de agora vão junto; se tem, valem as dela."""
    with trava:
        try:
            contas = _ler()
        except RuntimeError:
            contas = []  # a pasta antiga sumiu e não há cópia
        trocar()
        if contas and not _caminho().exists():
            _gravar(contas)


# ---------- contas ----------

def _limpa(c):
    return {k: c[k] for k in ("id", "nome", "usuario", "papel")} | {"ativa": c.get("ativa") is not False}


def listar():
    return sorted(map(_limpa, _ler()), key=lambda c: (not c["ativa"], c["nome"].lower()))


def tem_conta():
    return bool(_ler())


def _achar(contas, conta_id):
    conta = next((c for c in contas if c["id"] == conta_id), None)
    if not conta:
        raise ValueError("essa conta não existe mais")
    return conta


def criar(nome, usuario, senha, papel=TECNICO, primeira=False):
    """Devolve (conta, código de recuperação). O código aparece uma vez só."""
    nome, usuario = " ".join(str(nome or "").split())[:80], str(usuario or "").strip().lower()
    if len(nome) < 2:
        raise ValueError("escreva o nome")
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,39}", usuario):
        raise ValueError("o usuário precisa ter de 2 a 40 letras sem acento, números, ponto ou traço")
    if papel not in PAPEIS:
        raise ValueError("escolha administrador ou técnico")
    validar_senha(str(senha or ""), usuario)
    codigo = _novo_codigo()
    with trava:
        contas = _ler()
        if primeira and contas:
            raise ValueError("a conta do administrador já existe. Entre com ela")
        if any(c["usuario"] == usuario for c in contas):
            raise ValueError("já existe uma conta com esse usuário")
        conta = {"id": uuid.uuid4().hex, "nome": nome, "usuario": usuario, "senha": proteger(senha), "recuperacao": proteger(_limpar_codigo(codigo)),
                 "papel": papel, "ativa": True, "criado_em": datetime.now().isoformat(timespec="seconds"), "sessoes": []}
        _gravar([*contas, conta])
    return _limpa(conta), codigo


def _ativa(contas, usuario):
    return next((c for c in contas if c["usuario"] == usuario and c.get("ativa") is not False), None)


def conferir_acesso(usuario, senha):
    """A conta, ou ValueError sem dizer se o errado foi o usuário ou a senha."""
    usuario = str(usuario or "").strip().lower()[:80]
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
        _gravar(contas)


def novo_codigo(conta_id):
    codigo = _novo_codigo()
    with trava:
        contas = _ler()
        _achar(contas, conta_id)["recuperacao"] = proteger(_limpar_codigo(codigo))
        _gravar(contas)
    return codigo


def recuperar(usuario, codigo, nova):
    """Usa o código de recuperação, que é trocado por outro. Devolve (conta, código novo)."""
    usuario = str(usuario or "").strip().lower()[:80]
    _barrar("r:" + usuario, "r:todos")
    conta = _ativa(_ler(), usuario)
    if not confere(_limpar_codigo(codigo or ""), conta.get("recuperacao", "") if conta else _FALSA) or not conta:
        tentativas.errou("r:" + usuario, "r:todos")
        raise ValueError("usuário ou código de recuperação errado")
    trocar_senha(conta["id"], nova)
    tentativas.acertou("r:" + usuario, "r:todos")
    return _limpa(conta), novo_codigo(conta["id"])


def mudar(conta_id, papel=None, ativa=None):
    """Muda o papel ou desativa. Sempre sobra um administrador que consegue entrar."""
    with trava:
        contas = _ler()
        conta = _achar(contas, conta_id)
        if papel is not None and papel not in PAPEIS:
            raise ValueError("escolha administrador ou técnico")
        conta.update(papel=papel or conta["papel"], ativa=conta.get("ativa") is not False if ativa is None else bool(ativa))
        if not any(c["papel"] == ADMIN and c.get("ativa") is not False for c in contas):
            raise ValueError("precisa sobrar pelo menos um administrador ativo")
        if not conta["ativa"]:
            conta["sessoes"] = []
        _gravar(contas)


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
