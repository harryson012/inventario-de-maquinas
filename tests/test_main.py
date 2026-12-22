from inventario.__main__ import main


def test_main_gera_os_tres_arquivos(tmp_path):
    assert main(["--saida", str(tmp_path), "--sem-internet"]) == 0
    nomes = {p.suffix for p in tmp_path.iterdir()}
    assert {".json", ".csv", ".html"} <= nomes
