"""Quando trocar cada computador: soma idade, memória, disco, bateria, chamados e gasto com conserto, e mostra os motivos."""

from datetime import date

from . import config, estoque, pedidos
from .bateria import RUIM

AGORA, PLANEJAR, MANTER = "Trocar", "Planejar", "Manter"
MEMORIA_BOA = 7.5
MUITOS_CHAMADOS, ALGUNS_CHAMADOS = 6, 3


def chamados_por_maquina():
    """{identidade: chamados em 12 meses}, do arquivo que o Sistema de Chamados deixa ao lado dos pedidos."""
    total = {}
    try:
        arquivos = list(pedidos.pasta().glob("contagem-*.json"))
    except (OSError, RuntimeError):
        return total
    for arquivo in arquivos:
        maquinas = config.ler_json(arquivo).get("maquinas")
        for k, n in maquinas.items() if isinstance(maquinas, dict) else ():
            if isinstance(n, int) and 0 < n < 10_000:
                total[k] = total.get(k, 0) + n
    return total


def idade(ativo, hoje=None):
    """Anos desde a compra, ou None."""
    if not ativo["compra"]:
        return None
    return max(0.0, ((hoje or date.today()) - date.fromisoformat(ativo["compra"])).days / 365.25)


def avaliar(ativo, chamados=0, hoje=None, gasto=0):
    """{'nota', 'situacao', 'motivos', 'conselho', 'idade'}. Quanto maior a nota, mais perto de trocar."""
    s, motivos, nota = ativo["saude"], [], 0
    anos = idade(ativo, hoje)
    if anos is not None and anos >= 3:
        nota += 3 if anos >= 5 else 2 if anos >= 4 else 1
        motivos.append(f"{int(anos)} anos de uso")
    pouca, hd, falha = bool(s.get("memoria_gb") and s["memoria_gb"] < MEMORIA_BOA), bool(s.get("disco_hd")), bool(s.get("disco_falha"))
    if pouca:
        nota += 2
        motivos.append(f"memória de {s['memoria_gb']:g} GB".replace(".", ","))
    if falha:
        nota += 2
        motivos.append("disco com sinal de falha")
    if hd:
        nota += 1
        motivos.append("disco HD, mais lento que SSD")
    if s.get("bateria_pct") and s["bateria_pct"] < RUIM:
        nota += 1
        motivos.append(f"bateria com {s['bateria_pct']}% da capacidade")
    if chamados >= ALGUNS_CHAMADOS:
        nota += 2 if chamados >= MUITOS_CHAMADOS else 1
        motivos.append(f"{chamados} chamados em 12 meses")
    # Conserto caro só pesa comparado com o que a máquina custou.
    parte = gasto / ativo["valor"] if ativo.get("valor") else 0
    if parte >= 0.3:
        nota += 2 if parte >= 0.5 else 1
        motivos.append(f"{estoque.reais(gasto)} em peças e serviços em 12 meses, {round(100 * parte)}% do que custou")
    situacao = AGORA if nota >= 5 else PLANEJAR if nota >= 3 else MANTER
    # Máquina nova com uma peça ruim: sai mais barato trocar a peça.
    pecas = [p for p, sim in (("mais memória", pouca), ("um SSD", hd or falha), ("bateria nova", bool(s.get("bateria_pct") and s["bateria_pct"] < RUIM))) if sim]
    conselho = ""
    if pecas and (anos is None or anos < 5):
        conselho = "Antes de trocar, avalie " + " e ".join([", ".join(pecas[:-1]), pecas[-1]] if len(pecas) > 1 else pecas)
    return {"nota": nota, "situacao": situacao, "motivos": motivos, "conselho": conselho, "idade": anos}


def lista(ativos, hoje=None):
    """[(ativo, avaliação)] dos computadores em uso, os mais urgentes primeiro."""
    chamados, gastos = chamados_por_maquina(), estoque.custos(365, hoje)
    juntos = [(a, avaliar(a, chamados.get(a["id"], 0), hoje, gastos.get(a["id"], 0))) for a in ativos if a["origem"] == "automatico" and not a["baixado"]]
    return sorted(juntos, key=lambda p: (-p[1]["nota"], -(p[1]["idade"] or 0), p[0]["nome"].lower()))
