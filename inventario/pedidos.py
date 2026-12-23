"""Pedir ajuda: deixa o pedido na pasta da equipe, e o Sistema de Chamados transforma em chamado e escreve a resposta.

O formato do arquivo está no README do Sistema de Chamados. O print é gravado antes do .json, para o pedido
nunca ser lido pela metade.
"""

import base64
import binascii
import threading
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from . import config

PASTA = "pedidos"
MEUS = "meus-pedidos.json"
MAXIMO_PRINT = 10_000_000  # bytes
GUARDADOS = 20
IMAGENS = {b"\x89PNG\r\n\x1a\n": "png", b"\xff\xd8\xff": "jpg"}
trava = threading.RLock()  # a tela e o relógio leem ao mesmo tempo
ENVIADO, ABERTO, ATENDENDO, RESOLVIDO = "enviado", "aberto", "em_atendimento", "fechado"


def pasta():
    equipe = config.carregar()["pasta_equipe"]
    if equipe and not Path(equipe).is_dir():
        raise RuntimeError("a pasta da equipe não está acessível. Confira a rede e tente de novo")
    destino = (Path(equipe) if equipe else config.pasta_dados()) / PASTA
    destino.mkdir(exist_ok=True)
    return destino


def _salvos():
    salvo = config.ler_json(config.pasta_dados() / MEUS)
    lista = [p for p in salvo.get("pedidos") or [] if isinstance(p, dict) and isinstance(p.get("id"), str) and p.get("descricao")]
    return salvo, lista


def quem(responsavel="", setor=""):
    """Nome e setor para já vir preenchido: os do último pedido, ou os do ativo."""
    salvo, _ = _salvos()
    return str(salvo.get("nome") or responsavel or ""), str(salvo.get("setor") or setor or "")


def _imagem(texto):
    """(bytes, extensão) do print, reconhecido pelo conteúdo. Sem print, (b'', '')."""
    if not texto:
        return b"", ""
    try:
        dados = base64.b64decode(str(texto).split(",")[-1], validate=True)
    except (binascii.Error, ValueError) as erro:
        raise ValueError("não deu para ler o print") from erro
    tipo = next((t for inicio, t in IMAGENS.items() if dados.startswith(inicio)), None)
    if not tipo:
        raise ValueError("o print precisa ser uma imagem PNG ou JPG")
    if len(dados) > MAXIMO_PRINT:
        raise ValueError("o print passa de 10 MB")
    return dados, tipo


def enviar(dados, identidade, maquina, conta=None):
    """Com a conta de um cliente, o nome é o dela, e o pedido fica ligado a ela em qualquer computador."""
    dono = conta["id"] if conta else ""
    if conta and conta["papel"] == "cliente":
        dados = dict(dados, nome=conta["nome"])
    descricao = str(dados.get("descricao") or "").replace("\r\n", "\n").strip()[:5000]
    nome, setor = (" ".join(str(dados.get(k) or "").split())[:120] for k in ("nome", "setor"))
    if len(descricao) < 3:
        raise ValueError("escreva o que está acontecendo")
    if not nome:
        raise ValueError("escreva o seu nome")
    imagem, tipo = _imagem(dados.get("print"))
    codigo, destino, agora = uuid.uuid4().hex, pasta(), datetime.now().isoformat(timespec="seconds")
    try:
        if imagem:
            provisorio = destino / f"{codigo}.tmp"
            provisorio.write_bytes(imagem)
            provisorio.replace(destino / f"{codigo}.{tipo}")
        config.gravar_json(destino / f"{codigo}.json", {
            "solicitante": nome, "setor": setor, "descricao": descricao, "urgente": bool(dados.get("urgente")),
            "identidade": identidade, "maquina": maquina, "criado_em": agora, "conta": dono})
    except OSError as erro:
        raise RuntimeError("não deu para gravar na pasta da equipe") from erro
    with trava:
        _, lista = _salvos()
        lista.insert(0, {"id": codigo, "descricao": descricao[:200], "enviado": agora, "resposta": {}, "conta": dono})
        config.gravar_json(config.pasta_dados() / MEUS, {"nome": nome, "setor": setor, "pedidos": lista[:GUARDADOS]})
    return {"ok": True}


def _ler_resposta(bruto):
    """Só o que a tela mostra, com tamanho limitado: qualquer um da equipe grava nessa pasta."""
    if not isinstance(bruto, dict) or bruto.get("situacao") not in (ABERTO, ATENDENDO, RESOLVIDO):
        return {}
    return {"situacao": bruto["situacao"], "chamado": bruto["chamado"] if isinstance(bruto.get("chamado"), int) else 0,
            **{k: str(bruto.get(k) or "")[:n] for k, n in (("tecnico", 80), ("solucao", 1000), ("atualizado", 30), ("aguardando", 250))}}


def meus():
    """(pedidos deste computador, os que mudaram desde a última olhada). A última resposta fica guardada aqui."""
    try:
        onde = pasta()
    except (OSError, RuntimeError):
        return _salvos()[1], []  # rede fora do ar: mostra o que já se sabia
    with trava:
        salvo, lista = _salvos()
        mudaram, gravar = [], False
        for p in lista:
            nova = _ler_resposta(config.ler_json(onde / f"{p['id']}.json").get("resposta")) if p["id"].isalnum() else {}
            antes = p["resposta"] if isinstance(p.get("resposta"), dict) else {}
            if nova and nova != antes:
                if nova["situacao"] != antes.get("situacao"):
                    mudaram.append(dict(p, resposta=nova))
                p["resposta"], gravar = nova, True
        if gravar:
            config.gravar_json(config.pasta_dados() / MEUS, dict(salvo, pedidos=lista))
    return lista, mudaram


