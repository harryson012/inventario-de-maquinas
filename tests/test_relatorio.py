import csv

from inventario.relatorio import alertas, gerar_html, linha_resumo, salvar_csv

INVENTARIO_FALSO = {
    "coletado_em": "22/12/2026 15:30",
    "sistema": {"maquina": "PC-SUPORTE-01", "usuario": "harry", "sistema": "Windows",
                "versao": "11", "build": "10.0.22631", "ligado_desde": "22/12/2026 08:00"},
    "hardware": {"processador": "Intel Core i5", "nucleos_fisicos": 4, "nucleos_logicos": 8,
                 "memoria_total_gb": 4.0, "memoria_em_uso_pct": 70.0},
    "discos": [{"unidade": "C:\\", "ponto_de_montagem": "C:\\", "sistema_de_arquivos": "NTFS",
                "total_gb": 237.0, "livre_gb": 10.0, "uso_pct": 95.8}],
    "rede": [{"placa": "Ethernet", "ip": "192.168.0.10"}],
    "programas": [{"nome": "Google Chrome", "versao": "131.0", "fabricante": "Google LLC"},
                  {"nome": "<script>", "versao": "1", "fabricante": "teste"}],
}


def test_linha_resumo_pega_os_campos_principais():
    linha = linha_resumo(INVENTARIO_FALSO)
    assert linha["maquina"] == "PC-SUPORTE-01"
    assert linha["disco_livre_gb"] == 10.0
    assert linha["qtd_programas"] == 2


def test_alertas_de_disco_cheio_e_pouca_memoria():
    avisos = alertas(INVENTARIO_FALSO)
    assert any("Disco" in a for a in avisos)
    assert any("memória" in a for a in avisos)


def test_html_escapa_texto_perigoso():
    pagina = gerar_html(INVENTARIO_FALSO)
    assert "PC-SUPORTE-01" in pagina
    assert "<td><script></td>" not in pagina
    assert "<td>&lt;script&gt;</td>" in pagina


def test_cor_da_barra_de_disco():
    from inventario.relatorio import nivel_de_uso
    assert nivel_de_uso(50) == "ok"
    assert nivel_de_uso(80) == "atencao"
    assert nivel_de_uso(95) == "critico"


def test_csv_acrescenta_maquinas_no_mesmo_arquivo(tmp_path):
    arquivo = tmp_path / "inventario.csv"
    salvar_csv(INVENTARIO_FALSO, arquivo)
    salvar_csv(INVENTARIO_FALSO, arquivo)
    with arquivo.open(encoding="utf-8-sig") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    assert len(linhas) == 2
