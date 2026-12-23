"""Quanto a bateria do notebook ainda guarda. Usa o relatório que o próprio Windows faz (powercfg), sem administrador."""

import platform
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree

FRACA, RUIM = 80, 60  # % da capacidade original


def _numero(texto):
    try:
        return max(0, int(float(str(texto).strip())))
    except (ValueError, OverflowError):
        return 0


def interpretar(xml):
    """{'pct', 'ciclos'} da maior bateria do relatório, ou None se ele não tem bateria com os dois números."""
    achadas = []
    for elemento in ElementTree.fromstring(xml).iter():
        if elemento.tag.rsplit("}", 1)[-1] != "Battery":
            continue
        campos = {f.tag.rsplit("}", 1)[-1]: f.text for f in elemento}
        projeto, cheia = _numero(campos.get("DesignCapacity")), _numero(campos.get("FullChargeCapacity"))
        if projeto and cheia:
            achadas.append((projeto, {"pct": min(100, round(100 * cheia / projeto)), "ciclos": _numero(campos.get("CycleCount"))}))
    return max(achadas, key=lambda a: a[0])[1] if achadas else None


def coletar():
    if platform.system() != "Windows":
        return None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as pasta:
        destino = Path(pasta) / "bateria.xml"
        try:
            subprocess.run(["powercfg", "/batteryreport", "/xml", "/output", str(destino)], capture_output=True, stdin=subprocess.DEVNULL, timeout=30,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            return interpretar(destino.read_bytes())
        except (OSError, subprocess.TimeoutExpired, ElementTree.ParseError):
            return None  # computador sem bateria, ou o Windows não respondeu


def texto(b):
    ciclos = f", depois de {b['ciclos']} {'carga completa' if b['ciclos'] == 1 else 'cargas completas'}" if b["ciclos"] else ""
    conselho = ". Planeje a troca" if b["pct"] < RUIM else ""
    return f"guarda {b['pct']}% da capacidade original{ciclos}{conselho}"


def nivel(b):
    return "critico" if b["pct"] < RUIM else "atencao" if b["pct"] < FRACA else "ok"
