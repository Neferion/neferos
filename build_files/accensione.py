"""Il menu che, quando si accende il PC, fa scegliere fra NeferOS e Windows. Qui gira il programma vero, su una cartella che fa finta di
essere /boot e con dischi e scheda madre finti: si guarda che trovi Windows, che rifaccia il menu solo quando serve, e che GRUB lo capisca.
Lo lancia verifica-comune.sh."""

import importlib.machinery
import importlib.util
import json
import re
import sys
import tempfile
import uuid
from pathlib import Path

NOSTRO = "/usr/libexec/neferos-accensione"
caricatore = importlib.machinery.SourceFileLoader("accensione", NOSTRO)
acc = importlib.util.module_from_spec(importlib.util.spec_from_loader("accensione", caricatore))
acc.__file__ = NOSTRO
caricatore.exec_module(acc)

casa = Path(tempfile.mkdtemp())
acc.GRUB, acc.STATO, acc.FILA, acc.UEFI = casa / "grub2", casa / "stato.json", casa / "fila", casa
acc.NOSTRO, acc.AGGANCIO = acc.GRUB / "neferos", acc.GRUB / "custom.cfg"
acc.apri_boot = lambda: False
acc.GRUB.mkdir()
(casa / "loader/entries").mkdir(parents=True)
for numero in (1, 2):
    (casa / f"loader/entries/ostree-{numero}.conf").touch()

finto = {"lsblk": [], "efibootmgr": "", "schermo": (3840, 2160), "lingua": "it", "collegati": {"3840x2160", "1920x1080"}}


def chiedi_a(comando, *argomenti):
    if comando == "efibootmgr":
        return finto["efibootmgr"]
    return json.dumps({"blockdevices": finto["lsblk"]}) if "--json" in argomenti else "vfat\n"


acc.chiedi_a, acc.schermo, acc.lingua, acc.schermi_collegati = chiedi_a, lambda: finto["schermo"], lambda: finto["lingua"], lambda: finto["collegati"]


def disco(nome, numero, con_windows):
    """Una partizione di avvio già aperta: così la prova non deve montare niente."""
    dove = casa / nome
    if con_windows:
        (dove / acc.AVVIO_WINDOWS).parent.mkdir(parents=True)
        (dove / acc.AVVIO_WINDOWS).touch()
    return {"path": f"/dev/{nome}", "parttype": acc.ESP, "partuuid": f"{numero}" * 8 + "-0000-0000-0000-000000000000", "uuid": f"AAAA-000{numero}", "fstype": "vfat", "size": 10**8, "mountpoints": [str(dove)]}


def partizione(numero, tipo, gb):
    return {"path": f"/dev/p{numero}", "parttype": "", "partuuid": f"{numero}" * 8 + "-1234-4abc-8def-00000000000a", "uuid": "X", "fstype": tipo, "size": int(gb * 1e9), "mountpoints": [None]}


def scrivi_avvio(nome, *parti):
    """Il file con cui parte Windows: chiama le partizioni con il loro numero, scritto come lo scrive lui."""
    dentro = b"".join(b"\x06\0\0\0\0\0\0\0\x48" + bytes(7) + uuid.UUID(p["partuuid"]).bytes_le + bytes(8) for p in parti)
    (casa / nome / acc.AVVIO_WINDOWS).with_name("BCD").write_bytes(b"regf" + bytes(4092) + dentro)


def stato():
    return json.loads(acc.STATO.read_text())


def uguale(cosa, avuto, atteso):
    assert avuto == atteso, f"{cosa}: {avuto!r} invece di {atteso!r}"


def sano():
    """GRUB capisce i file, e ogni immagine nominata c'è."""
    for pezzo in ("menu", "parti", "altro"):
        acc.controlla(acc.NOSTRO / f"{pezzo}.cfg")
        assert "@" not in (acc.NOSTRO / f"{pezzo}.cfg").read_text(), f"in {pezzo}.cfg è rimasto un segnaposto"
    acc.controlla(acc.AGGANCIO)
    uguale("la memoria di GRUB", (acc.NOSTRO / "ricordo").stat().st_size, 1024)
    vesti = [acc.NOSTRO / v for v in ("piccolo", "giusto") if (acc.NOSTRO / v).exists()]
    for veste in vesti:
        temi = list(veste.glob("*.txt"))
        uguale("temi", len(temi), 4)
        for tema in temi:
            for nome in re.findall(r'(?:file|image|bitmap)(?: =|:) "([^"]+)"', tema.read_text()):
                assert (veste / nome).is_file(), f"{tema}: manca {nome}"
        for voce in acc.VOCI:
            assert (veste / f"icons/{voce}.png").is_file(), f"{veste.name}: manca la scritta {voce}"
        for forma in ("scelta", "altra"):
            uguale(f"pezzi di {forma}", len(list(veste.glob(f"{forma}_*.png"))), 9)
    return [v.name for v in vesti]


# Senza Windows non cambia niente
acc.main(["ricontrolla"])
uguale("senza Windows", (stato()["chiede"], acc.AGGANCIO.exists(), acc.NOSTRO.exists()), (False, False, False))

