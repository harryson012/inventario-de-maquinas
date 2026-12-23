"""Os chamados da equipe inteira, para o técnico cuidar deles sem sair do Inventário.

O Sistema de Chamados deixa a lista na pasta da equipe, e é ele que faz cada mudança: aqui só se pede.
"""

from . import config, pedidos, recados

PRIORIDADES = {"alta": "Alta", "media": "Média", "baixa": "Baixa"}
SITUACOES = {"aberto": "Aberto", "em_atendimento": "Em atendimento", "fechado": "Fechado"}
TEXTOS = {"titulo": 120, "descricao": 12000, "solicitante": 250, "solucao": 5000, "categoria": 60, "tecnico": 80, "maquina": 160, "aberto_em": 30, "fechado_em": 30, "aguardando": 250}
ESPERA = 15  # segundos


def _limpo(c, de):
    if not isinstance(c, dict) or not isinstance(c.get("id"), int) or c.get("status") not in SITUACOES or c.get("prioridade") not in PRIORIDADES:
        return None
    return {"id": c["id"], "de": de, "status": c["status"], "prioridade": c["prioridade"], **{k: str(c.get(k) or "")[:n] for k, n in TEXTOS.items()}}


def ler():
    """{'lista', 'categorias'}: os que esperam primeiro, do mais urgente ao mais antigo; depois os fechados, do mais novo."""
    lista, categorias, achou = [], [], False
    for arquivo in sorted(pedidos.pasta().glob("chamados-*.json")):
        dados = config.ler_json(arquivo)
        de = str(dados.get("de") or "")[:80]
        if not de or not isinstance(dados.get("lista"), list):
            continue
        achou = True
        lista += filter(None, (_limpo(c, de) for c in dados["lista"]))
        categorias += [str(c)[:60] for c in dados.get("categorias") or [] if c not in categorias]
    fechados = sorted((c for c in lista if c["status"] == "fechado"), key=lambda c: c["fechado_em"], reverse=True)
    abertos = sorted((c for c in lista if c["status"] != "fechado"), key=lambda c: (list(PRIORIDADES).index(c["prioridade"]), c["aberto_em"]))
    return {"lista": abertos + fechados, "categorias": categorias, "achou": achou}


def _achar(dados):
    c = next((c for c in ler()["lista"] if str(c["id"]) == str(dados.get("id")) and c["de"] == dados.get("de")), None)
    if not c:
        raise ValueError("esse chamado não está mais na lista")
    return c


def _pedir(c, acao, por, campos):
    feito = recados.mandar({"tipo": recados.CHAMADO, "para": c["de"], "chamado": c["id"], "acao": acao, "por": por, "campos": campos}, ESPERA)
    if feito is None:
        return {"recado": f"Pedido guardado. Ele será feito quando o Sistema de Chamados do computador {c['de']} abrir."}
    if feito["erro"]:
        raise RuntimeError(feito["erro"])
    return {"ok": True}


def fechar(dados, por):
    c, solucao = _achar(dados), str(dados.get("solucao") or "").replace("\r\n", "\n").strip()[:5000]
    if c["status"] == "fechado":
        raise ValueError("esse chamado já está fechado")
    if len(solucao) < 3:
        raise ValueError("escreva o que foi feito")
    return _pedir(c, "fechar", por, {"solucao": solucao})


def reabrir(dados, por):
    c, motivo = _achar(dados), str(dados.get("motivo") or "").strip()[:1000]
    if c["status"] != "fechado":
        raise ValueError("esse chamado não está fechado")
    return _pedir(c, "reabrir", por, {"motivo": motivo})


def editar(dados, por):
    """Só o que mudou segue, para não desfazer o que outra pessoa mudou enquanto a janela estava aberta."""
    c, novos = _achar(dados), {}
    for k in ("titulo", "descricao", "solicitante", "prioridade", "categoria", *(["solucao"] if c["status"] == "fechado" else [])):
        valor = str(dados.get(k) if dados.get(k) is not None else c[k]).replace("\r\n", "\n").strip()[:TEXTOS.get(k, 20)]
        if valor != c[k].replace("\r\n", "\n").strip():
            novos[k] = valor
    if novos.get("prioridade", "alta") not in PRIORIDADES:
        raise ValueError("escolha a prioridade")
    for k, nome in (("titulo", "o título"), ("descricao", "a descrição"), ("solicitante", "quem pediu"), ("solucao", "a solução")):
        if k in novos and len(novos[k]) < (1 if k == "solicitante" else 3):
            raise ValueError(f"escreva {nome}")
    if not novos:
        return {"recado": "Nada mudou."}
    return _pedir(c, "editar", por, novos)
