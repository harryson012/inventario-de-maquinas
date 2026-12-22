"""Transforma o inventário em arquivos: JSON, CSV e HTML."""

import csv
import html
import json
from pathlib import Path

# Colunas do CSV: uma linha por máquina, para abrir no Excel e comparar várias.
COLUNAS_CSV = [
    "coletado_em", "maquina", "usuario", "sistema", "versao",
    "processador", "nucleos_logicos", "memoria_total_gb",
    "disco_principal", "disco_livre_gb", "ips", "qtd_programas",
]

LIMITE_DISCO_PCT = 90  # acima disso o disco aparece como alerta


def linha_resumo(inv):
    """Resume um inventário numa linha (dicionário) para o CSV."""
    disco = inv["discos"][0] if inv["discos"] else {}
    return {
        "coletado_em": inv["coletado_em"],
        "maquina": inv["sistema"]["maquina"],
        "usuario": inv["sistema"]["usuario"],
        "sistema": inv["sistema"]["sistema"],
        "versao": inv["sistema"]["versao"],
        "processador": inv["hardware"]["processador"],
        "nucleos_logicos": inv["hardware"]["nucleos_logicos"],
        "memoria_total_gb": inv["hardware"]["memoria_total_gb"],
        "disco_principal": disco.get("unidade", ""),
        "disco_livre_gb": disco.get("livre_gb", ""),
        "ips": " ".join(p["ip"] for p in inv["rede"]),
        "qtd_programas": len(inv["programas"]),
    }


def alertas(inv):
    """Lista de avisos que um técnico de suporte gostaria de ver."""
    avisos = []
    for disco in inv["discos"]:
        if disco["uso_pct"] >= LIMITE_DISCO_PCT:
            avisos.append(f"Disco {disco['unidade']} com {disco['uso_pct']}% de uso")
    if inv["hardware"]["memoria_total_gb"] < 8:
        avisos.append(f"Pouca memória RAM: {inv['hardware']['memoria_total_gb']} GB")
    return avisos


def salvar_json(inv, caminho):
    Path(caminho).write_text(json.dumps(inv, ensure_ascii=False, indent=2), encoding="utf-8")


def salvar_csv(inv, caminho):
    """Acrescenta a máquina no CSV. Se o arquivo não existe, cria com cabeçalho.

    Assim dá para rodar o script em várias máquinas e juntar tudo num arquivo só.
    """
    caminho = Path(caminho)
    novo = not caminho.exists()
    with caminho.open("a", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=COLUNAS_CSV, delimiter=";")
        if novo:
            escritor.writeheader()
        escritor.writerow(linha_resumo(inv))


def _e(valor):
    """Escapa texto para HTML (evita que um nome de programa quebre a página)."""
    return html.escape(str(valor))


def nivel_de_uso(pct):
    """Cor da barra: ok até 75%, atencao até 90%, critico acima."""
    if pct >= LIMITE_DISCO_PCT:
        return "critico"
    if pct >= 75:
        return "atencao"
    return "ok"


def _barra(pct):
    return (f"<div class='barra'><div class='preenchido {nivel_de_uso(pct)}' "
            f"style='width:{min(pct, 100)}%'></div></div>")


def _card(titulo, valor, detalhe=""):
    return (f"<div class='card'><div class='card-titulo'>{_e(titulo)}</div>"
            f"<div class='card-valor'>{_e(valor)}</div>"
            f"<div class='card-detalhe'>{detalhe}</div></div>")


def _cards_resumo(inv):
    s, h = inv["sistema"], inv["hardware"]
    ips = ", ".join(p["ip"] for p in inv["rede"]) or "sem rede"
    return "".join([
        _card("Sistema", f"{s['sistema']} {s['versao']}", f"Build {_e(s['build'])}"),
        _card("Processador", f"{h['nucleos_logicos']} núcleos", _e(h["processador"])),
        _card("Memória RAM", f"{h['memoria_total_gb']} GB",
              f"{h['memoria_em_uso_pct']}% em uso" + _barra(h["memoria_em_uso_pct"])),
        _card("Rede", f"{len(inv['rede'])} placa(s)", _e(ips)),
        _card("Programas", len(inv["programas"]), "instalados"),
    ])


def _discos(inv):
    if not inv["discos"]:
        return "<p class='vazio'>Nenhum disco encontrado.</p>"
    linhas = []
    for d in inv["discos"]:
        linhas.append(
            f"<div class='disco'><div class='disco-topo'><strong>{_e(d['unidade'])}</strong>"
            f"<span>{_e(d['livre_gb'])} GB livres de {_e(d['total_gb'])} GB</span></div>"
            f"{_barra(d['uso_pct'])}<div class='disco-pct {nivel_de_uso(d['uso_pct'])}'>"
            f"{_e(d['uso_pct'])}% usado</div></div>"
        )
    return "".join(linhas)


def _programas(inv):
    if not inv["programas"]:
        return "<p class='vazio'>Lista de programas disponível só no Windows.</p>"
    corpo = "".join(
        f"<tr><td>{_e(p['nome'])}</td><td>{_e(p['versao'])}</td><td>{_e(p['fabricante'])}</td></tr>"
        for p in inv["programas"]
    )
    return ("<input id='busca' type='search' placeholder='Buscar programa...' oninput='filtrar()'>"
            "<table id='programas'><thead><tr><th>Nome</th><th>Versão</th><th>Fabricante</th>"
            f"</tr></thead><tbody>{corpo}</tbody></table>")


