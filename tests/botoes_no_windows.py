"""Teste de ponta a ponta no Windows do GitHub (não roda com o pytest).

Usa o .exe de verdade: instala, abre, usa os botões, fecha pela janela, roda em
segundo plano, desinstala e atualiza a partir da última versão publicada.
"""

import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import winreg
from ctypes import WinDLL, wintypes
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from inventario import __version__, atualizar, bandeja, janelas, enviar, fabricantes, instalar, instalar_drivers  # noqa: E402
from tests.smtp_falso import Servidor as Correio  # noqa: E402

TEMP = Path(tempfile.mkdtemp())
AVISO = TEMP / "endereco.txt"
AMBIENTE = dict(os.environ, INVENTARIO_TESTE=str(AVISO))
AMBIENTE.pop("INVENTARIO_DADOS", None)
OPCOES = ["--onefile", "--noconsole", "--icon", str(RAIZ / "docs/icone.ico")]


usuario32 = WinDLL("user32")
usuario32.FindWindowW.restype, usuario32.FindWindowW.argtypes = wintypes.HWND, [wintypes.LPCWSTR, wintypes.LPCWSTR]
usuario32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]


def achar_relogio():
    return usuario32.FindWindowW("InventarioDeMaquinasRelogio", None)


def esperar(teste, segundos, oque):
    fim = time.monotonic() + segundos
    while time.monotonic() < fim:
        try:
            valor = teste()
            if valor:
                return valor
        except (OSError, ValueError):
            pass
        time.sleep(0.5)
    log = Path(os.environ["LOCALAPPDATA"], "InventarioDeMaquinas/erro.log")
    raise SystemExit(f"FALHOU: {oque}\n{log.read_text(encoding='utf-8') if log.exists() else ''}")


def post(url, dados=None):
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(dados or {}).encode()), timeout=90))
    except urllib.error.HTTPError as erro:
        raise SystemExit(f"FALHOU: {url.rsplit('/', 1)[-1]} {erro.read().decode()}") from None


def pagina(url):
    return urllib.request.urlopen(url, timeout=30).read().decode()


def novo_endereco():
    return esperar(lambda: AVISO.is_file() and AVISO.read_text(), 60, "o programa não abriu")


def abrir(exe):
    AVISO.unlink(missing_ok=True)
    return subprocess.Popen([str(exe)], env=AMBIENTE), novo_endereco()


def valor(chave, nome):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, chave) as k:
            return winreg.QueryValueEx(k, nome)[0]
    except OSError:
        return ""


def pasta_do_windows(nome):
    return Path(subprocess.run(["powershell", "-NoProfile", "-Command", f"[Environment]::GetFolderPath('{nome}')"],
                               capture_output=True, text=True).stdout.strip())


def ok(texto):
    print("OK", texto.encode("ascii", "replace").decode(), flush=True)


detalhes = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Item dist/InventarioDeMaquinas.exe).VersionInfo | "
                           "ForEach-Object { $_.CompanyName + ' ' + $_.ProductVersion }"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
assert detalhes == f"harryson012 {__version__}", detalhes
ok("dados do exe: " + detalhes)

# 1. Instalar
p, url = abrir(RAIZ / "dist/InventarioDeMaquinas.exe")
assert "Instalar no computador" in pagina(url)
AVISO.unlink()
post(url + "instalar", {"area": True, "inicio": "fundo"})
url = novo_endereco()
p.wait(timeout=30)
exe = instalar.exe_instalado()
atalhos = [pasta_do_windows(n) / "Inventário de Máquinas.lnk" for n in ("Programs", "Desktop")]
assert exe.is_file() and all(a.is_file() for a in atalhos), atalhos
assert valor(instalar.CHAVE_INICIO, instalar.VALOR) == f'"{exe}" --segundo-plano'
assert valor(instalar.CHAVE_REMOVER, "DisplayName") == "Inventário de Máquinas"
ok("instalou, com atalhos e inicio com o Windows")

# 2. Abertura, relatório e ativos
assert "Crie a sua conta" in pagina(url)  # nada aparece antes do login
esperar(lambda: post(url + "coleta")["fase"] == "pronto", 330, "a coleta não terminou")
html = pagina(url)
assert "id='v-painel'" not in html and "id='v-ativos'" not in html and "form-ajuda" not in html
print(json.dumps(post(url + "coleta")["etapas"]))
def codigo_de(url, dados=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, dados), timeout=60) as r:
            return r.status
    except urllib.error.HTTPError as erro:
        return erro.code


