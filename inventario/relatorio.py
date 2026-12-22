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


def _tabela(linhas):
    if not linhas:
        return "<p>Nada encontrado.</p>"
    cabecalho = "".join(f"<th>{html.escape(str(c))}</th>" for c in linhas[0])
    corpo = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in linha.values()) + "</tr>"
        for linha in linhas
    )
    return f"<table><tr>{cabecalho}</tr>{corpo}</table>"


def gerar_html(inv):
    """Devolve o relatório em HTML como texto."""
    s = inv["sistema"]
    avisos = alertas(inv)
    bloco_alertas = (
        "<ul class='alerta'>" + "".join(f"<li>{html.escape(a)}</li>" for a in avisos) + "</ul>"
        if avisos else "<p class='ok'>Nenhum alerta.</p>"
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Inventário de {html.escape(s['maquina'])}</title>
<style>
  body {{ font-family: Segoe UI, Arial, sans-serif; margin: 2rem; color: #222; }}
  table {{ border-collapse: collapse; margin-bottom: 1.5rem; }}
  th, td {{ border: 1px solid #ccc; padding: 4px 10px; text-align: left; }}
  th {{ background: #f0f0f0; }}
  .alerta {{ color: #b00020; }}
  .ok {{ color: #1b7f3a; }}
</style>
</head>
<body>
<h1>Inventário de {html.escape(s['maquina'])}</h1>
<p>Coletado em {html.escape(inv['coletado_em'])}</p>
<h2>Alertas</h2>
{bloco_alertas}
<h2>Sistema</h2>
{_tabela([s])}
<h2>Hardware</h2>
{_tabela([inv['hardware']])}
<h2>Discos</h2>
{_tabela(inv['discos'])}
<h2>Rede</h2>
{_tabela(inv['rede'])}
<h2>Programas instalados ({len(inv['programas'])})</h2>
{_tabela(inv['programas'])}
</body>
</html>
"""


def salvar_html(inv, caminho):
    Path(caminho).write_text(gerar_html(inv), encoding="utf-8")
