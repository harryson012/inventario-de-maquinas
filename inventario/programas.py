"""Programas da equipe: cada computador deixa a sua lista na pasta da equipe, e aqui elas viram uma só.

Quem cuida do inventário marca os programas que não deveriam estar instalados.
"""

import re
from collections import Counter

from . import ativos, config
from .historico import _sem_versao

PASTA = "programas"
NAO_PERMITIDOS = "programas-nao-permitidos.json"
MAXIMO = 1500  # programas por computador
NOME = re.compile(r"^pc-[0-9a-f]{8,40}$")


def pasta():
    destino = ativos.pasta().parent / PASTA
    destino.mkdir(exist_ok=True)
    return destino


def registrar(inv):
    """Grava a lista deste computador. Lista vazia é leitura que falhou, e não apaga a anterior."""
    lista = [[p["nome"][:150], p["versao"][:60], p["fabricante"][:100]] for p in inv["programas"] if not re.match(r"KB\d+", p["nome"])][:MAXIMO]
    if not lista:
        return
    arquivo, dados = pasta() / f"{ativos.codigo_deste(inv)}.json", {"programas": lista}
    if config.ler_json(arquivo) != dados:
        config.gravar_json(arquivo, dados)


def _chave(nome):
    return _sem_versao(" ".join(str(nome).split()))[:150]


def _nome(nomes):
    """O nome mais curto, sem a versão, que tem coluna própria."""
    curto = min(nomes, key=lambda n: (len(n), n))
    return " ".join(re.sub(r"\bv?\d+(?:[._]\d+)+\b|\(.*?\)", " ", curto).split()).strip(" -") or curto


def nao_permitidos():
    salvo = config.ler_json(ativos.pasta().parent / NAO_PERMITIDOS).get("programas")
    return {str(n) for n in salvo if n} if isinstance(salvo, list) else set()


def permitir(chave, permitido):
    lista = nao_permitidos()
    chave = _chave(chave)
    if not chave:
        raise ValueError("programa inválido")
    (lista.discard if permitido else lista.add)(chave)
    config.gravar_json(ativos.pasta().parent / NAO_PERMITIDOS, {"programas": sorted(lista)})


def da_equipe(todos):
    """[{chave, nome, fabricante, versoes, proibido, onde: [{maquina, responsavel, versao}]}], primeiro os não permitidos."""
    proibidos, juntos = nao_permitidos(), {}
    maquinas = {a["id"]: a for a in todos if a["origem"] == "automatico" and not a["baixado"]}
    for arquivo in sorted(pasta().glob("*.json")):
        maquina = maquinas.get(arquivo.stem) if NOME.match(arquivo.stem) else None
        lista = config.ler_json(arquivo).get("programas") if maquina else None
        vistos = set()
        for p in lista[:MAXIMO] if isinstance(lista, list) else []:
            if not isinstance(p, list) or len(p) != 3 or not p[0]:
                continue
            nome, versao, fabricante = (str(v)[:150] for v in p)
            chave = _chave(nome)
            if (chave, versao) in vistos:
                continue
            vistos.add((chave, versao))
            item = juntos.setdefault(chave, {"chave": chave, "nomes": Counter(), "fabricante": fabricante, "onde": []})
            item["nomes"][nome] += 1
            item["onde"].append({"maquina": maquina["nome"], "responsavel": maquina["responsavel"], "versao": versao, "id": maquina["id"]})
    resultado = []
    for item in juntos.values():
        versoes = Counter(o["versao"] for o in item["onde"] if o["versao"])
        resultado.append({"chave": item["chave"], "nome": _nome(item["nomes"]), "fabricante": item["fabricante"], "proibido": item["chave"] in proibidos,
                          "versoes": [v for v, _ in versoes.most_common()], "computadores": len({o["id"] for o in item["onde"]}),
                          "onde": sorted(item["onde"], key=lambda o: o["maquina"].lower())})
    return sorted(resultado, key=lambda p: (not p["proibido"], p["nome"].lower()))


def indevidos(lista):
    """{id do computador: [nomes]} dos programas que não deveriam estar instalados."""
    achados = {}
    for p in lista:
        if p["proibido"]:
            for o in p["onde"]:
                if p["nome"] not in achados.setdefault(o["id"], []):
                    achados[o["id"]].append(p["nome"])
    return achados
