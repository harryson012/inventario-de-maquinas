"""Termo de entrega ou de devolução de um aparelho, em PDF para assinar. Quem desenha o PDF é o Edge, que já vem no Windows."""

import html
import subprocess
import tempfile
from datetime import date
from pathlib import Path

from .enviar import achar_edge
from .fonte import EM_TEXTO

MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()

ESTILO = """
@font-face { font-family:"Public Sans"; src:url(data:font/woff2;base64,""" + EM_TEXTO + """) format("woff2"); font-weight:100 900; }
@page { size:A4; margin:22mm 20mm; }
body { margin:0; font:11.5pt/1.55 "Public Sans","Segoe UI",sans-serif; color:#17212b; }
h1 { margin:0 0 20pt; font-size:19pt; font-weight:600; } p { margin:0 0 12pt; }
table { width:100%; border-collapse:collapse; margin:6pt 0 18pt; } td { padding:7pt 0; border-block:1px solid #c9d3dc; vertical-align:top; } td:first-child { width:38%; color:#4a5866; } td:last-child { font-weight:600; overflow-wrap:anywhere; }
.assinaturas { display:grid; grid-template-columns:1fr 1fr; gap:30pt; margin-top:70pt; break-inside:avoid; } .assinaturas div { padding-top:6pt; border-top:1px solid #17212b; } .assinaturas span { display:block; color:#4a5866; }
"""


def _e(texto):
    return html.escape(str(texto or ""))


def _por_extenso(iso):
    dia = date.fromisoformat(iso)
    return f"{dia.day} de {MESES[dia.month - 1]} de {dia.year}"


def pagina(ativo, entrega, devolucao=False):
    """HTML do termo. O texto é simples de propósito: a empresa pode ter o seu próprio modelo."""
    aparelho = f"{ativo['fabricante']} {ativo['modelo']}".strip()
    quem = _e(entrega["pessoa"]) + (f", {_e(entrega['setor'])}" if entrega["setor"] else "")
    linhas = [("Aparelho", f"{ativo['tipo']} {aparelho}"), ("Nome", ativo["nome"]), ("Nº de série ou IMEI", ativo["serie"]), ("Patrimônio", ativo["patrimonio"]),
              ("Quantidade", ativo["quantidade"] if ativo["quantidade"] > 1 else ""), ("Entregue em", _por_extenso(entrega["entregue"])),
              ("Devolvido em", _por_extenso(entrega["devolvido"]) if devolucao else ""), ("Acessórios e estado", entrega["obs"]),
              ("Na devolução", entrega["obs_devolucao"] if devolucao else "")]
    tabela = "".join(f"<tr><td>{a}</td><td>{_e(b)}</td></tr>" for a, b in linhas if b)
    if devolucao:
        titulo, texto = "Termo de devolução", f"<p>{quem} devolveu o aparelho abaixo, que estava sob a sua responsabilidade.</p>"
        fim, papeis = "<p>Quem recebeu conferiu o aparelho e as observações acima.</p>", ("Quem devolveu", "Quem recebeu")
    else:
        titulo, texto = "Termo de entrega", f"<p>{quem} recebeu o aparelho abaixo para uso no trabalho.</p>"
        fim = ("<p>Quem recebe se compromete a cuidar do aparelho, a avisar logo a equipe de TI em caso de defeito, perda ou roubo, "
               "e a devolvê-lo quando for pedido ou ao deixar a empresa.</p>")
        papeis = ("Quem recebeu", "Quem entregou")
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{titulo}</title><style>{ESTILO}</style></head><body>
<h1>{titulo}</h1>{texto}<table>{tabela}</table>{fim}
<div class="assinaturas"><div>{_e(entrega['pessoa'])}<span>{papeis[0]}</span></div><div>&nbsp;<span>{papeis[1]}</span></div></div></body></html>"""


def pdf(conteudo):
    """Bytes do PDF."""
    edge = achar_edge()
    if not edge:
        raise RuntimeError("o Microsoft Edge não foi encontrado para gerar o PDF")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as pasta:
        origem, destino = Path(pasta) / "termo.html", Path(pasta) / "termo.pdf"
        origem.write_text(conteudo, encoding="utf-8")
        subprocess.run([str(edge), "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={pasta}/perfil", "--no-pdf-header-footer",
                        f"--print-to-pdf={destino}", origem.as_uri()], capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
        if not destino.is_file():
            raise RuntimeError("o Edge não gerou o PDF")
        return destino.read_bytes()