CONTA = {"nome": "Harry", "usuario": "harry", "email": "harry@empresa.com.br", "senha": "teste-do-windows"}
assert codigo_de(url + "pasta", b"{}") == codigo_de(url + "verificar-drivers", b"{}") == codigo_de(url + "ativos.xlsx") == codigo_de(url + "painel.html") == 401
post(url + "criar", dict(CONTA, repetir=CONTA["senha"]))
html = pagina(url)
assert "id='pasta'" in html and "id='v-ativos'" in html and "id='v-ajustes'" in html and socket.gethostname() in html
post(url + "conta-sair")
assert "Entre na sua conta" in pagina(url)
assert codigo_de(url + "ativos.xlsx") == 401 and codigo_de(url + "entrar", b'{"usuario": "harry", "senha": "errada-123"}') == 500
post(url + "entrar", dict(CONTA, lembrar=True))
ok("login antes de tudo: criou a conta, saiu, recusou a senha errada e entrou")
equipe = TEMP / "pasta equipe"
equipe.mkdir()
post(url + "pasta", {"caminho": str(equipe)})
gravados = list((equipe / "ativos").glob("pc-*.json"))
assert len(gravados) == 1
ativo = json.loads(gravados[0].read_text(encoding="utf-8"))
print({k: ativo[k] for k in ("nome", "tipo", "fabricante", "modelo", "serie", "detalhes")})
assert ativo["nome"] == socket.gethostname()
post(url + "ativo", {"tipo": "Celular", "fabricante": "Samsung", "modelo": "Galaxy A15", "quantidade": 4})
assert "5 ativos em uso" in pagina(url)
assert urllib.request.urlopen(url + "ativos.xlsx").read(2) == b"PK"
copia = post(url + "distribuir")["caminho"]
assert Path(copia).stat().st_size == exe.stat().st_size
post(url + "config", {"cor": "verde"})
assert 'data-cor="verde"' in pagina(url)
codigo = gravados[0].stem
post(url + "entregar", {"id": codigo, "pessoa": "Ana", "setor": "RH", "obs": "carregador"})
pdf = urllib.request.urlopen(url + f"termo.pdf?id={codigo}&n=0&tipo=entrega", timeout=90)
conteudo = pdf.read()
assert conteudo[:5] == b"%PDF-" and len(conteudo) > 5000 and "termo-de-entrega" in pdf.headers["Content-Disposition"], len(conteudo)
print("TERMO", len(conteudo), "bytes")
etiquetas = urllib.request.urlopen(url + "etiquetas.pdf", timeout=90).read()
assert etiquetas[:5] == b"%PDF-" and len(etiquetas) > 5000
assert (equipe / "contas.json").is_file()
programas = json.loads(next((equipe / "programas").glob("pc-*.json")).read_text(encoding="utf-8"))["programas"]
print("PROGRAMAS", len(programas), programas[:3])
lista = post(url + "programas-equipe")["lista"]
chave = re.search(r"data-permitir='([^']+)'", lista)[1]
post(url + "programa-permitir", {"chave": chave, "permitido": False})
assert "1 computador tem programa que n" in post(url + "programas-equipe")["lista"] and "deveria estar instalado" in pagina(url + "painel.html")
ok("etiquetas em PDF e programas da equipe, com aviso do nao permitido")

# Estoque, manutenção e licenças
post(url + "peca", {"nome": "SSD 480 GB", "quantidade": 4, "minimo": 3, "custo": "210,50"})
peca = next((equipe / "estoque" / "pecas").glob("*.json")).stem
eu = next((equipe / "ativos").glob("pc-*.json")).stem
post(url + "servico", {"id": eu, "peca": peca, "quantidade": 1, "descricao": "Disco trocado"})
post(url + "licenca", {"nome": "Antivírus", "quantidade": 1, "em_uso": 2, "vence": "2020-01-10", "custo": "600"})
assert post(url + "manutencao", {"id": eu})["total"] == "R$ 210,50"
tela = pagina(url)
assert "1 peça está no mínimo" in tela and "Venceu em 10/01/2020" in tela and "2 em uso, 1 comprada" in tela
compras = json.loads(Path(os.environ["LOCALAPPDATA"], "InventarioDeMaquinas/para-chamados.json").read_text(encoding="utf-8"))["compras"]
assert {c["tipo"] for c in compras} >= {"licenca"}
ok("estoque com baixa na maquina, licencas e lista de compras para o sistema de chamados")

