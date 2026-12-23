"""Licenças compradas: quantas são, quantas estão em uso e quando vencem. Ficam na pasta da equipe.

O uso sai da lista de programas dos computadores. A chave do produto não é guardada: quem acessa a pasta leria.
"""

import re
import unicodedata
import uuid
from datetime import date

from . import ativos, config, programas
from .estoque import _inteiro, _linha, dinheiro

PASTA = "licencas"
CODIGO = re.compile(r"^[0-9a-f]{32}$")
CICLOS = {"mes": "por mês", "ano": "por ano", "unica": "uma vez só"}
AVISO = 30  # dias antes de vencer


def pasta():
    destino = ativos.pasta().parent / PASTA
    destino.mkdir(exist_ok=True)
    return destino


def _simples(texto):
    return "".join(c for c in unicodedata.normalize("NFD", str(texto).lower()) if not unicodedata.combining(c))


def _numero(valor):
    return valor if isinstance(valor, (int, float)) and not isinstance(valor, bool) and 0 <= valor < 1e9 else 0


def _data(texto):
    try:
        return date.fromisoformat(str(texto)).isoformat() if texto else ""
    except ValueError:
        return ""


def salvar(dados):
    codigo = dados.get("id") or uuid.uuid4().hex
    if not CODIGO.match(str(codigo)) or (dados.get("id") and not (pasta() / f"{codigo}.json").is_file()):
        raise ValueError("essa licença não está mais na lista")
    nome = _linha(dados.get("nome"), 120)
    if len(nome) < 2:
        raise ValueError("escreva o nome do programa")
    if dados.get("vence") and not _data(dados["vence"]):
        raise ValueError("a data de vencimento não está certa")
    config.gravar_json(pasta() / f"{codigo}.json", {
        "nome": nome, "fornecedor": _linha(dados.get("fornecedor"), 120), "busca": _linha(dados.get("busca"), 120), "quantidade": _inteiro(dados.get("quantidade") or 1, 1, "a quantidade"),
        "em_uso": _inteiro(dados.get("em_uso") or 0, 0, "o número em uso"), "vence": _data(dados.get("vence")), "custo": dinheiro(dados.get("custo")),
        "ciclo": dados.get("ciclo") if dados.get("ciclo") in CICLOS else "ano", "obs": _linha(dados.get("obs"), 300)})


def excluir(codigo):
    if not CODIGO.match(str(codigo)):
        raise ValueError("essa licença não está mais na lista")
    (pasta() / f"{codigo}.json").unlink(missing_ok=True)


def ler_todas(todos, hoje=None):
    """As licenças com o uso e a situação, primeiro as que pedem atenção."""
    hoje, lista, da_equipe = hoje or date.today(), [], None
    for a in pasta().glob("*.json"):
        bruto = config.ler_json(a) if CODIGO.match(a.stem) else {}
        if not bruto.get("nome"):
            continue
        l = {"id": a.stem, **{k: _linha(bruto.get(k), 300) for k in ("nome", "fornecedor", "busca", "obs")}, "quantidade": max(1, int(_numero(bruto.get("quantidade")))), "em_uso": int(_numero(bruto.get("em_uso"))),
             "vence": _data(bruto.get("vence")), "custo": float(_numero(bruto.get("custo"))), "ciclo": bruto.get("ciclo") if bruto.get("ciclo") in CICLOS else "ano"}
        l["onde"] = []
        if l["busca"]:
            da_equipe = programas.da_equipe(todos) if da_equipe is None else da_equipe
            onde = {o["id"]: o for p in da_equipe if _simples(l["busca"]) in _simples(p["nome"]) for o in p["onde"]}
            l["onde"] = sorted(({"maquina": o["maquina"], "responsavel": o["responsavel"], "versao": o["versao"]} for o in onde.values()), key=lambda o: o["maquina"].lower())
        l["usadas"] = len(l["onde"]) if l["busca"] else l["em_uso"]
        l["dias"] = (date.fromisoformat(l["vence"]) - hoje).days if l["vence"] else None
        l["avisos"] = _avisos(l)
        lista.append(l)
    return sorted(lista, key=lambda l: (not l["avisos"], l["dias"] if l["dias"] is not None else 99999, l["nome"].lower()))


def _avisos(l):
    """[(tipo, texto)]"""
    avisos, dias = [], l["dias"]
    if dias is not None and dias < 0:
        avisos.append(("venceu", f"venceu em {date.fromisoformat(l['vence']):%d/%m/%Y}"))
    elif dias is not None and dias <= AVISO:
        avisos.append(("vence", "vence hoje" if not dias else f"vence em {dias} {'dia' if dias == 1 else 'dias'}, em {date.fromisoformat(l['vence']):%d/%m/%Y}"))
    if l["usadas"] > l["quantidade"]:
        avisos.append(("falta", f"{l['usadas']} em uso, {l['quantidade']} {'comprada' if l['quantidade'] == 1 else 'compradas'}"))
    return avisos


def por_ano(lista):
    """Quanto as assinaturas custam em um ano."""
    return round(sum(l["custo"] * {"mes": 12, "ano": 1}.get(l["ciclo"], 0) for l in lista), 2)
