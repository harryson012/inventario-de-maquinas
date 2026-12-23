import csv

from inventario.relatorio import alertas, gerar_html, linha_resumo, salvar_csv

INVENTARIO_FALSO = {
    "coletado_em": "22/12/2026 15:30",
    "sistema": {"maquina": "PC-SUPORTE-01", "usuario": "harry", "sistema": "Windows",
                "versao": "11", "build": "10.0.22631", "ligado_desde": "22/12/2026 08:00"},
    "hardware": {"processador": "Intel Core i5", "nucleos_fisicos": 4, "nucleos_logicos": 8,
                 "memoria_total_gb": 4.0, "memoria_em_uso_pct": 70.0},
    "maquina": {"tipo": "Desktop", "fabricante": "Dell", "modelo": "OptiPlex 3080", "serie": "ABC1234", "uuid": "u-1",
                "placa": "Dell 0KP0FT", "processador": "Intel Core i5-10400", "bios": {"versao": "2.4.0", "data": "", "fabricante": "Dell"}},
    "discos": [{"unidade": "C:\\", "ponto_de_montagem": "C:\\", "sistema_de_arquivos": "NTFS",
                "total_gb": 237.0, "livre_gb": 10.0, "uso_pct": 95.8}],
    "rede": [{"placa": "Ethernet", "ip": "192.168.0.10"}],
    "programas": [{"nome": "Google Chrome", "versao": "131.0", "fabricante": "Google LLC"},
                  {"nome": "<script>", "versao": "1", "fabricante": "teste"}],
    "drivers": {"verificacao": "ok", "mensagem": "", "lista": [
        {"dispositivo": "Intel UHD Graphics 630", "classe": "Display", "fabricante": "Intel Corporation",
         "versao": "27.20.100.9466", "data": "2021-04-20", "situacao": "desatualizado",
         "versao_nova": "31.0.101.2111", "data_nova": "2022-07-18", "tem_atualizacao": True, "detalhe": ""}]},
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


def test_driver_desatualizado_aparece_no_alerta_no_html_e_no_csv():
    assert "Driver desatualizado: Intel UHD Graphics 630" in alertas(INVENTARIO_FALSO)
    pagina = gerar_html(INVENTARIO_FALSO)
    assert "27.20.100.9466" in pagina and "31.0.101.2111" in pagina
    assert linha_resumo(INVENTARIO_FALSO)["drivers_desatualizados"] == 1


def test_sem_consulta_nao_diz_que_esta_em_dia():
    inv = dict(INVENTARIO_FALSO, drivers={"verificacao": "falhou", "mensagem": "Sem internet",
               "lista": [dict(INVENTARIO_FALSO["drivers"]["lista"][0], situacao="ok", tem_atualizacao=False)]})
    pagina = gerar_html(inv)
    assert "Sem internet" in pagina
    assert "não tem driver mais novo" not in pagina
    assert "Em dia" not in pagina and "Não verificado" in pagina
    assert linha_resumo(inv)["drivers_desatualizados"] == ""


def test_csv_de_versao_antiga_ganha_as_colunas_novas(tmp_path):
    arquivo = tmp_path / "inventario.csv"
    arquivo.write_text("coletado_em;maquina;qtd_programas\n01/12/2026 10:00;PC-ANTIGO;7\n", encoding="utf-8-sig")
    salvar_csv(INVENTARIO_FALSO, arquivo)
    with arquivo.open(encoding="utf-8-sig") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    assert [l["maquina"] for l in linhas] == ["PC-ANTIGO", "PC-SUPORTE-01"]
    assert linhas[0]["qtd_programas"] == "7"
    assert linhas[1]["drivers_desatualizados"] == "1"


def test_parede_do_disco_tem_uma_peca_por_cento():
    from inventario.relatorio import _parede
    for pct, cheias, cor in ((0, 0, "ok"), (56.8, 57, "ok"), (80, 80, "atencao"), (94, 94, "critico"), (100, 100, "critico")):
        parede = _parede(pct, "C:\\")
        assert parede.count("<i ") == 100 and 100 - parede.count("class=vaga") == cheias and f"parede {cor}'" in parede