# O que ocupa espaço: só o temporário antigo sai
import ctypes  # noqa: E402
temporaria = Path(tempfile.gettempdir()).resolve()
antigo, recente = temporaria / "inv-antigo/teste.tmp", temporaria / "teste-recente.tmp"
antigo.parent.mkdir()
for a in (antigo, recente):
    a.write_bytes(b"x" * 4096)
alca = ctypes.windll.kernel32.CreateFileW(str(antigo), 0x100, 7, None, 3, 0, None)  # muda a data de criação para 30 dias atrás
quando = ctypes.c_uint64(int((time.time() - 30 * 86400 + 11644473600) * 10_000_000))
assert ctypes.windll.kernel32.SetFileTime(ctypes.c_void_p(alca), ctypes.byref(quando), ctypes.byref(quando), ctypes.byref(quando))
ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(alca))
inicio_medida = time.time()
post(url + "espaco")
medido = esperar(lambda: (e := post(url + "espaco-estado"))["fase"] != "medindo" and e, 1200, "a medição não terminou")
print("ESPACO", round(time.time() - inicio_medida), "s", json.dumps(medido)[:900])
assert medido["fase"] == "fim" and medido["temporarios"] >= 4096 and any(p["nome"] == "Windows" and p["bytes"] > 5e9 for p in medido["pastas"])
print("LIMPEZA", post(url + "limpar"))
assert not antigo.exists() and not antigo.parent.exists() and recente.exists() and Path(sys.executable).exists()
print("LIXEIRA", post(url + "lixeira"))
post(url + "coleta")  # o programa continua de pé depois de limpar a pasta temporária
ok("mediu o disco, apagou so o temporario antigo e esvaziou a lixeira")
ok("aba Ativos, pasta da equipe, entrega com termo em PDF, planilha e cor")

# Uma cliente cria a conta, abre um chamado e não alcança o resto; a senha dela volta por e-mail; e o administrador exclui a conta
caixa = Correio()
post(url + "correio", caixa.dados())
guardado = json.loads(Path(os.environ["LOCALAPPDATA"], "InventarioDeMaquinas/correio.json").read_text(encoding="utf-8"))["senha"]
assert guardado.startswith("windows:") and "senha-do-email" not in guardado and caixa.caixa[-1][0] == ["harry@empresa.com.br"]
ANA = {"nome": "Ana Lima", "email": "ana@empresa.com.br", "setor": "RH", "senha": "senha-da-ana-1", "repetir": "senha-da-ana-1"}
janela = urllib.request.urlopen(url + "vivo")  # como uma janela aberta: sem ela, quem não marcou continuar conectado sai sozinho
post(url + "cadastrar", ANA)
html = pagina(url)
assert "Seus chamados" in html and "id='v-ativos'" not in html and codigo_de(url + "ativos.xlsx") == 401 and codigo_de(url + "lixeira", b"{}") == codigo_de(url + "conta-excluir", b"{}") == 403
post(url + "pedir", {"descricao": "Chamado da Ana"})
assert "Chamado da Ana" in post(url + "pedidos")["lista"]
post(url + "conta-sair")
post(url + "esqueci", {"usuario": ANA["email"]})
assert caixa.caixa[-1][0] == [ANA["email"]]
post(url + "redefinir", {"usuario": ANA["email"], "codigo": caixa.codigo(), "senha": "senha-da-ana-2"})
assert "Seus chamados" in pagina(url)
post(url + "entrar", dict(CONTA, lembrar=True))
janela.close()
dela = next(c["id"] for c in json.loads((equipe / "clientes.json").read_text(encoding="utf-8"))["contas"])
post(url + "conta-excluir", {"id": dela})
assert codigo_de(url + "entrar", json.dumps({"usuario": ANA["email"], "senha": "senha-da-ana-2"}).encode()) == 500
for sobra in (equipe / "pedidos").glob("*"):
    sobra.unlink()
ok("cliente criou a conta, abriu chamado e trocou a senha pelo e-mail; o administrador excluiu a conta")

