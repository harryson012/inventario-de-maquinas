"""Preferências do programa e a pasta onde ele guarda os dados."""

import json
import os
import sys
import time
from pathlib import Path

from . import loja

NOME = "Inventário de Máquinas"
CORES = {"padrao": "Vermelho e amarelo", "roxo": "Roxo", "azul": "Azul", "verde": "Verde",
         "vermelho": "Vermelho", "laranja": "Laranja", "rosa": "Rosa"}
MODOS = {"": "Igual ao Windows", "claro": "Claro", "escuro": "Escuro"}
PADRAO = {"cor": "padrao", "modo": "", "pasta_equipe": "", "chamados": "", "chamados_auto": "",
          "relogio": "sim", "atualizar_sozinho": "sim"}


def pasta_dados():
    if os.environ.get("INVENTARIO_DADOS"):
        pasta = Path(os.environ["INVENTARIO_DADOS"])
    elif loja.na_loja():
        pasta = loja.pasta_dados()
    elif sys.platform == "win32":
        pasta = Path(os.environ["LOCALAPPDATA"]) / "InventarioDeMaquinas"
    else:
        pasta = Path.home() / ".inventario-de-maquinas"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def gravar_json(caminho, dados):
    """Grava num arquivo provisório e troca, para ninguém ler um arquivo pela metade."""
    caminho = Path(caminho)
    provisorio = caminho.with_name(f"{caminho.name}.{os.getpid()}.tmp")
    provisorio.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    for falta in range(20, -1, -1):
        try:
            return provisorio.replace(caminho)
        except PermissionError:  # no Windows, não dá para trocar um arquivo enquanto outro computador lê
            if not falta:
                provisorio.unlink(missing_ok=True)
                raise
            time.sleep(0.05)


def ler_json(caminho):
    """Conteúdo do arquivo, ou {} se ele não existe ou está estragado."""
    try:
        dados = json.loads(Path(caminho).read_text(encoding="utf-8-sig"))
        return dados if isinstance(dados, dict) else {}
    except (OSError, ValueError):
        return {}


def carregar():
    salvo = ler_json(pasta_dados() / "config.json")
    config = {k: salvo[k] if isinstance(salvo.get(k), str) else v for k, v in PADRAO.items()}
    if config["cor"] == "petroleo":
        config["cor"] = "azul"  # cor que só existiu nas versões 1.8.0 e 1.9.0
    if config["cor"] not in CORES:
        config["cor"] = "padrao"
    if config["modo"] not in MODOS:
        config["modo"] = ""
    return config


def salvar(**mudancas):
    config = carregar()
    config.update({k: v for k, v in mudancas.items() if k in PADRAO})
    gravar_json(pasta_dados() / "config.json", config)
    return carregar()
