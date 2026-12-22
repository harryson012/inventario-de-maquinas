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


def test_oferta_sem_aparelho_fica_so_para_conferir():
    d = classificar([], [oferta("z")], HOJE)
    assert d[0]["situacao"] == "conferir"
    assert contar({"lista": d})["com_atualizacao"] == 0


def test_varias_ofertas_velhas_para_o_mesmo_aparelho():
    # Uma oferta para o código específico e outra para o genérico, as duas mais velhas.
    d = classificar([instalado("Rede", "PCI\\A&SUBSYS_1|PCI\\A", data="2024-05-01")],
                    [oferta("pci\\a&subsys_1", "2020-01-01"), oferta("pci\\a", "2016-07-14")], HOJE)
    assert [x["situacao"] for x in d] == ["ok"]


def test_oferta_casa_pelo_nome_do_aparelho():
    d = classificar([instalado("Intel(R) UHD Graphics 770", "X", data="2024-05-01")],
                    [dict(oferta("outro", "2022-12-03"), modelo="Intel(R) UHD Graphics 770")], HOJE)
    assert [x["situacao"] for x in d] == ["ok"]


def test_bios_compara_com_a_versao_da_bios():
    firmware = instalado("Firmware do Sistema", "UEFI\\RES_1|UEFI\\CC_00010001", data="2006-06-21", classe="Firmware")
    nova = [oferta("uefi\\res_1", "2022-08-12", "Firmware 10.1.2.1620")]
    bios = {"versao": "F10", "data": "2024-01-01", "fabricante": "AMI"}
    assert classificar([firmware], nova, HOJE, bios)[0]["situacao"] == "ok"
    antiga = classificar([firmware], nova, HOJE, dict(bios, data="2021-01-01"))[0]
    assert antiga["situacao"] == "conferir" and antiga["versao"] == "F10"


def test_versao_do_titulo():
    assert versao_do_titulo("Realtek - Net - 10.68.815.2023") == "10.68.815.2023"
    assert versao_do_titulo("Driver sem numero") == ""


MAQUINA = {"placa": "ASUS PRIME", "bios": {"versao": "", "data": "", "fabricante": ""}}


def test_falha_do_windows_update_fica_registrada(monkeypatch):
    def falso(script, limite):
        if script is drivers.SCRIPT_WINDOWS_UPDATE:
            raise RuntimeError("sem conexão")
        return [instalado("Vídeo", "A")]
    monkeypatch.setattr(drivers.platform, "system", lambda: "Windows")
    monkeypatch.setattr(drivers, "rodar", falso)
    resultado = coletar_drivers(MAQUINA)
    assert resultado["verificacao"] == "falhou"
    assert "sem conexão" in resultado["mensagem"]
    assert len(resultado["lista"]) == 1


def test_celular_por_usb_e_reconhecido_e_pendrive_nao():
    def wpd(nome, instancia):
        return dict(instalado(nome, "x", classe="WPD"), instancia=instancia)
    achados = drivers.portateis([
        wpd("Galaxy A15", "USB\\VID_04E8&PID_6860\\R58N123ABC"), wpd("Apple iPhone", "USB\\VID_05AC&PID_12A8&MI_00\\6&1A2B&0&0000"),
        wpd("KINGSTON", "SWD\\WPDBUSENUM\\_??_USBSTOR")])
    assert achados == [{"modelo": "Galaxy A15", "serie": "R58N123ABC"}, {"modelo": "Apple iPhone", "serie": ""}]


@pytest.mark.skipif(sys.platform != "win32", reason="lê os drivers de verdade, só no Windows")
def test_le_drivers_e_modelo_de_verdade_no_windows():
    from inventario.maquina import coletar_maquina
    itens = drivers.rodar(drivers.SCRIPT_INSTALADOS, 120)
    assert len(itens) > 10
    assert any(i["versao"] and i["data"] for i in itens)
    maquina = coletar_maquina()
    print(maquina)
    assert maquina["bios"]["versao"] and maquina["modelo"] != "Modelo não identificado"