_lidos = {}  # arquivo: (marca, conteúdo). A lista é olhada a cada poucos segundos, e a pasta costuma estar na rede


def _guardado(arquivo):
    estado = arquivo.stat()
    marca = (estado.st_mtime_ns, estado.st_size)
    if _lidos.get(arquivo, (None,))[0] != marca:
        _lidos[arquivo] = (marca, config.ler_json(arquivo))
    return _lidos[arquivo][1]


def da_conta(conta_id):
    """Os pedidos que esta conta abriu, em qualquer computador, do mais novo para o mais antigo."""
    with trava:
        achados = {p["id"]: p for p in _salvos()[1] if conta_id and p.get("conta") == conta_id}
        try:
            onde = pasta()
            for arquivo in onde.glob("*.json"):
                p = _guardado(arquivo) if len(arquivo.stem) == 32 and arquivo.stem.isalnum() else {}
                antes = achados.get(arquivo.stem, {})
                if not conta_id or (p.get("conta") != conta_id and not antes):
                    continue
                achados[arquivo.stem] = {"id": arquivo.stem, "descricao": str(p.get("descricao") or antes.get("descricao") or "")[:200], "enviado": str(p.get("criado_em") or "")[:30],
                                         "resposta": _ler_resposta(p.get("resposta")), "avaliacao": config.ler_json(onde / f"{arquivo.stem}.avaliacao"), "conta": conta_id}
        except (OSError, RuntimeError):
            pass  # rede fora do ar: mostra os que este computador guardou
    return sorted(achados.values(), key=lambda p: str(p.get("enviado")), reverse=True)


def avaliado(pedido):
    """A avaliação que vale para o fechamento de agora, ou None. A de antes de reabrir não conta."""
    a, r = pedido.get("avaliacao"), pedido.get("resposta") or {}
    return a if isinstance(a, dict) and r.get("situacao") == RESOLVIDO and str(a.get("quando") or "") >= r.get("atualizado", "") else None


def avaliar(codigo, dados, conta_id=None):
    """Diz à equipe se resolveu. O Sistema de Chamados lê este arquivo, guarda a nota e reabre o que não foi resolvido."""
    resolvido, comentario = dados.get("resolvido") is True, str(dados.get("comentario") or "").strip()[:1000]
    try:
        nota = max(0, min(int(dados.get("nota") or 0), 5))
    except (TypeError, ValueError):
        nota = 0
    if resolvido and not nota:
        raise ValueError("escolha uma nota de 1 a 5")
    if not resolvido and len(comentario) < 3:
        raise ValueError("escreva o que ainda está errado")
    with trava:
        salvo, lista = _salvos()
        local = next((p for p in lista if p["id"] == codigo), None)
        pedido = local if conta_id is None else next((p for p in da_conta(conta_id) if p["id"] == codigo), None)
        if not pedido or (pedido.get("resposta") or {}).get("situacao") != RESOLVIDO:
            raise ValueError("esse pedido não está mais fechado")
        antes = avaliado(pedido)
        if antes and (resolvido or not antes.get("resolvido")):  # quem disse que resolveu ainda pode reabrir
            raise ValueError("esse atendimento já foi avaliado" if resolvido else "a equipe já foi avisada para reabrir")
        # O relógio deste computador pode estar atrás do da equipe
        quando = max(datetime.now().isoformat(timespec="seconds"), pedido["resposta"]["atualizado"])
        if antes and quando <= str(antes.get("quando")):  # duas respostas no mesmo segundo: a segunda precisa ser mais nova
            quando = (datetime.fromisoformat(str(antes["quando"])) + timedelta(seconds=1)).isoformat(timespec="seconds")
        try:
            config.gravar_json(pasta() / f"{codigo}.avaliacao", {"resolvido": resolvido, "nota": nota, "comentario": comentario, "quando": quando})
        except OSError as erro:
            raise RuntimeError("não deu para gravar na pasta da equipe") from erro
        if not local:
            return {"ok": True}
        local["avaliacao"] = {"resolvido": resolvido, "nota": nota, "quando": quando}
        config.gravar_json(config.pasta_dados() / MEUS, dict(salvo, pedidos=lista))
    return {"ok": True}


def esperando():
    return any((p.get("resposta") or {}).get("situacao") != RESOLVIDO or (avaliado(p) or {}).get("resolvido") is False for p in _salvos()[1])


def aviso(pedido):
    """(título, texto) do aviso ao lado do relógio quando a resposta muda."""
    r = pedido["resposta"]
    resumo = " ".join(pedido["descricao"].split())[:80]
    if r["situacao"] == RESOLVIDO:
        return "Seu pedido foi resolvido", f"{resumo}\n{r['solucao']}"[:250]
    if r["situacao"] == ATENDENDO:
        return f"{r['tecnico'] or 'A equipe'} está atendendo seu pedido"[:63], resumo
    return "A equipe recebeu seu pedido", f"{resumo}\nChamado {r['chamado']}"
