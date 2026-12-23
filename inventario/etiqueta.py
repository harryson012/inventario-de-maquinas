"""Etiquetas com QR Code para colar nos aparelhos. O código guarda só texto: abre em qualquer celular, sem internet."""

import html
import io

import segno

POR_FOLHA = 24
ESTILO = """
@page { size:A4; margin:12mm 9mm; }
* { box-sizing:border-box; } body { margin:0; font:8pt/1.35 "Segoe UI",sans-serif; color:#000; }
.folha { display:grid; grid-template-columns:repeat(3,1fr); grid-auto-rows:34mm; } .folha + .folha { break-before:page; }
.etiqueta { display:flex; gap:3mm; align-items:center; padding:2.5mm; border:.2mm dashed #999; overflow:hidden; break-inside:avoid; }
.etiqueta svg { flex:none; width:26mm; height:26mm; } .etiqueta div { min-width:0; } .etiqueta b { display:block; font-size:10pt; line-height:1.2; overflow-wrap:anywhere; }
.etiqueta span { display:block; overflow-wrap:anywhere; }
"""


def _aparelho(a):
    return f"{a['fabricante']} {a['modelo']}".strip()


def texto(a):
    """O que aparece ao apontar o celular. Sem o nome da pessoa, porque a etiqueta fica à vista."""
    linhas = [a["nome"], _aparelho(a), a["serie"] and f"Série: {a['serie']}", a["patrimonio"] and f"Patrimônio: {a['patrimonio']}", f"Inventário: {a['id']}"]
    return "\n".join(l for l in linhas if l)


def _qr(conteudo):
    saida = io.BytesIO()
    segno.make(conteudo, error="m", micro=False).save(saida, kind="svg", xmldecl=False, svgns=True, border=2, omitsize=True)
    return saida.getvalue().decode()


def pagina(ativos):
    """HTML com as etiquetas, 24 por folha A4. A linha tracejada é onde cortar."""
    if not ativos:
        raise ValueError("nenhum aparelho para etiquetar")

    def uma(a):
        titulo = a["nome"] or _aparelho(a)
        linhas = [_aparelho(a) if a["nome"] else "", a["serie"] and f"Série {a['serie']}", a["patrimonio"] and f"Patrimônio {a['patrimonio']}"]
        return f"<div class='etiqueta'>{_qr(texto(a))}<div><b>{html.escape(titulo)}</b>{''.join(f'<span>{html.escape(l)}</span>' for l in linhas if l)}</div></div>"
    folhas = "".join("<div class='folha'>" + "".join(uma(a) for a in ativos[i:i + POR_FOLHA]) + "</div>" for i in range(0, len(ativos), POR_FOLHA))
    return f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>Etiquetas</title><style>{ESTILO}</style></head><body>{folhas}</body></html>"
