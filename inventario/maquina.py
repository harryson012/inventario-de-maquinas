"""Identifica o computador: fabricante, modelo, número de série e se é desktop, notebook etc."""

import platform
import re
import subprocess
from pathlib import Path

from .powershell import SAIDA_JSON, rodar

TIPOS = ["Desktop", "Notebook", "Tablet", "Celular", "Servidor", "Máquina virtual", "Outro"]

# Textos que os fabricantes deixam no lugar do valor de verdade.
GENERICOS = {
    "", "to be filled by o.e.m.", "to be filled by oem", "system product name", "system manufacturer",
    "system version", "system serial number", "default string", "not applicable", "not specified", "not available",
    "none", "n/a", "na", "o.e.m.", "oem", "all series", "unknown", "invalid", "empty", "x.x", "chassis serial number",
    "0", "00", "0123456789", "123456789", "1234567890", "type1productconfigid", "ffffffff-ffff-ffff-ffff-ffffffffffff",
    "03000200-0400-0500-0006-000700080009",
}

FABRICANTES = {
    "dell": "Dell", "hewlett": "HP", "hp": "HP", "lenovo": "Lenovo", "asustek": "ASUS", "asus": "ASUS",
    "micro-star": "MSI", "msi": "MSI", "gigabyte": "Gigabyte", "samsung": "Samsung", "acer": "Acer",
    "apple": "Apple", "microsoft": "Microsoft", "positivo": "Positivo", "motorola": "Motorola", "xiaomi": "Xiaomi",
    "lg": "LG", "vaio": "VAIO", "asrock": "ASRock", "intel": "Intel", "multilaser": "Multilaser", "multi": "Multilaser",
}

SCRIPT = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$b = Get-CimInstance Win32_BIOS; $p = Get-CimInstance Win32_BaseBoard | Select-Object -First 1
$c = Get-CimInstance Win32_ComputerSystem; $s = Get-CimInstance Win32_ComputerSystemProduct | Select-Object -First 1
$e = Get-CimInstance Win32_SystemEnclosure | Select-Object -First 1
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$data = ''; if ($b.ReleaseDate) { $data = $b.ReleaseDate.ToUniversalTime().ToString('yyyy-MM-dd') }
$chassi = 0; if ($e.ChassisTypes) { $chassi = [int]@($e.ChassisTypes)[0] }
$r = @{ itens = @(@{
  bios_versao = [string]$b.SMBIOSBIOSVersion; bios_data = $data; bios_fabricante = [string]$b.Manufacturer
  placa_fabricante = [string]$p.Manufacturer; placa_modelo = [string]$p.Product
  fabricante = [string]$c.Manufacturer; modelo = [string]$c.Model; nome_comercial = [string]$s.Version
  serie = [string]$b.SerialNumber; uuid = [string]$s.UUID; chassi = $chassi; tipo_sistema = [int]$c.PCSystemType
  processador = [string]$cpu.Name
}) }
""" + SAIDA_JSON


def util(texto):
    """O texto limpo, ou '' se for só um preenchimento de fábrica."""
    limpo = " ".join(str(texto or "").split())
    if limpo.lower() in GENERICOS or (len(limpo) >= 4 and len(set(limpo.lower()) - set(" -.")) <= 1):
        return ""
    return limpo


def nome_fabricante(texto):
    """'Dell Inc.' vira 'Dell' e 'Hewlett-Packard' vira 'HP', para não separar modelos iguais."""
    limpo = util(texto)
    primeira = re.split(r"[\s,.]", limpo.lower(), maxsplit=1)[0]
    for chave, nome in FABRICANTES.items():
        if primeira == chave or (len(chave) > 4 and limpo.lower().startswith(chave)):
            return nome
    return limpo


def tipo_do_computador(chassi, tipo_sistema, fabricante, modelo):
    texto = f"{fabricante} {modelo}".lower()
    if any(v in texto for v in ("virtual machine", "vmware", "virtualbox", "kvm", "qemu", "hvm domu", "parallels")):
        return "Máquina virtual"
    if chassi == 30:
        return "Tablet"
    if chassi in (8, 9, 10, 14, 31, 32):
        return "Notebook"
    if chassi in (17, 23, 28) or tipo_sistema in (4, 5, 7):
        return "Servidor"
    return "Notebook" if tipo_sistema == 2 else "Desktop"


def interpretar(bruto):
    """Transforma a resposta do Windows no que interessa para o inventário."""
    fabricante, modelo = nome_fabricante(bruto.get("fabricante")), util(bruto.get("modelo"))
    placa = " ".join(p for p in (nome_fabricante(bruto.get("placa_fabricante")), util(bruto.get("placa_modelo"))) if p)
    tipo = tipo_do_computador(bruto.get("chassi") or 0, bruto.get("tipo_sistema") or 0, fabricante, modelo)
    if fabricante == "Lenovo" and util(bruto.get("nome_comercial")):
        modelo = f"{util(bruto['nome_comercial'])} ({modelo})" if modelo else util(bruto["nome_comercial"])
    if not modelo:  # computador montado: o que identifica é a placa-mãe
        fabricante, modelo = "Montado", f"Placa {placa}" if placa else "Modelo não identificado"
    return {
        "tipo": tipo, "fabricante": fabricante or "Não identificado", "modelo": modelo,
        "serie": util(bruto.get("serie")), "uuid": util(bruto.get("uuid")), "placa": placa,
        "processador": util(bruto.get("processador")),
        "bios": {"versao": bruto.get("bios_versao") or "", "data": bruto.get("bios_data") or "",
                 "fabricante": bruto.get("bios_fabricante") or ""},
    }


def coletar_maquina():
    if platform.system() == "Windows":
        try:
            return interpretar(rodar(SCRIPT, 60)[0])
        except (OSError, RuntimeError, ValueError, LookupError, subprocess.TimeoutExpired):
            return interpretar({})

    def dmi(nome):
        try:
            return Path("/sys/class/dmi/id", nome).read_text().strip()
        except (OSError, UnicodeDecodeError):
            return ""
    chassi = dmi("chassis_type")
    return interpretar({
        "fabricante": dmi("sys_vendor"), "modelo": dmi("product_name"), "serie": dmi("product_serial"),
        "placa_fabricante": dmi("board_vendor"), "placa_modelo": dmi("board_name"),
        "chassi": int(chassi) if chassi.isdigit() else 0,
    })
