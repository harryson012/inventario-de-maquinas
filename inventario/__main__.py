"""Ponto de entrada: python -m inventario"""

import argparse
import sys
import webbrowser
from pathlib import Path

from .coleta import coletar_tudo
from .relatorio import alertas, salvar_csv, salvar_html, salvar_json


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="inventario",
        description="Coleta dados desta máquina e gera relatórios em JSON, CSV e HTML.",
    )
    parser.add_argument("--saida", default="relatorios",
                        help="pasta onde os relatórios são salvos (padrão: relatorios)")
    parser.add_argument("--formatos", default="json,csv,html",
                        help="formatos separados por vírgula (padrão: json,csv,html)")
    parser.add_argument("--abrir", action="store_true",
                        help="abre o relatório HTML no navegador no final")
    args = parser.parse_args(argv)

    pasta = Path(args.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    formatos = {f.strip().lower() for f in args.formatos.split(",")}

    inv = coletar_tudo()
    nome = inv["sistema"]["maquina"]

    if "json" in formatos:
        salvar_json(inv, pasta / f"{nome}.json")
    if "csv" in formatos:
        salvar_csv(inv, pasta / "inventario.csv")
    if "html" in formatos:
        salvar_html(inv, pasta / f"{nome}.html")

    print(f"Inventário de {nome} salvo em {pasta.resolve()}")
    for aviso in alertas(inv):
        print(f"  Atenção: {aviso}")

    if args.abrir and "html" in formatos:
        webbrowser.open((pasta / f"{nome}.html").resolve().as_uri())
    return 0


def rodar_executavel():
    """Usado pelo .exe: salva ao lado do programa, abre o relatório e espera o Enter.

    Quem dá dois cliques no .exe não vê argumentos, então aqui escolhemos o padrão.
    """
    pasta_do_exe = Path(sys.executable).parent
    argumentos = sys.argv[1:] or ["--saida", str(pasta_do_exe / "relatorios"), "--abrir"]
    codigo = main(argumentos)
    if not sys.argv[1:]:
        input("\nPronto. Aperte Enter para fechar.")
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
