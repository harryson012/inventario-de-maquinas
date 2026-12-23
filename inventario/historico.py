"""O que mudou nesta máquina: memória, discos e programas entre uma leitura e outra, e o ritmo em que o disco enche."""

import re
from datetime import date, datetime, timedelta

from . import config

ARQUIVO = "historico.json"
DIAS_GUARDADOS = 120
MAXIMO_MUDANCAS = 200
MINIMO_DIAS = 7       # antes disso o ritmo do disco é só um palpite
PRAZO_AVISO = 60      # só avisa se o disco enche em menos dias que isto


def _gb(valor):
    return f"{valor:g}".replace(".", ",") + " GB"


def _sem_versao(nome):
    """'7-Zip 24.08 (x64)' e '7-Zip 25.01 (x64)' são o mesmo programa atualizado."""
    return " ".join(re.sub(r"\bv?\d+(?:[._]\d+)+\b|\(.*?\)", " ", nome).split()).lower() or nome.lower()


def _foto(inv):
    return {"memoria": inv["hardware"]["memoria_total_gb"], "sistema": f"{inv['sistema']['sistema']} {inv['sistema']['versao']}",
            "fisicos": sorted(d["nome"] for d in (inv.get("saude") or {}).get("discos", [])),
            "programas": sorted({p["nome"] for p in inv["programas"] if not re.match(r"KB\d+", p["nome"])})}


def comparar(antes, agora):
    """Frases curtas com o que mudou de uma leitura para a outra."""
    mudou = []
    if antes.get("memoria") and abs(antes["memoria"] - agora["memoria"]) >= 1:
        verbo = "caiu" if agora["memoria"] < antes["memoria"] else "aumentou"
        mudou.append(f"Memória {verbo} de {_gb(antes['memoria'])} para {_gb(agora['memoria'])}")
    if antes.get("sistema") and antes["sistema"] != agora["sistema"]:
        mudou.append(f"Sistema passou de {antes['sistema']} para {agora['sistema']}")
    if antes.get("fisicos") and agora["fisicos"]:  # lista vazia é leitura que falhou, não disco retirado
        mudou += [f"Disco novo: {n}" for n in agora["fisicos"] if n not in antes["fisicos"]]
        mudou += [f"Disco retirado: {n}" for n in antes["fisicos"] if n not in agora["fisicos"]]
    if antes.get("programas") and agora["programas"]:
        velhos, novos = ({_sem_versao(n): n for n in f["programas"]} for f in (antes, agora))
        mudou += [f"{novos[k]} instalado" for k in novos if k not in velhos]
        mudou += [f"{velhos[k]} removido" for k in velhos if k not in novos]
    return mudou


def anotar(inv, hoje=None):
    """Guarda a leitura e devolve {'mudancas': [...], 'ritmo': {...}} para a tela."""
    hoje, caminho = hoje or date.today(), config.pasta_dados() / ARQUIVO
    salvo = config.ler_json(caminho)
    mudancas = [m for m in salvo.get("mudancas") or [] if isinstance(m, dict) and m.get("texto") and m.get("data")]
    discos = salvo.get("discos") if isinstance(salvo.get("discos"), dict) else {}
    agora = _foto(inv)
    antes = salvo.get("ultima") if isinstance(salvo.get("ultima"), dict) else {}
    mudancas = [{"data": hoje.isoformat(), "texto": t} for t in comparar(antes, agora)] + mudancas
    for parte in ("fisicos", "programas"):  # leitura que falhou não apaga a anterior
        agora[parte] = agora[parte] or antes.get(parte) or []
    discos[hoje.isoformat()] = {d["unidade"]: [round(d["total_gb"] - d["livre_gb"], 1), d["total_gb"]] for d in inv["discos"]}
    limite = (hoje - timedelta(days=DIAS_GUARDADOS)).isoformat()
    discos = {k: v for k, v in sorted(discos.items()) if k >= limite}
    mudancas = mudancas[:MAXIMO_MUDANCAS]
    try:
        config.gravar_json(caminho, {"ultima": agora, "mudancas": mudancas, "discos": discos})
    except OSError:
        pass  # disco cheio: a tela mostra o que já se sabe
    return {"mudancas": mudancas[:30], "ritmo": ritmo(discos, inv["discos"], hoje), "serie": serie(discos, inv["discos"])}


def serie(discos, atuais):
    """{unidade: [[data, % usado]]} das leituras guardadas, para desenhar a curva."""
    resultado = {}
    for d in atuais:
        pontos = []
        for data, leitura in sorted(discos.items()):
            try:
                usado, total = leitura[d["unidade"]]
                pontos.append([data, round(100 * usado / total, 1)])
            except (LookupError, TypeError, ValueError, ZeroDivisionError):
                continue
        if len(pontos) >= 3:
            resultado[d["unidade"]] = pontos
    return resultado


def ritmo(discos, atuais, hoje=None):
    """Por unidade: quanto encheu, em quantos dias, e em quantos fica cheia nesse passo."""
    hoje, resultado = hoje or date.today(), {}
    mes = (hoje - timedelta(days=31)).isoformat()
    for d in atuais:
        leituras = [(k, v[d["unidade"]]) for k, v in discos.items() if k >= mes and isinstance(v, dict) and d["unidade"] in v]
        try:
            inicio, (usado, total) = leituras[0]
            dias = (hoje - datetime.fromisoformat(inicio).date()).days
            encheu = d["total_gb"] - d["livre_gb"] - usado
        except (LookupError, TypeError, ValueError):
            continue
        if dias >= MINIMO_DIAS and abs(total - d["total_gb"]) < 1 and encheu >= 1:
            resultado[d["unidade"]] = {"encheu_gb": round(encheu), "dias": dias, "faltam": int(d["livre_gb"] / (encheu / dias)),
                                       "de_pct": round(100 * usado / total), "para_pct": round(d["uso_pct"])}
    return resultado
