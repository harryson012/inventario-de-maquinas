import time

import pytest

from inventario import fabricantes, instalar_drivers
from inventario.drivers import classificar
from inventario.relatorio import gerar_html
from inventario.servidor import Servidor
from tests.test_botoes import post
from tests.test_drivers import HOJE, instalado, oferta
from tests.test_relatorio import INVENTARIO_FALSO

UID = "11111111-2222-3333-4444-555555555555"


def inventario(lista, **maquina):
    return dict(INVENTARIO_FALSO, maquina=dict(INVENTARIO_FALSO["maquina"], **maquina),
                drivers={"verificacao": "ok", "mensagem": "", "lista": lista, "ofertas": []})


def lista_com_oferta():
    video = instalado("Intel UHD 770", "PCI\\VEN_8086&DEV_4680&SUBSYS_1", data="2021-01-01")
    bios = instalado("Firmware do Sistema", "UEFI\\RES_1|UEFI\\CC_00010001", classe="Firmware")
    return classificar([video, bios], [dict(oferta("pci\\ven_8086&dev_4680&subsys_1"), uid=UID),
                                       dict(oferta("uefi\\res_1"), uid="99999999-2222-3333-4444-555555555555")], HOJE)


def test_bios_nunca_entra_na_instalacao():
    assert {d["dispositivo"]: d["uid"] for d in lista_com_oferta()} == {"Intel UHD 770": UID, "Firmware do Sistema": ""}


def test_sugere_a_ferramenta_certa():
    lista = classificar([instalado("Intel UHD 770", "PCI\\VEN_8086&DEV_4680"), instalado("GeForce RTX 3060", "PCI\\VEN_10DE&DEV_2503", fabricante="NVIDIA"),
                         instalado("Realtek GbE", "PCI\\VEN_10EC&DEV_8168", classe="Net", fabricante="Realtek"),
                         instalado("Realtek Audio", "HDAUDIO\\FUNC_01&VEN_10EC&DEV_0897", classe="MEDIA", fabricante="Realtek"),
                         instalado("", "ACPI\\VEN_INTC&DEV_1056", data="", versao="", codigo=28)], [], HOJE)
    montado = fabricantes.sugerir(dict(tipo="Desktop", fabricante="Montado", modelo="Placa ASUS PRIME", placa="ASUS PRIME B660M"), {"lista": lista})
    assert {f["id"]: len(f["aparelhos"]) for f in montado} == {"asus": 1, "intel": 2, "nvidia": 1, "realtek": 1}
    assert fabricantes.sugerir(dict(tipo="Máquina virtual", fabricante="Microsoft", modelo="x", placa=""), {"lista": lista}) == []


def test_link_do_catalogo_usa_o_codigo_curto():
    assert fabricantes.catalogo_microsoft("PCI\\VEN_8086&DEV_7AA3&SUBSYS_7D251462&REV_11").endswith("?q=PCI%5CVEN_8086%26DEV_7AA3")
    assert fabricantes.catalogo_microsoft("ACPI\\VEN_INTC&DEV_1056").endswith("?q=ACPI%5CVEN_INTC%26DEV_1056")


def test_so_instala_o_que_foi_oferecido(monkeypatch):
    pedidos = []

    def pedir(codigos):
        pedidos.append(codigos)
        return {"fase": "fim", "instalados": ["Intel - Display"], "falhas": [], "reiniciar": True, "erro": "", "ponto": True}
    monkeypatch.setattr(instalar_drivers, "pedir", pedir)
    s = Servidor(inventario(lista_com_oferta()))
    monkeypatch.setattr(s, "coletar", lambda: None)
    url = s.iniciar()
    with pytest.raises(Exception):
        post(url + "drivers-instalar", {"codigos": ["99999999-2222-3333-4444-555555555555", "; calc"]})
    post(url + "drivers-instalar", {"codigos": [UID, "; calc"]})
    for _ in range(50):
        estado = post(url + "drivers-estado")
        if estado["fase"] == "fim":
            break
        time.sleep(0.05)
    assert pedidos == [[UID]] and estado["reiniciar"] and s.inv["drivers"]["verificacao"] == "consultando"


def test_passos_da_instalacao():
    estado = {"instalados": [], "falhas": []}
    for passo in ({"fase": "procurando", "ponto": False}, {"fase": "baixando", "n": 1, "total": 2, "titulo": "A"}):
        instalar_drivers.interpretar(estado, passo)
    assert estado["fase"] == "baixando" and estado["ponto"] is False and estado["titulo"] == "A"
    for passo in ({"fase": "feito", "titulo": "A"}, {"fase": "falhou", "titulo": "B", "erro": "x"}, {"fase": "fim", "reiniciar": False, "achados": 2}):
        instalar_drivers.interpretar(estado, passo)
    assert estado["instalados"] == ["A"] and estado["falhas"] == [{"titulo": "B", "erro": "x"}] and estado["erro" if "erro" in estado else "fase"] == "fim"
    with pytest.raises(ValueError):
        instalar_drivers.executar(["; calc"], lambda e: None)


def test_relatorio_salvo_nao_tem_botao_de_instalar():
    pagina = gerar_html(inventario(lista_com_oferta(), fabricante="Dell"))
    assert "Direto do fabricante" in pagina and "https://www.dell.com/support/drivers" in pagina
    assert "class='btn mini instalar-driver'" not in pagina and "class='btn mini ferramenta'" not in pagina
