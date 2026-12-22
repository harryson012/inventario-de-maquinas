import sys
from datetime import date

import pytest

from inventario import drivers
from inventario.drivers import classificar, coletar_drivers, contar, versao_do_titulo

HOJE = date(2026, 12, 22)


def instalado(nome, ident, data="2025-01-10", codigo=0, classe="Display", fabricante="Intel", versao="1.0.0.1"):
    return {"nome": nome, "classe": classe, "fabricante": fabricante, "versao": versao,
            "data": data, "codigo": codigo, "ids": ident}


def oferta(ident, data="2026-06-01", titulo="Intel - Display - 31.0.101.2111"):
    return {"titulo": titulo, "modelo": "Modelo", "fabricante": "Intel", "classe": "Display",
            "data": data, "id": ident}


def situacao(itens, ofertas=()):
    return classificar(itens, list(ofertas), HOJE)[0]["situacao"]


def test_desatualizado_mesmo_com_maiusculas_diferentes():
    d = classificar([instalado("Vídeo", "PCI\\VEN_8086&DEV_1&SUBSYS_9|PCI\\VEN_8086&DEV_1")],
                    [oferta("pci\\ven_8086&dev_1")], HOJE)
    assert len(d) == 1
    assert d[0]["situacao"] == "desatualizado"
    assert d[0]["versao_nova"] == "31.0.101.2111"


def test_oferta_mais_velha_que_a_instalada_nao_conta():
    assert situacao([instalado("Vídeo", "A")], [oferta("a", data="2023-01-01")]) == "ok"


def test_fica_com_a_oferta_mais_nova():
    d = classificar([instalado("Vídeo", "A")],
                    [oferta("a", "2026-06-01"), oferta("a", "2026-02-01", "X - 1.2.3.4")], HOJE)
    assert d[0]["data_nova"] == "2026-06-01"


def test_problema_e_desativado():
    sem_driver = instalado("Som", "A", data="", versao="", codigo=28)
    assert classificar([sem_driver], [], HOJE)[0]["detalhe"] == "Sem driver instalado"
    assert situacao([instalado("Som", "A", codigo=22)]) == "ok"
    sem_nome = instalado("", "PCI\\VEN_1234|PCI\\VEN", data="", versao="", codigo=28)
    assert classificar([sem_nome], [], HOJE)[0]["dispositivo"] == "Aparelho desconhecido (PCI\\VEN_1234)"


def test_antigo_so_vale_para_classes_e_fabricantes_certos():
    assert situacao([instalado("Vídeo", "A", data="2020-01-01")]) == "antigo"
    assert situacao([instalado("Chipset", "A", data="2016-01-01", classe="System")]) == "ok"
    assert situacao([instalado("Vídeo", "A", data="2006-06-21", fabricante="Microsoft")]) == "ok"
    assert situacao([instalado("Vídeo", "A", data="1968-07-18")]) == "ok"


def test_oferta_sem_aparelho_na_lista_aparece():
    d = classificar([], [oferta("z")], HOJE)
    assert contar({"lista": d})["com_atualizacao"] == 1


def test_versao_do_titulo():
    assert versao_do_titulo("Realtek - Net - 10.68.815.2023") == "10.68.815.2023"
    assert versao_do_titulo("Driver sem numero") == ""


def test_falha_do_windows_update_fica_registrada(monkeypatch):
    def falso(script, limite):
        if script is drivers.SCRIPT_WINDOWS_UPDATE:
            raise RuntimeError("sem conexão")
        return [instalado("Vídeo", "A")]
    monkeypatch.setattr(drivers.platform, "system", lambda: "Windows")
    monkeypatch.setattr(drivers, "_powershell", falso)
    resultado = coletar_drivers()
    assert resultado["verificacao"] == "falhou"
    assert "sem conexão" in resultado["mensagem"]
    assert len(resultado["lista"]) == 1


@pytest.mark.skipif(sys.platform != "win32", reason="lê os drivers de verdade, só no Windows")
def test_le_drivers_de_verdade_no_windows():
    itens = drivers._powershell(drivers.SCRIPT_INSTALADOS, 120)
    assert len(itens) > 10
    assert any(i["versao"] and i["data"] for i in itens)
