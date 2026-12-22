"""Verifica os drivers da máquina (só no Windows).

De onde vem cada resposta:
- desatualizado: o Windows Update tem um driver mais novo para o aparelho;
- problema: o Gerenciador de Dispositivos mostra erro (ou falta o driver);
- antigo: driver de vídeo, rede, som etc. com mais de 3 anos. Não é erro, só
  vale conferir no site do fabricante, porque nem todos publicam no Windows Update.

O programa só avisa: ele não instala nem altera nenhum driver.
"""

import json
import platform
import re
import subprocess
from datetime import date

ANOS_DRIVER_ANTIGO = 3
# Só faz sentido cobrar idade destas classes. Chipset, por exemplo, usa datas antigas de propósito.
CLASSES_COM_IDADE = {"DISPLAY", "NET", "MEDIA", "BLUETOOTH", "HDC", "SCSIADAPTER"}

ORDEM = {"problema": 0, "desatualizado": 1, "antigo": 2, "ok": 3}

# Códigos de erro do Gerenciador de Dispositivos. 22 (desativado pelo usuário)
# e 45 (desconectado) não são defeito, por isso ficam de fora.
IGNORAR_CODIGOS = {0, 22, 45}
PROBLEMAS = {
    1: "Aparelho não configurado corretamente",
    3: "Driver corrompido ou falta de memória",
    10: "O aparelho não conseguiu iniciar",
    14: "Precisa reiniciar o computador",
    18: "Precisa reinstalar o driver",
    19: "Configuração do aparelho danificada no Registro",
    24: "Aparelho ausente, com defeito ou sem todos os drivers",
    28: "Sem driver instalado",
    31: "O Windows não conseguiu carregar o driver",
    37: "O driver falhou ao iniciar",
    39: "Driver corrompido ou ausente",
    43: "O aparelho informou defeito e foi parado pelo Windows",
    52: "Driver sem assinatura digital válida",
}

# Os scripts usam só aspas simples e devolvem JSON em ASCII (acentos viram \uXXXX),
# assim o resultado não depende do idioma nem da codificação do console.
_SAIDA_JSON = r"""
$j = ConvertTo-Json -InputObject $r -Depth 4 -Compress
[regex]::Replace($j, '[^\x00-\x7F]', { param($m) '\u{0:x4}' -f [int][char]$m.Value })
"""

SCRIPT_INSTALADOS = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$drv = @{}
foreach ($d in Get-CimInstance Win32_PnPSignedDriver) { if ($d.DeviceID) { $drv[$d.DeviceID] = $d } }
$lista = foreach ($e in Get-CimInstance Win32_PnPEntity) {
  $d = $drv[[string]$e.DeviceID]
  $data = ''
  if ($d -and $d.DriverDate) { $data = $d.DriverDate.ToUniversalTime().ToString('yyyy-MM-dd') }
  $nome = [string]$e.Name
  if (-not $nome -and $d) { $nome = [string]$d.DeviceName }
  @{
    nome = $nome
    classe = [string]$e.PNPClass
    fabricante = [string]$d.DriverProviderName
    versao = [string]$d.DriverVersion
    data = $data
    codigo = [int]$e.ConfigManagerErrorCode
    ids = ((@($e.HardwareID) + @($e.CompatibleID)) -join '|')
  }
}
$r = @{ itens = @($lista) }
""" + _SAIDA_JSON

SCRIPT_WINDOWS_UPDATE = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$busca = (New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher()
$res = $busca.Search('IsInstalled=0 and IsHidden=0 and Type=''Driver''')
if ($res.ResultCode -ne 2 -and $res.ResultCode -ne 3) { throw ('Windows Update respondeu ' + $res.ResultCode) }
$lista = foreach ($u in $res.Updates) {
  $data = ''
  if ($u.DriverVerDate) { $data = $u.DriverVerDate.ToString('yyyy-MM-dd') }
  @{
    titulo = [string]$u.Title
    modelo = [string]$u.DriverModel
    fabricante = [string]$u.DriverProvider
    classe = [string]$u.DriverClass
    data = $data
    id = [string]$u.DriverHardwareID
  }
}
$r = @{ itens = @($lista) }
""" + _SAIDA_JSON


def _powershell(script, limite_segundos):
    """Roda um script no PowerShell e devolve a lista 'itens' do JSON."""
    processo = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True, stdin=subprocess.DEVNULL, timeout=limite_segundos,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if processo.returncode != 0:
        erro = processo.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(erro.splitlines()[0] if erro else "o PowerShell falhou")
    itens = json.loads(processo.stdout.decode("ascii", "replace"))["itens"]
    return [i for i in itens or [] if i]


def versao_do_titulo(titulo):
    """'Intel - Display - 31.0.101.2111' vira '31.0.101.2111' (ou '' se não tiver)."""
    achados = re.findall(r"\d+(?:\.\d+){2,3}", titulo)
    return achados[-1] if achados else ""


def _data(texto):
    try:
        return date.fromisoformat(texto)
    except (TypeError, ValueError):
        return None