# Compare Windows, su due dischi: vale quello che la scheda madre prova per primo. Il menu arriva da solo
finto["lsblk"] = [disco("nvme0n1p1", 1, False), disco("nvme1n1p1", 2, True), disco("nvme2n1p1", 3, True)]
finto["efibootmgr"] = """BootOrder: 0001,0003,0002
Boot0001* Fedora\tHD(1,GPT,11111111-0000-0000-0000-000000000000,0x800,0x12c000)/\\EFI\\fedora\\shimx64.efi
Boot0002* Windows Boot Manager\tHD(1,GPT,22222222-0000-0000-0000-000000000000,0x800,0x32000)/\\EFI\\Microsoft\\Boot\\bootmgfw.efi
Boot0003* Windows Boot Manager\tHD(1,GPT,33333333-0000-0000-0000-000000000000,0x800,0x32000)/\\EFI\\Microsoft\\Boot\\bootmgfw.efi
"""
acc.AGGANCIO.write_text("# scritto da una persona\n")
acc.main(["ricontrolla"])
uguale("con Windows", (stato()["chiede"], stato()["windows"], stato()["deciso"]), (True, "AAAA-0003", False))
uguale("vesti", sorted(sano()), ["giusto", "piccolo"])
assert "AAAA-0003" in (acc.NOSTRO / "menu.cfg").read_text()
assert acc.AGGANCIO.read_text().startswith("# scritto da una persona\n")

# Se non cambia niente non si riscrive
prima = acc.NOSTRO.stat().st_ino
acc.main(["ricontrolla"])
uguale("non serviva rifarlo", acc.NOSTRO.stat().st_ino, prima)

# Il PC si accende con il monitor spento, e la scheda madre ripiega su una misura piccola: non conta. Se invece il monitor è un altro, sì
for collegati, atteso in ((finto["collegati"], "3840x2160"), (set(), "3840x2160"), ({"1024x768", "1280x1024"}, "1024x768")):
    finto.update(schermo=(1024, 768), collegati=collegati)
    acc.main(["ricontrolla"])
    uguale(f"schermo con {sorted(collegati)}", stato()["schermo"], atteso)
finto.update(schermo=(3840, 2160), collegati={"3840x2160"})
acc.main(["ricontrolla"])
uguale("schermo grande", stato()["schermo"], "3840x2160")
prima = acc.NOSTRO.stat().st_ino

# Un disco che tarda non fa sparire Windows. Se lo toglie anche la scheda madre, sì
finto["lsblk"] = finto["lsblk"][:1]
acc.main(["ricontrolla"])
uguale("disco lento", (stato()["windows"], acc.NOSTRO.stat().st_ino), ("AAAA-0003", prima))
dischi, scheda, finto["efibootmgr"] = [disco("sda1", 4, True)], finto["efibootmgr"], ""
acc.main(["ricontrolla"])
uguale("Windows tolto", (stato()["chiede"], acc.NOSTRO.exists(), acc.AGGANCIO.read_text()), (False, False, "# scritto da una persona\n"))

# Con BitLocker decide la persona, e quello che ha deciso resta
esp, [c, cifrata, riserva, dati] = dischi[0], [partizione(5, "ntfs", 200), partizione(6, "BitLocker", 200), partizione(7, "ntfs", 1), partizione(8, "BitLocker", 900)]
for caso, parti, nominate, atteso in (
        ("il disco dei dati", [c, riserva, dati], [esp, c, riserva], (True, False)), ("nessuno", [c, riserva], [esp, c, riserva], (True, False)),
        ("Windows e i dati", [cifrata, riserva, dati], [esp, cifrata, riserva], (False, True)), ("due Windows, uno cifrato", [c, cifrata], [esp, c, cifrata], (False, True)),
        ("dall'avvio non si capisce", [c, riserva, dati], [esp, riserva], (False, True)), ("Windows", [cifrata, riserva], [esp, cifrata, riserva], (False, True))):
    scrivi_avvio("sda1", *nominate)
    finto["lsblk"] = [*dischi, *parti]
    acc.main(["ricontrolla"])
    uguale(f"BitLocker su: {caso}", (stato()["chiede"], stato()["bitlocker"]), atteso)
(casa / "sda1" / acc.AVVIO_WINDOWS).with_name("BCD").unlink()
acc.main(["ricontrolla"])
uguale("BitLocker", (stato()["chiede"], stato()["windows"], stato()["bitlocker"]), (False, "AAAA-0004", True))
acc.main(["chiedi", "30", "ultimo"])
acc.main(["ricontrolla"])
uguale("scelto", (stato()["chiede"], stato()["secondi"], stato()["chi"], stato()["deciso"]), (True, 30, "ultimo", True))
acc.main(["diretto"])
acc.main(["ricontrolla"])
uguale("diretto", (stato()["chiede"], acc.NOSTRO.exists()), (False, False))

# Ogni schermo, lingua e scelta
for schermo in ((0, 0), (1280, 800), (1366, 768), (1920, 1080), (1920, 1200), (2560, 1440), (3440, 1440), (3840, 2160), (5120, 2880)):
    for lingua in ("it", "en"):
        for chi in acc.CHI:
            finto.update(schermo=schermo, lingua=lingua, collegati={"x".join(map(str, schermo))})
            acc.main(["chiedi", "-1" if chi == "windows" else "10", chi])
            uguale("vesti", sorted(sano()), ["giusto", "piccolo"] if schermo[0] else ["piccolo"])

# Se qualcuno cancella il nostro pezzo, alla prossima accensione torna
acc.AGGANCIO.unlink()
acc.main(["ricontrolla"])
uguale("aggancio rimesso", acc.INIZIO in acc.AGGANCIO.read_text(), True)
uguale("il blocco lo apre solo root", oct(acc.FILA.stat().st_mode)[-3:], "600")
print("menu di accensione: tutto a posto")
sys.exit(0)
