"""Saúde e segurança da máquina: discos físicos, antivírus e atualizações do Windows. Só lê, e não precisa de administrador."""

import platform
import re
import subprocess
from datetime import date, datetime

from . import bateria
from .powershell import SAIDA_JSON, rodar

DIAS_SEM_ATUALIZAR = 60  # o Windows publica correções todo mês
VAZIA = {"discos": [], "antivirus": [], "windows": {"ultima": "", "reiniciar": False}, "bateria": None, "lida": False}

# Cada parte falha sozinha: num Windows sem a Central de Segurança, o resto continua valendo.
SCRIPT = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$discos = @(); $av = @(); $datas = @(); $reiniciar = $false
try { $discos = @(Get-CimInstance -Namespace root/Microsoft/Windows/Storage -ClassName MSFT_PhysicalDisk | ForEach-Object {
  @{ nome = [string]$_.FriendlyName; tipo = [int]$_.MediaType; saude = [int]$_.HealthStatus; barramento = [int]$_.BusType } }) } catch {}
$prever = @(); try { $prever = @(Get-CimInstance Win32_DiskDrive | Where-Object { $_.Status -eq 'Pred Fail' } | ForEach-Object { [string]$_.Model }) } catch {}
try { $av = @(Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct | ForEach-Object {
  @{ nome = [string]$_.displayName; estado = [int]$_.productState } }) } catch {}
$def = $null; try { $def = Get-CimInstance -Namespace root/Microsoft/Windows/Defender -ClassName MSFT_MpComputerStatus } catch {}
$defender = @{ existe = [bool]$def; ligado = $false; assinatura = '' }
if ($def) {
  $defender.ligado = [bool]($def.AntivirusEnabled -and $def.RealTimeProtectionEnabled)
  if ($def.AntivirusSignatureLastUpdated) { $defender.assinatura = $def.AntivirusSignatureLastUpdated.ToString('yyyy-MM-dd') }
}
try { $datas = @(Get-CimInstance Win32_QuickFixEngineering | ForEach-Object { [string]$_.InstalledOn }) } catch {}
try {
  $b = (New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher(); $n = [Math]::Min(80, $b.GetTotalHistoryCount())
  if ($n -gt 0) { $datas += @($b.QueryHistory(0, $n) | Where-Object { $_.Operation -eq 1 -and $_.ResultCode -eq 2 -and $_.Title -match 'KB\d+' -and $_.Title -notmatch 'KB2267602|KB4052623|KB890830|KB5007651' } |
    ForEach-Object { $_.Date.ToString('yyyy-MM-dd') }) }
} catch {}
try { $reiniciar = Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired' } catch {}
$r = @{ itens = @(@{ discos = $discos; prever = $prever; antivirus = $av; defender = $defender; datas = $datas; reiniciar = $reiniciar }) }
""" + SAIDA_JSON

TIPOS_DISCO = {3: "HD", 4: "SSD"}
SITUACOES_DISCO = {0: "ok", 1: "atencao", 2: "falha"}
EXTERNOS = {7, 12, 13}  # USB, cartão SD e MMC


def _lista(valor):
    """O PowerShell escreve uma lista de um item só como o próprio item."""
    return valor if isinstance(valor, list) else [valor] if valor else []


def _data(texto):
    """O Windows responde ora 2026-12-10, ora 12/10/2026 (mês primeiro), às vezes com a hora."""
    texto = str(texto or "").strip().split(" ")[0]
    for formato in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            data = datetime.strptime(texto, formato).date()
            return data if date(2010, 1, 1) <= data <= date.today() else None
        except ValueError:
            pass
    return None


def _nome(texto):
    return " ".join(str(texto or "").split())[:80]


def interpretar(bruto):
    prever = {_nome(n).lower() for n in _lista(bruto.get("prever"))}
    discos = []
    for d in _lista(bruto.get("discos")):
        if d.get("barramento") in EXTERNOS:
            continue
        nome = _nome(d.get("nome")) or "Disco"
        situacao = "falha" if nome.lower() in prever else SITUACOES_DISCO.get(d.get("saude"), "")
        discos.append({"nome": nome, "tipo": TIPOS_DISCO.get(d.get("tipo"), ""), "situacao": situacao})

    antivirus, defender = [], bruto.get("defender") or {}
    for a in _lista(bruto.get("antivirus")):
        estado = int(a.get("estado") or 0)
        antivirus.append({"nome": _nome(a.get("nome")), "ligado": (estado >> 12) & 0xF == 1, "em_dia": (estado >> 4) & 0xF == 0, "assinatura": ""})
    if defender.get("existe"):
        do_windows = next((a for a in antivirus if "defender" in a["nome"].lower()), None)
        if do_windows:
            do_windows["assinatura"] = defender.get("assinatura") or ""
        elif defender.get("ligado") or not antivirus:
            antivirus.append({"nome": "Microsoft Defender", "ligado": bool(defender.get("ligado")), "em_dia": True, "assinatura": defender.get("assinatura") or ""})
    antivirus.sort(key=lambda a: not a["ligado"])

    datas = [d for d in map(_data, _lista(bruto.get("datas"))) if d]
    return {"discos": discos, "antivirus": antivirus, "lida": True,
            "windows": {"ultima": max(datas).isoformat() if datas else "", "reiniciar": bool(bruto.get("reiniciar"))}}


def coletar_saude():
    if platform.system() != "Windows":
        return VAZIA
    da_bateria = bateria.coletar()
    try:
        return dict(interpretar(rodar(SCRIPT, 60)[0]), bateria=da_bateria)
    except (OSError, RuntimeError, ValueError, LookupError, TypeError, subprocess.TimeoutExpired):
        return dict(VAZIA, bateria=da_bateria)


def dias_sem_atualizar(saude, hoje=None):
    """Dias desde a última atualização do Windows, ou None se não deu para saber."""
    data = _data(saude["windows"]["ultima"])
    return ((hoje or date.today()) - data).days if data else None


def problemas(saude):
    """[(código, texto do alerta)] que o painel, os ativos e o Sistema de Chamados mostram."""
    lista = [("disco_falha", f"Saúde do disco: {d['nome']} com sinal de falha") for d in saude["discos"] if d["situacao"] in ("falha", "atencao")][:1]
    if saude["antivirus"] and not saude["antivirus"][0]["ligado"]:
        lista.append(("antivirus", "Antivírus desligado"))
    dias = dias_sem_atualizar(saude)
    if dias is not None and dias > DIAS_SEM_ATUALIZAR:
        lista.append(("windows", f"Windows sem atualizar há {dias} dias"))
    return lista