def _e_antigo(item, hoje):
    data = _data(item["data"])
    return (data is not None and data.year >= 2000
            and item["classe"].upper() in CLASSES_COM_IDADE
            and "microsoft" not in item["fabricante"].lower()
            and (hoje - data).days > ANOS_DRIVER_ANTIGO * 365)


def _sem_nome(item):
    """Aparelho sem nome: mostra o código do hardware, que serve para procurar o driver."""
    codigo = item["ids"].split("|")[0]
    return f"Aparelho desconhecido ({codigo})" if codigo else "Aparelho desconhecido"


def classificar(instalados, ofertas, hoje=None):
    """Cruza os drivers instalados com as ofertas do Windows Update."""
    hoje = hoje or date.today()

    # Se houver mais de uma oferta para o mesmo hardware, vale a mais nova.
    por_id = {}
    for oferta in ofertas:
        chave = oferta["id"].lower()
        if chave not in por_id or oferta["data"] > por_id[chave]["data"]:
            por_id[chave] = oferta

    lista, usadas = [], set()
    for item in instalados:
        ids = [i for i in item["ids"].lower().split("|") if i]
        chave = next((i for i in ids if i in por_id), None)
        oferta = por_id.get(chave)
        if oferta:
            usadas.add(chave)
            instalada, nova = _data(item["data"]), _data(oferta["data"])
            if instalada and nova and nova < instalada:
                oferta = None  # a máquina já tem um driver mais novo que o oferecido
        codigo = item["codigo"]
        tem_problema = codigo not in IGNORAR_CODIGOS

        if not (item["versao"] or oferta or tem_problema):
            continue  # item interno do Windows, sem driver próprio

        if tem_problema:
            situacao = "problema"
        elif oferta:
            situacao = "desatualizado"
        elif _e_antigo(item, hoje):
            situacao = "antigo"
        else:
            situacao = "ok"

        lista.append({
            "dispositivo": item["nome"] or (oferta["modelo"] if oferta else "") or _sem_nome(item),
            "classe": item["classe"],
            "fabricante": item["fabricante"],
            "versao": item["versao"],
            "data": item["data"],
            "situacao": situacao,
            "versao_nova": versao_do_titulo(oferta["titulo"]) if oferta else "",
            "data_nova": oferta["data"] if oferta else "",
            "tem_atualizacao": bool(oferta),
            "detalhe": PROBLEMAS.get(codigo, f"Erro {codigo} no Gerenciador de Dispositivos")
                       if tem_problema else "",
        })

    # Ofertas que não casaram com nenhum aparelho da lista também são mostradas.
    for chave, oferta in por_id.items():
        if chave not in usadas:
            lista.append({
                "dispositivo": oferta["modelo"] or oferta["titulo"], "classe": oferta["classe"],
                "fabricante": oferta["fabricante"], "versao": "", "data": "",
                "situacao": "desatualizado", "versao_nova": versao_do_titulo(oferta["titulo"]),
                "data_nova": oferta["data"], "tem_atualizacao": True, "detalhe": "",
            })
    return sorted(lista, key=lambda d: (ORDEM[d["situacao"]], d["dispositivo"].lower()))


def coletar_drivers(consultar_internet=True):
    """Devolve {'verificacao', 'mensagem', 'lista'}.

    'verificacao' diz se deu para consultar o Windows Update: ok, falhou, pulada
    ou indisponivel. Sem isso, o relatório poderia dizer "tudo em dia" sem ter olhado.
    """
    if platform.system() != "Windows":
        return {"verificacao": "indisponivel", "lista": [],
                "mensagem": "A verificação de drivers só funciona no Windows."}
    try:
        instalados = _powershell(SCRIPT_INSTALADOS, 120)
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as erro:
        return {"verificacao": "falhou", "lista": [],
                "mensagem": f"Não foi possível ler os drivers instalados: {_motivo(erro)}"}

    ofertas, verificacao, mensagem = [], "ok", ""
    if not consultar_internet:
        verificacao, mensagem = "pulada", "O Windows Update não foi consultado (opção --sem-internet)."
    else:
        try:
            ofertas = _powershell(SCRIPT_WINDOWS_UPDATE, 300)
        except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as erro:
            verificacao = "falhou"
            mensagem = f"Não foi possível consultar o Windows Update: {_motivo(erro)}"
    return {"verificacao": verificacao, "mensagem": mensagem,
            "lista": classificar(instalados, ofertas)}


def _motivo(erro):
    if isinstance(erro, subprocess.TimeoutExpired):
        return "demorou demais para responder"
    return str(erro)


def contar(drivers):
    """Quantos drivers há em cada situação."""
    total = dict.fromkeys(ORDEM, 0)
    for d in drivers["lista"]:
        total[d["situacao"]] += 1
    # Um aparelho com erro também pode ter atualização esperando.
    total["com_atualizacao"] = sum(d["tem_atualizacao"] for d in drivers["lista"])
    return total
