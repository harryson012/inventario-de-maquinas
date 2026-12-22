"""Diferenças da versão da Microsoft Store.

A loja não aceita programa que peça permissão de administrador nem que instale outros programas,
e ela mesma cuida de instalar, atualizar e remover. O mesmo código serve para as duas versões:
aqui se descobre em qual delas o programa está rodando.
"""

import functools
import os
import sys
import tempfile
from pathlib import Path

EXE_SEGUNDO_PLANO = "InventarioSegundoPlano"
RECUSA = "esta opção não existe na versão da Microsoft Store"


@functools.cache
def familia():
    """Nome do pacote instalado pela loja, ou '' na versão comum."""
    if sys.platform != "win32":
        return ""
    import ctypes
    tamanho = ctypes.c_uint32(256)
    texto = ctypes.create_unicode_buffer(256)
    erro = ctypes.windll.kernel32.GetCurrentPackageFamilyName(ctypes.byref(tamanho), texto)
    return texto.value if erro == 0 else ""


def na_loja():
    return bool(familia())


def pasta_dados():
    """Pasta própria do pacote. As outras do AppData o Windows desvia, e o Edge e o Explorador não achariam os arquivos."""
    return Path(os.environ["LOCALAPPDATA"], "Packages", familia(), "LocalState")


def preparar():
    """Arquivos temporários também vão para a pasta do pacote."""
    if na_loja():
        temporaria = pasta_dados() / "temporarios"
        temporaria.mkdir(parents=True, exist_ok=True)
        tempfile.tempdir = str(temporaria)
