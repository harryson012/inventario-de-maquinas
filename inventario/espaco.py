"""O que ocupa espaço no disco deste usuário, e a limpeza dos arquivos temporários.

A limpeza só apaga arquivos da pasta temporária do próprio usuário, parados há mais de uma semana. Atalhos
para outras pastas nunca são seguidos, e o que estiver em uso continua lá.
"""

import ctypes
import os
import stat
import sys
import tempfile
import time
from pathlib import Path

DIAS_PARADO = 7
MAIORES, MINIMO_GRANDE = 10, 100 * 1024 ** 2
NA_NUVEM = 0x400000 | 0x1000  # arquivos do OneDrive que não ocupam lugar aqui
PASTAS = (("Área de Trabalho", "Desktop", "Desktop"), ("Downloads", "{374DE290-123F-4565-9164-39C4925E467B}", "Downloads"), ("Documentos", "Personal", "Documents"),
          ("Imagens", "My Pictures", "Pictures"), ("Vídeos", "My Video", "Videos"), ("Músicas", "My Music", "Music"))


def _pasta_do_windows(chave, padrao):
    """O caminho de verdade: Documentos pode estar no OneDrive ou em outro disco."""
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as k:
                return Path(os.path.expandvars(winreg.QueryValueEx(k, chave)[0]))
        except OSError:
            pass
    return Path.home() / padrao


def _e_atalho(entrada):
    return entrada.is_symlink() or getattr(entrada, "is_junction", lambda: False)()


def _arquivos(raiz):
    """(entrada, informações) de cada arquivo, sem seguir atalhos nem parar no que não dá para ler."""
    pilha = [raiz]
    while pilha:
        try:
            with os.scandir(pilha.pop()) as itens:
                for e in itens:
                    try:
                        if _e_atalho(e):
                            continue
                        if e.is_dir(follow_symlinks=False):
                            pilha.append(e.path)
                        else:
                            yield e, e.stat(follow_symlinks=False)
                    except OSError:
                        continue
        except OSError:
            continue


def pasta_temporaria():
    """A pasta temporária do usuário, ou None se o caminho não parece mesmo uma pasta temporária."""
    pasta = Path(tempfile.gettempdir()).resolve()
    casa = Path.home().resolve()
    if len(pasta.parts) < 2 or pasta == casa or pasta in casa.parents or not any(p.lower() in ("temp", "tmp") or p.lower().startswith("tmp") for p in pasta.parts[1:]):
        return None
    return pasta if pasta.is_dir() else None


def _pode_apagar(caminho, info, raiz, limite):
    primeira = Path(caminho).relative_to(raiz).parts[0]
    return not primeira.startswith(("_MEI", "inventario-")) and max(info.st_mtime, info.st_ctime) < limite


def _limite():
    return time.time() - DIAS_PARADO * 86400


def _temporarios():
    raiz = pasta_temporaria()
    if not raiz:
        return
    limite = _limite()
    for e, info in _arquivos(raiz):
        if _pode_apagar(e.path, info, raiz, limite):
            yield e.path, info


def limpar():
    """Apaga os temporários parados. Devolve {'arquivos', 'bytes', 'ficaram'}."""
    feito, esvaziadas, raiz = {"arquivos": 0, "bytes": 0, "ficaram": 0}, set(), pasta_temporaria()
    for caminho, info in list(_temporarios()):
        try:
            if not info.st_mode & stat.S_IWRITE:
                os.chmod(caminho, stat.S_IWRITE)
            os.unlink(caminho)
            esvaziadas.add(str(Path(caminho).parent))
            feito["arquivos"] += 1
            feito["bytes"] += info.st_size
        except OSError:
            feito["ficaram"] += 1  # em uso por outro programa
    for pasta in sorted(esvaziadas, key=len, reverse=True):
        alvo = Path(pasta)
        while alvo != raiz and raiz in alvo.parents:
            try:
                alvo.rmdir()  # só consegue se estiver vazia
            except OSError:
                break
            alvo = alvo.parent
    return feito


# ---------- lixeira ----------

def _lixeira(so_ver):
    if sys.platform != "win32":
        return 0
    if so_ver:
        class Info(ctypes.Structure):
            _pack_ = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 1
            _fields_ = [("cbSize", ctypes.c_uint32), ("i64Size", ctypes.c_int64), ("i64NumItems", ctypes.c_int64)]
        info = Info(cbSize=ctypes.sizeof(Info))
        return info.i64Size if ctypes.windll.shell32.SHQueryRecycleBinW(None, ctypes.byref(info)) == 0 else 0
    # 7: sem pergunta, sem barra de progresso e sem som. A pergunta é feita na tela do programa.
    return ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 7)


def esvaziar_lixeira():
    antes = _lixeira(True)
    _lixeira(False)
    depois = _lixeira(True)
    if antes and depois >= antes:
        raise RuntimeError("o Windows não esvaziou a lixeira")
    return {"bytes": antes - depois}


# ---------- medir ----------

def medir(avisar=lambda etapa: None):
    """{'pastas': [{nome, bytes}], 'maiores': [{nome, pasta, bytes}], 'temporarios', 'lixeira'}"""
    avisar("Medindo os arquivos temporários")
    temporarios = sum(info.st_size for _, info in _temporarios())
    pastas, grandes, vistos = [], [], set()
    for nome, chave, padrao in PASTAS:
        raiz = _pasta_do_windows(chave, padrao)
        if not raiz.is_dir() or raiz.resolve() in vistos:
            continue
        vistos.add(raiz.resolve())
        avisar(f"Medindo {nome}")
        total = 0
        for e, info in _arquivos(raiz):
            if getattr(info, "st_file_attributes", 0) & NA_NUVEM:
                continue
            total += info.st_size
            if info.st_size >= MINIMO_GRANDE:
                grandes.append({"nome": e.name, "pasta": str(Path(e.path).parent), "bytes": info.st_size})
        pastas.append({"nome": nome, "bytes": total})
    if sys.platform == "win32":
        for nome, variaveis in (("Programas instalados", ("ProgramFiles", "ProgramFiles(x86)")), ("Dados dos programas", ("LOCALAPPDATA", "APPDATA", "ProgramData")), ("Windows", ("SystemRoot",))):
            avisar(f"Medindo {nome}")
            raizes = {Path(os.environ[v]) for v in variaveis if os.environ.get(v)}
            pastas.append({"nome": nome, "bytes": sum(info.st_size for r in raizes for _, info in _arquivos(r) if not getattr(info, "st_file_attributes", 0) & NA_NUVEM)})
    pastas = sorted((p for p in pastas if p["bytes"]), key=lambda p: -p["bytes"])
    return {"pastas": pastas, "maiores": sorted(grandes, key=lambda g: -g["bytes"])[:MAIORES], "temporarios": temporarios, "lixeira": _lixeira(True)}
