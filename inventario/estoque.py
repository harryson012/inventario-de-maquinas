"""Peças em estoque e o que foi gasto em cada máquina, na pasta da equipe.

A quantidade é a soma dos movimentos. Cada movimento é um arquivo que ninguém muda depois de gravado, então dois
computadores podem registrar ao mesmo tempo sem um apagar o do outro. O Sistema de Chamados grava aqui a baixa das
peças usadas em um chamado, no mesmo formato.
"""

import re
import uuid
from datetime import date, timedelta

from . import ativos, config

PASTA = "estoque"
NOME = re.compile(r"^[0-9a-f]{32}\.json$")
CODIGO = re.compile(r"^[0-9a-f]{32}$")
TIPOS = {"entrada": "Entrada", "saida": "Saída", "acerto": "Acerto da contagem", "servico": "Serviço"}
MAXIMO = 99_999

_lidos = {}


def reais(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "x").replace(".", ",").replace("x", ".")


def dinheiro(texto):
    """'1.234,56', 'R$ 1234,56' e '1234.56' viram 1234.56. Vazio vira 0."""
    if isinstance(texto, (int, float)) and not isinstance(texto, bool):
        valor = float(texto)
    else:
        limpo = re.sub(r"[R$\s]", "", str(texto or ""))
        if "," in limpo:
            limpo = limpo.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"\d{1,3}(\.\d{3})+", limpo):
            limpo = limpo.replace(".", "")  # '1.234' é mil duzentos e trinta e quatro
        try:
            valor = float(limpo or 0)
        except ValueError:
            raise ValueError("escreva o valor como 1234,56") from None
    if not 0 <= valor < 100_000_000:
        raise ValueError("esse valor não parece certo")
    return round(valor, 2)


def _inteiro(texto, minimo, nome):
    try:
        n = int(str(texto).strip())
    except ValueError:
        n = None
    if n is None or not minimo <= n <= MAXIMO:
        raise ValueError(f"{nome} precisa ser um número de {minimo} a {MAXIMO}")
    return n


def _numero(valor):
    return valor if isinstance(valor, (int, float)) and not isinstance(valor, bool) and abs(valor) < 1e9 else 0


def _linha(texto, tamanho=200):
    return " ".join(str(texto or "").split())[:tamanho]


def _dia(texto):
    try:
        dia = date.fromisoformat(str(texto)) if texto else date.today()
    except ValueError:
        raise ValueError("a data não está certa") from None
    if dia > date.today():
        raise ValueError("a data não pode ser no futuro")
    return dia.isoformat()


def pasta(qual):
    destino = ativos.pasta().parent / PASTA / qual
    destino.mkdir(parents=True, exist_ok=True)
    return destino


def movimentos():
    """Do mais novo para o mais antigo. Os já lidos ficam guardados, porque nunca mudam."""
    lista = []
    for a in pasta("movimentos").iterdir():
        if not NOME.match(a.name):
            continue
        if str(a) not in _lidos:
            m = config.ler_json(a)
            if m.get("tipo") not in TIPOS:
                continue
            _lidos[str(a)] = {"id": a.stem, "tipo": m["tipo"], "quantidade": int(_numero(m.get("quantidade"))), "custo": float(_numero(m.get("custo"))), "gravado": a.stat().st_mtime,
                              "chamado": int(_numero(m.get("chamado"))), **{k: _linha(m.get(k)) for k in ("peca", "maquina", "data", "quem", "descricao")}}
        lista.append(_lidos[str(a)])
    return sorted(lista, key=lambda m: (m["data"], m["gravado"]), reverse=True)


def pecas(arquivadas=False):
    """[{id, nome, minimo, custo, quantidade, arquivada}], primeiro as que estão acabando."""
    total = {}
    for m in movimentos():
        total[m["peca"]] = total.get(m["peca"], 0) + m["quantidade"]
    lista = []
    for a in pasta("pecas").iterdir():
        p = config.ler_json(a) if NOME.match(a.name) else {}
        if p.get("nome") and (arquivadas or not p.get("arquivada")):
            lista.append({"id": a.stem, "nome": _linha(p["nome"], 120), "minimo": int(_numero(p.get("minimo"))), "custo": float(_numero(p.get("custo"))),
                          "quantidade": total.get(a.stem, 0), "arquivada": bool(p.get("arquivada"))})
    return sorted(lista, key=lambda p: (not acabando(p), p["nome"].lower()))


def acabando(p):
    return p["minimo"] > 0 and p["quantidade"] <= p["minimo"]


def _peca(codigo):
    achada = next((p for p in pecas(arquivadas=True) if p["id"] == codigo), None) if CODIGO.match(str(codigo)) else None
    if not achada:
        raise ValueError("essa peça não está mais na lista")
    return achada


