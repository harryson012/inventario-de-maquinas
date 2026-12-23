"""Pedir ajuda: deixa o pedido na pasta da equipe, e o Sistema de Chamados transforma em chamado e escreve a resposta.

O formato do arquivo está no README do Sistema de Chamados. O print é gravado antes do .json, para o pedido
nunca ser lido pela metade.
"""

import base64
import binascii
import threading
import uuid
from datetime import datetime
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


def enviar(dados, identidade, maquina):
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
            "identidade": identidade, "maquina": maquina, "criado_em": agora})
    except OSError as erro:
        raise RuntimeError("não deu para gravar na pasta da equipe") from erro
    with trava:
        _, lista = _salvos()
        lista.insert(0, {"id": codigo, "descricao": descricao[:200], "enviado": agora, "resposta": {}})
        config.gravar_json(config.pasta_dados() / MEUS, {"nome": nome, "setor": setor, "pedidos": lista[:GUARDADOS]})
    return {"ok": True}


def _ler_resposta(bruto):
    """Só o que a tela mostra, com tamanho limitado: qualquer um da equipe grava nessa pasta."""
    if not isinstance(bruto, dict) or bruto.get("situacao") not in (ABERTO, ATENDENDO, RESOLVIDO):
        return {}
    return {"situacao": bruto["situacao"], "chamado": bruto["chamado"] if isinstance(bruto.get("chamado"), int) else 0,
            **{k: str(bruto.get(k) or "")[:n] for k, n in (("tecnico", 80), ("solucao", 1000), ("atualizado", 30))}}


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


def esperando():
    return any((p.get("resposta") or {}).get("situacao") != RESOLVIDO for p in _salvos()[1])


def aviso(pedido):
    """(título, texto) do aviso ao lado do relógio quando a resposta muda."""
    r = pedido["resposta"]
    resumo = " ".join(pedido["descricao"].split())[:80]
    if r["situacao"] == RESOLVIDO:
        return "Seu pedido foi resolvido", f"{resumo}\n{r['solucao']}"[:250]
    if r["situacao"] == ATENDENDO:
        return f"{r['tecnico'] or 'A equipe'} está atendendo seu pedido"[:63], resumo
    return "A equipe recebeu seu pedido", f"{resumo}\nChamado {r['chamado']}"
