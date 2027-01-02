"""Rimette la data ai file toccati dalla costruzione. Li riceve da build.sh, separati da un byte zero.

Tornano a zero, come quasi tutti gli altri: quando l'immagine viene divisa in blocchi contano anche le date, e chi aggiorna riscaricherebbe
gigabyte di file identici. Sul PC non cambia niente, li' ostree le azzera comunque.

Uno pero' non puo' tornare a zero: quello cambiato dentro ma lungo come prima, per esempio dove «bazzite» e' diventato «neferos». A volte podman
confronta solo data e lunghezza, lo crede uguale e nell'immagine lascia quello di Bazzite. Quei file prendono la data di un secondo dopo.
In /base c'e' Bazzite com'era.
"""
import filecmp
import os
import sys

BASE = "/base"


def sembra_uguale(file):
    """Se con la stessa data podman non vedrebbe la differenza, che invece c'è."""
    prima = BASE + file
    if os.path.islink(file) and os.path.islink(prima):
        ora, allora = os.readlink(file), os.readlink(prima)
        return ora != allora and len(ora) == len(allora)
    if os.path.islink(file) or os.path.islink(prima) or not os.path.isfile(file) or not os.path.isfile(prima):
        return False
    return os.path.getsize(file) == os.path.getsize(prima) and not filecmp.cmp(file, prima, shallow=False)


if not os.path.isdir(f"{BASE}/usr/lib"):
    sys.exit(f"manca {BASE}: senza la Bazzite di partenza una modifica può andare persa")
nascosti = []
for file in filter(None, sys.stdin.buffer.read().split(b"\0")):
    file = os.fsdecode(file)
    if sembra_uguale(file):
        nascosti.append(file)
    os.utime(file, (int(file in nascosti[-1:]),) * 2, follow_symlinks=False)
print("Cambiati, ma lunghi come prima:", *(nascosti or ["nessuno"]))