ESTILO = """
:root { --fundo:#f4f6fb; --painel:#ffffff; --texto:#1f2937; --suave:#6b7280; --borda:#e5e7eb;
        --azul:#2563eb; --ok:#16a34a; --atencao:#d97706; --critico:#dc2626; }
@media (prefers-color-scheme: dark) {
  :root { --fundo:#0f172a; --painel:#1e293b; --texto:#e5e7eb; --suave:#94a3b8; --borda:#334155; }
}
* { box-sizing: border-box; }
body { margin:0; font-family:"Segoe UI", Roboto, Arial, sans-serif; background:var(--fundo); color:var(--texto); }
header { background:linear-gradient(135deg,#1e3a8a,#2563eb); color:#fff; padding:28px 40px; }
header .rotulo { opacity:.8; font-size:13px; letter-spacing:.08em; text-transform:uppercase; }
header h1 { margin:4px 0 6px; font-size:30px; }
header .meta { opacity:.9; font-size:14px; }
main { padding:24px 40px 40px; max-width:1200px; }
h2 { font-size:18px; margin:28px 0 12px; }
.alertas { border-radius:10px; padding:14px 18px; margin-top:4px; }
.alertas.tem { background:#fee2e2; color:#991b1b; border:1px solid #fecaca; }
.alertas.nenhum { background:#dcfce7; color:#166534; border:1px solid #bbf7d0; }
.alertas ul { margin:6px 0 0 18px; padding:0; }
.cards { display:flex; flex-wrap:wrap; gap:14px; }
.card { background:var(--painel); border:1px solid var(--borda); border-radius:12px; padding:16px 18px;
        flex:1 1 190px; min-width:190px; }
.card-titulo { color:var(--suave); font-size:12px; text-transform:uppercase; letter-spacing:.06em; }
.card-valor { font-size:22px; font-weight:600; margin:6px 0 4px; }
.card-detalhe { color:var(--suave); font-size:13px; }
.barra { background:var(--borda); border-radius:99px; height:8px; margin-top:8px; overflow:hidden; }
.preenchido { height:8px; border-radius:99px; }
.preenchido.ok { background:var(--ok); } .preenchido.atencao { background:var(--atencao); }
.preenchido.critico { background:var(--critico); }
.disco { background:var(--painel); border:1px solid var(--borda); border-radius:12px; padding:14px 18px; margin-bottom:10px; }
.disco-topo { display:flex; justify-content:space-between; font-size:14px; }
.disco-topo span { color:var(--suave); }
.disco-pct { font-size:12px; margin-top:6px; font-weight:600; }
.disco-pct.ok { color:var(--ok); } .disco-pct.atencao { color:var(--atencao); } .disco-pct.critico { color:var(--critico); }
#busca { width:100%; max-width:360px; padding:9px 12px; border:1px solid var(--borda); border-radius:8px;
         background:var(--painel); color:var(--texto); margin-bottom:10px; font-size:14px; }
table { width:100%; border-collapse:collapse; background:var(--painel); border:1px solid var(--borda);
        border-radius:12px; overflow:hidden; font-size:14px; }
th { text-align:left; background:var(--fundo); color:var(--suave); font-weight:600; font-size:12px;
     text-transform:uppercase; letter-spacing:.05em; }
th, td { padding:9px 14px; border-bottom:1px solid var(--borda); }
.vazio { color:var(--suave); }
footer { color:var(--suave); font-size:12px; padding:0 40px 30px; }
@media print { #busca { display:none; } }
"""

SCRIPT_BUSCA = """
function filtrar() {
  var termo = document.getElementById('busca').value.toLowerCase();
  document.querySelectorAll('#programas tbody tr').forEach(function (linha) {
    linha.style.display = linha.textContent.toLowerCase().indexOf(termo) >= 0 ? '' : 'none';
  });
}
"""


def gerar_html(inv):
    """Devolve o relatório em HTML como texto."""
    s = inv["sistema"]
    avisos = alertas(inv)
    if avisos:
        bloco_alertas = ("<div class='alertas tem'><strong>Atenção</strong><ul>"
                         + "".join(f"<li>{_e(a)}</li>" for a in avisos) + "</ul></div>")
    else:
        bloco_alertas = "<div class='alertas nenhum'><strong>Tudo certo:</strong> nenhum alerta nesta máquina.</div>"
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Inventário de {_e(s['maquina'])}</title>
<style>{ESTILO}</style>
</head>
<body>
<header>
  <div class="rotulo">Inventário de Máquinas</div>
  <h1>{_e(s['maquina'])}</h1>
  <div class="meta">Usuário {_e(s['usuario'])} · Ligado desde {_e(s['ligado_desde'])} · Coletado em {_e(inv['coletado_em'])}</div>
</header>
<main>
  {bloco_alertas}
  <h2>Resumo</h2>
  <div class="cards">{_cards_resumo(inv)}</div>
  <h2>Discos</h2>
  {_discos(inv)}
  <h2>Programas instalados ({len(inv['programas'])})</h2>
  {_programas(inv)}
</main>
<footer>Gerado pelo Inventário de Máquinas · github.com/harryson012/inventario-de-maquinas</footer>
<script>{SCRIPT_BUSCA}</script>
</body>
</html>
"""


def salvar_html(inv, caminho):
    Path(caminho).write_text(gerar_html(inv), encoding="utf-8")