# Saúde, histórico e pedido de ajuda, com o Windows respondendo de verdade
inv = json.loads(next((Path(os.environ["LOCALAPPDATA"], "InventarioDeMaquinas/relatorios")).glob("*.json")).read_text(encoding="utf-8"))
print("SAUDE", json.dumps(inv["saude"]))
r = subprocess.run(["powercfg", "/batteryreport", "/xml", "/output", str(TEMP / "b.xml")], capture_output=True)
print("BATERIA", r.returncode, (TEMP / "b.xml").read_bytes()[:1500] if (TEMP / "b.xml").exists() else r.stdout[:200] + r.stderr[:200])
assert inv["saude"]["lida"] and inv["saude"]["windows"]["ultima"], "não leu a saúde da máquina"
assert Path(os.environ["LOCALAPPDATA"], "InventarioDeMaquinas/historico.json").is_file()
post(url + "pedir", {"descricao": "Teste do pedido de ajuda", "nome": "Ana", "setor": "RH", "urgente": True})
pedido, = (equipe / "pedidos").glob("*.json")
post(url + "pedidos")
conteudo = json.loads(pedido.read_text(encoding="utf-8"))
pedido.write_text(json.dumps(dict(conteudo, resposta={"chamado": 9, "situacao": "em_atendimento", "tecnico": "Harry", "solucao": "", "atualizado": ""})), encoding="utf-8")
esperar(lambda: post(url + "coleta")["aviso"] == "Harry está atendendo seu pedido", 50, "não avisou que o pedido está sendo atendido")
assert "Harry est" in post(url + "pedidos")["lista"]
pedido.write_text(json.dumps(dict(conteudo, resposta={"chamado": 9, "situacao": "fechado", "tecnico": "Harry", "solucao": "Feito", "atualizado": "2026-01-01T10:00:00"})), encoding="utf-8")
assert "data-avaliar" in post(url + "pedidos")["lista"]
post(url + "avaliar", {"id": pedido.stem, "resolvido": True, "nota": 5})
assert json.loads(pedido.with_suffix(".avaliacao").read_text(encoding="utf-8"))["nota"] == 5
# O programa roda sem administrador: a mesma leitura com os direitos de um usuário comum
simples = TEMP / "simples.py"
simples.write_text(f"import sys, json; sys.path.insert(0, {str(RAIZ)!r}); import ctypes; from inventario import saude\n"
                   f"open({str(TEMP / 'simples.json')!r}, 'w').write(json.dumps([bool(ctypes.windll.shell32.IsUserAnAdmin()), saude.coletar_saude()]))", encoding="utf-8")
r = subprocess.run(f'runas /trustlevel:0x20000 "{sys.executable} {simples}"', capture_output=True, text=True, stdin=subprocess.DEVNULL)
print("SAUDE runas", r.returncode, (r.stdout + r.stderr).encode("ascii", "replace").decode()[:200].replace("\n", " "))
for _ in range(60):
    time.sleep(1)
    if (TEMP / "simples.json").exists():
        break
time.sleep(1)
print("SAUDE sem administrador", (TEMP / "simples.json").read_text() if (TEMP / "simples.json").exists() else "nao rodou")
ok("saude da maquina, historico e pedido de ajuda com a resposta")

# 3. Print e área de transferência
post(url + "print", {"vista": "drivers"})
png = urllib.request.urlopen(url + "print.png").read()
assert png[:8] == b"\x89PNG\r\n\x1a\n" and len(png) > 20000, len(png)
(TEMP / "p.png").write_bytes(png)
enviar.copiar_imagem(TEMP / "p.png")
tem = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command",
                      "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Clipboard]::ContainsImage()"],
                     capture_output=True, text=True).stdout.strip()
assert tem == "True", tem
ok("print")

# 4. Abrir de novo mostra a janela do que já está aberto; fechar a janela fecha o programa
segundo = subprocess.run([str(exe)], env=AMBIENTE, timeout=60)
assert segundo.returncode == 0
time.sleep(12)
post(url + "coleta")  # continua aberto por causa da janela
subprocess.run(["taskkill", "/f", "/im", "msedge.exe"], capture_output=True)


def fechou():
    return "InventarioDeMaquinas.exe" not in subprocess.run(
        ["tasklist", "/fi", "imagename eq InventarioDeMaquinas.exe"], capture_output=True, text=True).stdout


