from inventario.coleta import bytes_para_gb, coletar_tudo


def test_bytes_para_gb():
    assert bytes_para_gb(1024 ** 3) == 1.0
    assert bytes_para_gb(0) == 0.0


def test_coletar_tudo_devolve_todas_as_partes():
    inv = coletar_tudo(consultar_internet=False)
    for parte in ("sistema", "hardware", "discos", "rede", "programas", "drivers", "maquina"):
        assert parte in inv
    assert inv["sistema"]["maquina"]
    assert inv["hardware"]["memoria_total_gb"] > 0
