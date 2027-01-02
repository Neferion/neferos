# NeferOS

**Italiano** · [English](README.en.md)

Desktop Linux ispirato al gaming e alla semplicità, in blu notte e oro. È pensato in primis per giocare: geek, nerd e chi non sa usare bene un PC si siedono davanti allo schermo e giocano senza pensieri. E va bene anche per le macchine virtuali e per lavorare tutti i giorni.

![Il desktop di NeferOS Notte con il Gaming Center aperto: barra in alto, dock in basso, sfondo Dune](docs/desktop.jpg)

> **Versione 1.0 RC 1.** «RC» vuol dire candidata: è quasi la 1.0, e serve a trovare quello che non va. La **RC 2** arriva il **9 gennaio 2027**, e la 1.0 è prevista per il 27 febbraio. NeferOS gira su due PC veri: dal 29 dicembre 2026 su un fisso con una RTX 4090 e Windows 11 su un altro disco, e dal 31 su un portatile con la scheda video Intel. Su tutto il resto è provata solo in macchine virtuali, e le immagini non sono ancora firmate. Prima di installarla copia i tuoi dati.

**[neferos.org](https://neferos.org/)** · [Provala](#provarla) · [Guida](docs/README.md) · [Novità](docs/novita.md) · [Piani futuri](#piani-futuri) · [Versione GNOME](docs/gnome.md) · [Come è fatta](docs/progetto.md)

NeferOS è basata su [Bazzite](https://bazzite.gg): kernel, driver e aggiornamenti arrivano da lì. Aggiunge il resto accanto, senza togliere o cambiare le app di Bazzite.

## Per giocare

- **Sai prima se un gioco parte.** La *Guida ai giochi* ne conosce circa 35.000 e si aggiorna ogni giorno: dice se il gioco gira, con quale Proton, e se il suo anti-cheat blocca Linux. Se da Steam ne scarichi uno che non partirebbe, te lo dice subito.
- **Le impostazioni le mette un pulsante.** Quando a un gioco serve qualcosa premi *Prepara*, e NeferOS sceglie Proton e opzioni di avvio in Steam al posto tuo.
- **Store e launcher in un'unica finestra.** Steam è già installato. Epic, GOG, Battle.net, EA, Ubisoft, mod, emulatori, strumenti e cloud gaming si installano e si avviano dal *Gaming Center*, che per ogni gioco di Steam ti dice anche quante ore ci hai passato e quanto spazio occupa.
- **Gli aggiornamenti non disturbano.** Partono da soli, e se stai giocando aspettano.
- **La gestione attività si apre con `Ctrl + Maiusc + Esc`**, come in Windows, anche sopra un gioco a tutto schermo.
- **Sui Ryzen X3D con due blocchi di core**, i giochi usano da soli quelli con la 3D V-Cache.

![Due avvisi mentre Steam scarica: a The Elder Scrolls Online serve GE-Proton, e c'è il pulsante Prepara; Apex Legends su Linux non si può giocare](docs/avvisi.jpg)

**Cosa aspettarsi.** Abbiamo contato i 1.000 giochi di Steam con più segnalazioni su ProtonDB: a dicembre 2026 ne girano più di 900, circa 350 dei quali con un accorgimento o non sempre al primo colpo. Restano fuori quelli che chiudono la porta a Linux con l'anti-cheat, come Valorant, League of Legends, Call of Duty, Battlefield 6, Apex Legends e Rainbow Six Siege. Succede su qualunque Linux, e la guida lo dice prima.

![La guida ai giochi: per ogni gioco di Steam sul PC dice se gira, e in cima c'è il pulsante Prepara](docs/guida-giochi.jpg)

## Per tutto il resto

![Il Portale NeferOS alla prima pagina: scelta del tema, store di giochi e programmi di tutti i giorni](docs/portale.jpg)

- **Un portale per cominciare:** al primo accesso si apre il *Portale NeferOS*. Tema, programmi, film, dispositivi, aggiornamenti e aiuto stanno lì, spiegati con parole semplici. Quello di Bazzite resta nel menu.
- **Aspetto:** barra in alto con menu globale, dock e finestre senza cornice, su KDE Plasma. Chi arriva da Windows, dalla RC 2, può scegliere una barra sola in basso. Due temi, *Notte* e *Giorno*, che possono alternarsi da soli. Pulsanti delle finestre, sfondi, schermata di avvio, cartelle e icone di sistema sono originali. I programmi degli altri tengono la loro icona ufficiale.
- **Macchine virtuali:** QEMU/KVM e virt-manager già installati, con TPM virtuale per Windows 11. Restano spente finché non apri il Gestore macchine virtuali e rispondi di sì.
- **Accanto a Windows:** possono stare sullo stesso PC, anche sullo stesso disco. All'accensione un menu chiede quale dei due avviare. [Come si fa](docs/iso.md#accanto-a-windows)
- **Assistenti AI:** Claude, ChatGPT, Gemini e Copilot, dal Gaming Center.
- **In italiano e in inglese:** Portale, Gaming Center, guida ai giochi e comandi seguono la lingua del sistema. Anche l'installatore parla tutte e due.
- **Si torna indietro:** dopo un aggiornamento la versione precedente resta nel menu di avvio. Se qualcosa va storto, riparti da quella.

## Provarla

Va con processori AMD e Intel, e con schede video AMD, Intel e Nvidia dalla GTX 900 in poi.

| Vuoi | Parti da qui |
|---|---|
| Scaricarla | [neferos.org/scarica](https://neferos.org/scarica/) |
| Installarla su un PC, da una chiavetta | [Installare NeferOS](docs/iso.md) |
| Guardarla senza toccare il PC | [In una macchina virtuale](docs/macchina-virtuale.md) |
| Passarci da Bazzite, senza reinstallare | [Da Bazzite](docs/iso.md#da-bazzite-senza-reinstallare) |

Dopo l'installazione ci sono i [primi passi](docs/README.md#primi-passi), con una tabella per chi viene da Windows.

Il desktop è KDE Plasma. C'è anche una versione con **GNOME**, separata e più giovane: [ecco cosa cambia](docs/gnome.md).

## Cosa manca

- La prova su altri PC veri: con una scheda AMD, e con il desktop GNOME
- Il controllo della firma degli aggiornamenti, sul PC
- Le lingue oltre a italiano e inglese
- La configurazione per dare una GPU intera a una macchina virtuale

## Piani futuri

| Quando | Che cosa |
|---|---|
| **9 gennaio 2027** | **1.0 RC 2:** un aspetto che ricorda il Mac, la barra come su Windows, e un installatore che aggiorna il PC mentre lavora |
| **6 febbraio 2027** | **1.0 RC 3:** solo correzioni |
| **6 febbraio 2027**, beta | **NeferOS per lavorare e programmare:** un'edizione senza giochi |
| **27 febbraio 2027** | **1.0**, la prima versione completa |
| **Marzo 2027**, beta | **NeferOS con XFCE:** un'edizione leggera, per i PC con qualche anno sulle spalle |

Se per fare le cose bene serve più tempo, una data si sposta. I dettagli, e quello che viene più avanti, stanno nella [pagina dei piani](docs/piani.md).

## Crediti e licenze

- [Bazzite](https://github.com/ublue-os/bazzite) e [image-template](https://github.com/ublue-os/image-template) di Universal Blue, Apache-2.0
- Forme di finestre, menu e pannelli, icone piccole e cursori, e tutte le icone dello stile WhiteSur: [WhiteSur](https://github.com/vinceliuice/WhiteSur-kde) di Vince Liuice, GPL-3.0. I temi Notte e Giorno ne sono una versione modificata, e lo stile WhiteSur lo adatta alla nostra barra, con la [stessa licenza](build_files/aspetto/LICENSE): li crea `build_files/aspetto/tema.py`. Su GNOME i suoi colori vengono da [WhiteSur-gtk-theme](https://github.com/vinceliuice/WhiteSur-gtk-theme), MIT
- Versione GNOME: i colori nascono dai fogli di stile di [GNOME Shell](https://gitlab.gnome.org/GNOME/gnome-shell) e [Dash to Dock](https://github.com/micheleg/dash-to-dock), GPL-2.0-or-later, di [Blur my Shell](https://github.com/aunetx/blur-my-shell), GPL-3.0, e di [adw-gtk3](https://github.com/lassekongo83/adw-gtk3), LGPL-2.1. Li riscrive `gnome/build_files/tema.py`, GPL-3.0-or-later
- Caratteri [Inter](https://github.com/rsms/inter) e [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), OFL-1.1. Sul sito c'è anche [Geologica](https://github.com/googlefonts/geologica), con la stessa licenza
- Guida ai giochi: contiene informazioni di [ProtonDB](https://www.protondb.com), rese disponibili con licenza [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). Anti-cheat da [AreWeAntiCheatYet](https://areweanticheatyet.com), MIT, e correzioni da [umu-protonfixes](https://github.com/Open-Wine-Components/umu-protonfixes), BSD-2-Clause. Il file pubblicato nel ramo `guida` ha la stessa licenza dei dati di ProtonDB
- Sfondi e icone NeferOS di Neferion & Claude AI, CC BY-SA 4.0. Il codice che disegna gli sfondi e la schermata di avvio è in `sfondi/`, i modelli 3D delle icone in `icone/`

Dove non è indicato altro, i file di questo repository sono distribuiti con licenza [Apache-2.0](LICENSE). I programmi inclusi nelle immagini mantengono le proprie licenze: [dove sono i loro sorgenti](docs/progetto.md#sorgenti).

NeferOS è un progetto indipendente. Non è affiliato né approvato da Bazzite, Universal Blue, Fedora o Apple. I marchi citati appartengono ai rispettivi proprietari.

Fatto da Neferion (Massimiliano) & Claude AI.

Vorrei dare un grandissimo ringraziamento speciale e tanti abbraccioni a https://github.com/Delfioh/ Delfioh che è sempre stato il mio ispiratore su tutto, senza di lui questo progetto come tanti altri passati, presenti e futuri non ci sarebbero mai stati e mai esistiti!

Grazie mille Andre ❤️! 