esperar(lambda: post(url + "coleta")["aviso"] == "O Inventário de Máquinas ainda está aberto", 12, "não avisou que continua aberto")
time.sleep(12)
relogio = achar_relogio()
assert not fechou() and relogio, "deveria continuar ao lado do relógio"
AVISO.unlink(missing_ok=True)
usuario32.PostMessageW(relogio, bandeja.AVISO, 0, bandeja.CLIQUE)  # clique no ícone
esperar(lambda: len(janelas.abertas()) == 1, 40, "o clique no ícone não abriu a janela")
usuario32.PostMessageW(relogio, bandeja.AVISO, 0, bandeja.CLIQUE)
time.sleep(4)
assert len(janelas.abertas()) == 1, "o segundo clique deveria só trazer a mesma janela"
post(url + "config", {"relogio": "nao"})
esperar(lambda: not achar_relogio(), 10, "o ícone continuou depois de desligar a opção")
subprocess.run(["taskkill", "/f", "/im", "msedge.exe"], capture_output=True)
esperar(fechou, 40, "o programa continuou aberto depois de fechar a janela")
ok("fica ao lado do relogio, abre pelo icone, e fecha com a janela se a opcao estiver desligada")

# Atualização: a versão nova fecha a janela que a anterior deixou aberta
comum = {k: v for k, v in AMBIENTE.items() if k != "INVENTARIO_TESTE"}
antiga = subprocess.Popen([str(exe)], env=comum)
esperar(lambda: len(janelas.abertas()) == 1, 60, "a janela não abriu")
subprocess.run(["taskkill", "/f", "/im", "InventarioDeMaquinas.exe"], capture_output=True)  # sem levar o Edge junto
antiga.wait(timeout=30)
time.sleep(2)
assert len(janelas.abertas()) == 1, "a janela deveria continuar aberta até a versão nova fechar"
AVISO.unlink(missing_ok=True)
nova = subprocess.Popen([str(exe)], env=dict(AMBIENTE, INVENTARIO_ATUALIZADO_DE="1.0.0"))
url = novo_endereco()
esperar(lambda: not janelas.abertas(), 20, "a janela antiga continuou aberta")
post(url + "sair")
nova.wait(timeout=30)
ok("a versao nova fecha a janela da anterior")

# 5. Segundo plano: atualiza o ativo sem abrir nada
antes = gravados[0].read_text(encoding="utf-8")
time.sleep(1)
assert subprocess.run([str(exe), "--segundo-plano"], env=AMBIENTE, timeout=200).returncode == 0
assert gravados[0].read_text(encoding="utf-8") != antes
ok("segundo plano com o relogio desligado: atualiza e fecha")
ajustes = Path(os.environ["LOCALAPPDATA"], "InventarioDeMaquinas/config.json")
ajustes.write_text(json.dumps(dict(json.loads(ajustes.read_text(encoding="utf-8")), relogio="sim")), encoding="utf-8")
antes = gravados[0].read_text(encoding="utf-8")
AVISO.unlink(missing_ok=True)
residente = subprocess.Popen([str(exe), "--segundo-plano"], env=AMBIENTE)
url = novo_endereco()
esperar(lambda: gravados[0].read_text(encoding="utf-8") != antes, 120, "não atualizou o ativo ao iniciar com o Windows")
assert achar_relogio() and not janelas.abertas()
lista = json.loads((ajustes.parent / "para-chamados.json").read_text(encoding="utf-8"))["maquinas"]
print([(m["nome"], m["automatica"], m["alertas"]) for m in lista])
assert any(m["nome"] == socket.gethostname() and m["automatica"] for m in lista)
assert "Montando o invent" in pagina(url)  # a leitura completa começa quando a janela abre
esperar(lambda: post(url + "coleta")["fase"] == "pronto", 330, "a coleta não terminou")
assert codigo_de(url + "ativos.xlsx") == 200  # "continuar conectado" vale depois de reabrir
ok("inicia com o Windows ao lado do relogio e deixa a lista para o sistema de chamados")

# 6. Drivers: a cópia com permissão de administrador é aberta e devolve o resultado
dados = Path(os.environ["LOCALAPPDATA"], "InventarioDeMaquinas")
estado = dados / instalar_drivers.ARQUIVO
estado.unlink(missing_ok=True)
subprocess.run([str(exe), instalar_drivers.ARGUMENTO, str(estado), "00000000-0000-0000-0000-000000000000"],
               env=AMBIENTE, timeout=400, check=True)
print(json.loads(estado.read_text(encoding="utf-8")))
assert "não oferece mais" in json.loads(estado.read_text(encoding="utf-8"))["erro"]
codigo = "import sys; sys.frozen = True; sys.executable = sys.argv[1]; from inventario import instalar_drivers as i; print(i.pedir(sys.argv[2:]))"
r = subprocess.run([sys.executable, "-c", codigo, str(exe), "00000000-0000-0000-0000-000000000000"], cwd=RAIZ,
                   env=AMBIENTE, timeout=400, capture_output=True)