def _anotar(tipo, quem, peca="", quantidade=0, custo=0.0, maquina="", data="", descricao=""):
    config.gravar_json(pasta("movimentos") / f"{uuid.uuid4().hex}.json", {"tipo": tipo, "peca": peca, "quantidade": quantidade, "custo": round(custo, 2), "maquina": maquina,
                                                                           "data": data or date.today().isoformat(), "quem": _linha(quem, 80), "chamado": 0, "descricao": _linha(descricao)})


def _gravar_peca(codigo, p):
    config.gravar_json(pasta("pecas") / f"{codigo}.json", {k: p[k] for k in ("nome", "minimo", "custo", "arquivada")})


def salvar_peca(dados, quem):
    nome = _linha(dados.get("nome"), 120)
    if len(nome) < 2:
        raise ValueError("escreva o nome da peça")
    p = {"nome": nome, "minimo": _inteiro(dados.get("minimo") or 0, 0, "o mínimo"), "custo": dinheiro(dados.get("custo")), "arquivada": False}
    codigo = dados.get("id")
    if any(o["nome"].lower() == nome.lower() and o["id"] != codigo for o in pecas()):
        raise ValueError("já existe uma peça com esse nome")
    if codigo:
        _peca(codigo)
        return _gravar_peca(codigo, p)
    inicial = _inteiro(dados.get("quantidade") or 0, 0, "a quantidade")
    codigo = uuid.uuid4().hex
    _gravar_peca(codigo, p)
    if inicial:
        _anotar("acerto", quem, codigo, inicial, descricao="Quantidade ao cadastrar")


def arquivar(codigo):
    """Some da lista, mas o que ela custou em cada máquina continua."""
    _gravar_peca(codigo, dict(_peca(codigo), arquivada=True))


def _maquina(codigo):
    if codigo and not any(a["id"] == codigo for a in ativos.ler_todos()):
        raise ValueError("essa máquina não está mais na lista")
    return codigo or ""


def movimentar(dados, quem):
    """Entrada (compra), saída (uso) ou acerto (a contagem da prateleira deu outro número)."""
    p, tipo, quando = _peca(dados.get("id")), dados.get("tipo"), _dia(dados.get("data"))
    if tipo == "acerto":
        contei = _inteiro(dados.get("quantidade"), 0, "a quantidade")
        if contei != p["quantidade"]:
            _anotar("acerto", quem, p["id"], contei - p["quantidade"], data=quando, descricao=dados.get("descricao"))
        return
    n = _inteiro(dados.get("quantidade"), 1, "a quantidade")
    if tipo == "entrada":
        custo = dinheiro(dados.get("custo")) or p["custo"]
        _anotar("entrada", quem, p["id"], n, custo * n, data=quando, descricao=dados.get("descricao"))
        if custo != p["custo"]:
            _gravar_peca(p["id"], dict(p, custo=custo))
    elif tipo == "saida":
        if n > p["quantidade"]:
            raise ValueError(f"só há {p['quantidade']} no estoque. Se a prateleira tem mais, use Acertar a contagem")
        _anotar("saida", quem, p["id"], -n, p["custo"] * n, _maquina(dados.get("maquina")), quando, dados.get("descricao"))
    else:
        raise ValueError("movimento desconhecido")


# ---------- manutenção de cada máquina ----------

def anotar_servico(dados, quem):
    """Conserto ou troca em uma máquina. Com peça do estoque, a baixa sai junto."""
    maquina, descricao, quando, custo = _maquina(dados.get("id")), _linha(dados.get("descricao")), _dia(dados.get("data")), dinheiro(dados.get("custo"))
    if not maquina:
        raise ValueError("essa máquina não está mais na lista")
    if dados.get("peca"):
        movimentar({"id": dados["peca"], "tipo": "saida", "quantidade": dados.get("quantidade") or 1, "maquina": maquina, "data": quando, "descricao": descricao}, quem)
        if not custo:
            return
    if len(descricao) < 3:
        raise ValueError("escreva o que foi feito")
    _anotar("servico", quem, custo=custo, maquina=maquina, data=quando, descricao=descricao)


def da_maquina(codigo):
    """O histórico para a tela: [{data, texto, custo, quem, chamado}]."""
    nomes = {p["id"]: p["nome"] for p in pecas(arquivadas=True)}
    return [{"data": m["data"], "custo": m["custo"], "quem": m["quem"], "chamado": m["chamado"],
             "texto": m["descricao"] if m["tipo"] == "servico" else f"{-m['quantidade']} {nomes.get(m['peca'], 'peça')}" + (f". {m['descricao']}" if m["descricao"] else "")}
            for m in movimentos() if m["maquina"] == codigo and m["tipo"] in ("saida", "servico")]


def custos(dias=None, hoje=None):
    """{máquina: reais} em peças e serviços, em todo o tempo ou nos últimos dias."""
    desde = ((hoje or date.today()) - timedelta(days=dias)).isoformat() if dias else ""
    total = {}
    for m in movimentos():
        if m["maquina"] and m["tipo"] in ("saida", "servico") and m["data"] >= desde:
            total[m["maquina"]] = round(total.get(m["maquina"], 0) + m["custo"], 2)
    return total
