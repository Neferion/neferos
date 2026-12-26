# NeferOS

Desktop Linux ispirato a macOS, in blu notte e oro, pensato in primis per giocare, ovvero che per loro da geek, nerd e chi non sa usare bene un PC, possa sedersi davanti al PC e giocare senza pensieri, usare macchine virtuali e lavorare tutti i giorni.

![Il desktop di NeferOS Notte: gestore file, terminale con il logo, barra in alto e dock sullo sfondo Dune](docs/desktop.jpg)

È basato su [Bazzite](https://bazzite.gg): kernel, driver e aggiornamenti arrivano da lì. NeferOS aggiunge il resto accanto, senza togliere o cambiare le app di Bazzite.

> **Versione 0.3, sperimentale.** Funziona in una macchina virtuale, non è ancora stata provata su un PC vero e le immagini non sono firmate. Usala solo in una macchina virtuale o su un disco che puoi cancellare.

## Cosa c'è dentro

- **Aspetto:** barra in alto con menu globale, dock e finestre senza cornice, su KDE Plasma. Due temi, **Notte** e **Giorno**, che possono alternarsi da soli. Pulsanti delle finestre, sfondi e icone di sistema originali. Le app GTK hanno gli stessi colori.
- **Gaming Center:** installa e avvia negozi, launcher, Proton, strumenti, emulatori, cloud gaming e assistenti AI, da una finestra sola.
- **Guida ai giochi:** gioco per gioco dice se parte, quale Proton usare e se l'anti-cheat lo blocca. Quello che serve lo imposta in Steam un pulsante, *Prepara*. Si aggiorna ogni giorno, e avvisa mentre da Steam scarichi un gioco che non partirebbe.
- **Gaming:** Steam, driver e kernel di Bazzite, senza modifiche al kernel.
- **Gestione attività:** si apre con `Ctrl + Maiusc + Esc`, come in Windows, anche sopra un gioco a tutto schermo.
- **Ryzen X3D con due blocchi di core:** i giochi usano da soli i core con la 3D V-Cache.
- **Macchine virtuali:** QEMU/KVM e virt-manager già installati, con TPM virtuale per Windows 11. Restano spente finché non le accendi: basta aprire il Gestore macchine virtuali e rispondere di sì.

## Quale immagine scegliere

| Immagine | Scheda video |
|---|---|
| `neferos` | AMD, Intel e macchine virtuali |
| `neferos-nvidia` | Nvidia GTX 16xx e RTX |
| `neferos-nvidia-legacy` | Nvidia GTX 900 e GTX 10xx |

Le CPU AMD e Intel usano la stessa immagine.

Il desktop di queste immagini è KDE Plasma. C'è anche una versione con **GNOME**, separata e ancora in prova: vedi la [sua guida](docs/gnome.md).

## Come provarla

Ci sono le ISO, per KDE e per GNOME: si parte da una chiavetta, si guarda e si installa. Qui c'è [quale scegliere e come fare](docs/iso.md).

Chi ha già [Bazzite](https://bazzite.gg) in versione KDE può passare a NeferOS senza reinstallare:

```bash
sudo bootc switch ghcr.io/neferion/neferos:latest
systemctl reboot
```

Con una scheda Nvidia, al posto di `neferos` va scritto il nome dell'immagine indicato nella tabella.

Dopo il riavvio, per avere barra e dock:

```bash
ujust neferos-aspetto
```

Prima di passare a NeferOS conviene bloccare il Bazzite attuale, così resta nel menu di avvio: `sudo ostree admin pin booted`.

Istruzioni complete, comandi e soluzioni ai problemi sono nella [guida](docs/README.md).

## Cosa manca

- La prova su un PC vero, con schede Nvidia e AMD
- Logo di avvio e benvenuto al posto di quelli di Bazzite
- Le icone dei programmi: quelle di sistema sono originali, molte altre vengono ancora dal tema WhiteSur
- La configurazione per dare una GPU intera a una macchina virtuale

## Crediti e licenze

- [Bazzite](https://github.com/ublue-os/bazzite) e [image-template](https://github.com/ublue-os/image-template) di Universal Blue, Apache-2.0
- Forme di finestre, menu e pannelli, icone e cursori: [WhiteSur](https://github.com/vinceliuice/WhiteSur-kde) di Vince Liuice, GPL-3.0. I temi Notte e Giorno ne sono una versione modificata, con la [stessa licenza](build_files/aspetto/LICENSE): li crea `build_files/aspetto/tema.py`
- Versione GNOME: i colori nascono dai fogli di stile di [GNOME Shell](https://gitlab.gnome.org/GNOME/gnome-shell) e [Dash to Dock](https://github.com/micheleg/dash-to-dock), GPL-2.0-or-later, di [Blur my Shell](https://github.com/aunetx/blur-my-shell), GPL-3.0, e di [adw-gtk3](https://github.com/lassekongo83/adw-gtk3), LGPL-2.1. Li riscrive `gnome/build_files/tema.py`, GPL-3.0-or-later
- Caratteri [Inter](https://github.com/rsms/inter) e [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), OFL-1.1
- Guida ai giochi: contiene informazioni di [ProtonDB](https://www.protondb.com), rese disponibili con licenza [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). Anti-cheat da [AreWeAntiCheatYet](https://areweanticheatyet.com), MIT, e correzioni da [umu-protonfixes](https://github.com/Open-Wine-Components/umu-protonfixes), BSD-2-Clause. Il file pubblicato nel ramo `guida` ha la stessa licenza dei dati di ProtonDB
- Sfondi e icone NeferOS di Neferion & Claude AI, CC BY-SA 4.0. Il codice che disegna gli sfondi è in `sfondi/`

Dove non è indicato altro, i file di questo repository sono distribuiti con licenza [Apache-2.0](LICENSE). I programmi inclusi nelle immagini mantengono le proprie licenze.

NeferOS è un progetto indipendente. Non è affiliato né approvato da Bazzite, Universal Blue, Fedora o Apple. I marchi citati appartengono ai rispettivi proprietari.

Fatto da Neferion & Claude AI