print(r.stdout.decode("cp1252", "replace")[:300], r.stderr.decode("cp1252", "replace")[-600:])
assert r.returncode == 0
ok("instalador de drivers com permissao de administrador")

# Baixar e instalar de verdade: aqui não há driver pendente, então usa uma atualização comum pequena, pelo mesmo código
busca = ("$s = (New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher(); "
         "$s.Search('IsInstalled=0 and IsHidden=0 and Type=''Software''').Updates | Sort-Object MaxDownloadSize | "
         "ForEach-Object { $_.Identity.UpdateID + ' ' + $_.MaxDownloadSize + ' ' + $_.Title }")
lista = subprocess.run(["powershell", "-NoProfile", "-Command", busca], capture_output=True, text=True, timeout=400).stdout.strip().splitlines()
print("pendentes:", [t[:110].encode("ascii", "replace").decode() for t in lista])
leve = next((t for t in lista if "Defender" in t or "Security Intelligence" in t), None)
if leve:
    fim = instalar_drivers.executar([leve.split()[0]], lambda e: None, "IsInstalled=0 and IsHidden=0 and Type='Software'")
    print("INSTALACAO REAL:", json.dumps(fim))

# Ferramentas e links dos fabricantes
winget = fabricantes.achar_winget()
print("winget:", bool(winget))
for nome, f in fabricantes.FERRAMENTAS.items():
    if winget and f.get("pacote"):
        r = subprocess.run([winget, "show", "--id", f["pacote"], "--exact", "--source", "winget", "--accept-source-agreements"], capture_output=True)
        print("PACOTE", nome, f["pacote"], r.returncode)
    try:
        pedido = urllib.request.Request(f["site"], headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/140 Safari/537.36", "Accept": "text/html"})
        with urllib.request.urlopen(pedido, timeout=25) as resposta:
            print("LINK", nome, resposta.status, resposta.url)
    except Exception as erro:
        print("LINK", nome, "ERRO", str(erro)[:80], f["site"])
if winget:
    try:
        print("FERRAMENTA:", repr(fabricantes.instalar_ferramenta("intel")), fabricantes.abrir_ferramenta("intel"))
    except Exception as erro:
        print("FERRAMENTA ERRO:", str(erro).encode("ascii", "replace").decode())

# 7. Desinstalar, com o programa ainda aberto ao lado do relógio
assert residente.poll() is None and achar_relogio()
subprocess.run([str(exe), "--desinstalar", "--sem-perguntar"], env=AMBIENTE, timeout=60, check=True)
residente.wait(timeout=30)
esperar(lambda: not exe.exists(), 40, "o programa não foi apagado")
assert not any(a.exists() for a in atalhos)
assert not valor(instalar.CHAVE_INICIO, instalar.VALOR) and not valor(instalar.CHAVE_REMOVER, "DisplayName")
assert gravados[0].is_file()
ok("desinstalou sem apagar os ativos")

# 8. Atualizar: uma cópia marcada como 0.0.1 vira a última versão publicada
init = RAIZ / "inventario/__init__.py"
original = init.read_text(encoding="utf-8")
try:
    init.write_text(re.sub(r'__version__ = "[^"]+"', '__version__ = "0.0.1"', original), encoding="utf-8")
    subprocess.run(["pyinstaller", *OPCOES, "--name", "Velho", "--distpath", str(TEMP / "velho"),
                    str(RAIZ / "executavel.py")], check=True, capture_output=True, cwd=RAIZ)
finally:
    init.write_text(original, encoding="utf-8")
alvo = TEMP / "teste atualização" / "InventarioDeMaquinas.exe"
alvo.parent.mkdir()
shutil.copy(TEMP / "velho/Velho.exe", alvo)
ultima = atualizar.procurar()
p, url = abrir(alvo)
post(url + "atualizar")
estado = esperar(lambda: (e := post(url + "progresso"))["fase"] != "baixando" and e, 120, "a atualização não terminou")
assert estado["fase"] == "pronto" and estado["mensagem"] == ultima["versao"], estado
assert hashlib.sha256(alvo.read_bytes()).hexdigest() == ultima["sha256"]
p.wait(timeout=30)
esperar(lambda: not fechou(), 60, "a versão nova não abriu")
subprocess.run(["taskkill", "/f", "/im", "InventarioDeMaquinas.exe"], capture_output=True)
ok(f"atualizou da 0.0.1 para a {ultima['versao']} e reabriu")
