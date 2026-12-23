"""Funções que leem as informações do computador.

Cada função devolve um dicionário (ou uma lista) simples, fácil de testar
e de transformar em CSV, JSON ou HTML.
"""

import getpass
import platform
import socket
from datetime import datetime

import psutil

from .drivers import coletar_drivers
from .maquina import coletar_maquina
from .saude import coletar_saude

GB = 1024 ** 3


def bytes_para_gb(valor):
    """Converte bytes em gigabytes com 1 casa decimal."""
    return round(valor / GB, 1)


def coletar_sistema():
    """Nome da máquina, usuário e sistema operacional."""
    inicio = datetime.fromtimestamp(psutil.boot_time())
    return {
        "maquina": socket.gethostname(),
        "usuario": getpass.getuser(),
        "sistema": platform.system(),
        "versao": platform.release(),
        "build": platform.version(),
        "ligado_desde": inicio.strftime("%d/%m/%Y %H:%M"),
    }


def coletar_hardware():
    """Processador e memória RAM."""
    memoria = psutil.virtual_memory()
    return {
        "processador": platform.processor() or platform.machine(),
        "nucleos_fisicos": psutil.cpu_count(logical=False),
        "nucleos_logicos": psutil.cpu_count(logical=True),
        "memoria_total_gb": bytes_para_gb(memoria.total),
        "memoria_em_uso_pct": memoria.percent,
    }


def coletar_discos():
    """Uma linha por disco ou partição, com espaço livre."""
    discos = []
    for particao in psutil.disk_partitions(all=False):
        try:
            uso = psutil.disk_usage(particao.mountpoint)
        except (PermissionError, OSError):
            # Leitor de CD vazio, pendrive removido etc.
            continue
        discos.append({
            "unidade": particao.device,
            "ponto_de_montagem": particao.mountpoint,
            "sistema_de_arquivos": particao.fstype,
            "total_gb": bytes_para_gb(uso.total),
            "livre_gb": bytes_para_gb(uso.free),
            "uso_pct": uso.percent,
        })
    return discos


def coletar_rede():
    """Endereços IPv4 de cada placa de rede (ignora o 127.0.0.1)."""
    placas = []
    for nome, enderecos in psutil.net_if_addrs().items():
        for endereco in enderecos:
            if endereco.family == socket.AF_INET and not endereco.address.startswith("127."):
                placas.append({"placa": nome, "ip": endereco.address})
    return placas


def coletar_programas():
    """Programas instalados, lidos do Registro do Windows.

    Em Linux ou macOS devolve uma lista vazia, porque o Registro só existe
    no Windows.
    """
    if platform.system() != "Windows":
        return []

    import winreg  # só existe no Windows

    caminhos = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    programas = {}
    for raiz, caminho in caminhos:
        try:
            chave = winreg.OpenKey(raiz, caminho)
        except OSError:
            continue
        for i in range(winreg.QueryInfoKey(chave)[0]):
            try:
                subchave = winreg.OpenKey(chave, winreg.EnumKey(chave, i))
                nome = winreg.QueryValueEx(subchave, "DisplayName")[0]
            except OSError:
                continue
            versao = _ler_valor(winreg, subchave, "DisplayVersion")
            fabricante = _ler_valor(winreg, subchave, "Publisher")
            programas[nome] = {"nome": nome, "versao": versao, "fabricante": fabricante}
    return sorted(programas.values(), key=lambda p: p["nome"].lower())


def _ler_valor(winreg, chave, nome):
    try:
        return str(winreg.QueryValueEx(chave, nome)[0])
    except OSError:
        return ""


def coletar_basico(avisar=lambda etapa: None):
    """Tudo, menos os drivers. 'avisar' recebe o nome de cada etapa, para a tela de abertura."""
    inv = {"coletado_em": datetime.now().strftime("%d/%m/%Y %H:%M")}
    for parte, etapa, coletar in (
        ("sistema", "Lendo o sistema", coletar_sistema), ("maquina", "Identificando o modelo da máquina", coletar_maquina),
        ("hardware", "Lendo processador e memória", coletar_hardware), ("discos", "Medindo os discos", coletar_discos),
        ("saude", "Conferindo a saúde do disco, o antivírus e as atualizações", coletar_saude), ("rede", "Lendo a rede", coletar_rede), ("programas", "Listando os programas", coletar_programas),
    ):
        avisar(etapa)
        inv[parte] = coletar()
    return inv


def coletar_tudo(consultar_internet=True):
    """Junta tudo num único dicionário."""
    inv = coletar_basico()
    inv["drivers"] = coletar_drivers(inv["maquina"], consultar_internet)
    return inv
