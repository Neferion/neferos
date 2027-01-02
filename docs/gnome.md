# NeferOS GNOME

**Italiano** · [English](en/gnome.md)

La stessa NeferOS con il desktop GNOME al posto di KDE Plasma. Le due versioni sono separate in tutto: immagini, costruzione, impostazioni e aggiornamenti. In comune hanno i pezzi che non parlano di un desktop: Portale NeferOS, Gaming Center, guida ai giochi, macchine virtuali, icone, sfondi e schermata di avvio. Per quelli vale la [guida generale](README.md). Questa pagina è già aggiornata alla RC 2, in uscita il 9 gennaio 2027.

![Il desktop di NeferOS GNOME, versione Notte: File, terminale con il logo, barra in alto e dock sullo sfondo Dune](gnome.jpg)

> È più giovane della versione KDE, e su un PC vero non è ancora stata provata. Usala in una macchina virtuale, oppure su un disco che puoi cancellare.

## Quale immagine scegliere

| Immagine | Scheda video |
|---|---|
| `neferos-gnome` | AMD, Intel e macchine virtuali |
| `neferos-gnome-nvidia` | Nvidia GTX 16xx e RTX |
| `neferos-gnome-nvidia-legacy` | Nvidia GTX 900 e GTX 10xx |

In una macchina virtuale va usata sempre la prima, anche se il PC che la ospita ha una Nvidia: senza la sua scheda, il driver Nvidia chiude la sessione.

## Provarla

Si installa con la sua [ISO](iso.md), su un disco nuovo o in una [macchina virtuale](macchina-virtuale.md) nuova. L'aspetto è già pronto al primo accesso.

**Non passare a GNOME da un'installazione KDE**, nemmeno da NeferOS KDE: le impostazioni dei due desktop si mescolano nella cartella personale, e Bazzite lo sconsiglia.

### Da Bazzite GNOME

Chi ha già Bazzite con il desktop **GNOME** può passare senza reinstallare. Questi comandi bloccano Bazzite, così resta nel menu di avvio, poi passano a NeferOS e riavviano. Il nome dell'immagine va preso dalla tabella qui sopra.

```bash
sudo ostree admin pin booted
sudo bootc switch ghcr.io/neferion/neferos-gnome:latest
systemctl reboot
```

## Aspetto

- **Barra:** il logo apre il menu del sistema. Accanto c'è il nome dell'app in uso: un clic apre le sue azioni, come *Nuova finestra* ed *Esci*. Data, ora e notifiche stanno in fondo a destra.
- **Dock:** in basso, si nasconde quando una finestra ha bisogno dello spazio. La [barra come su Windows](README.md#barra-come-su-windows) invece c'è solo nella versione KDE. Un diamante d'oro segna le app aperte. L'ultima icona a destra apre la griglia di tutte le app.
- **Notte e Giorno:** si cambiano dalle impostazioni rapide, in alto a destra, con **Stile scuro**. Cambiano insieme barra, menu, app, terminale, icone e sfondo.
- **WhiteSur:** è l'altro stile, con i colori, i pulsanti e le icone dei temi di [Vince Liuice](https://github.com/vinceliuice/WhiteSur-gtk-theme) che ricordano il Mac, chiaro o scuro. Si sceglie nel Portale, in *Aspetto → Stile*, e si torna indietro allo stesso modo. Le app aperte lo prendono quando le riapri.
- **Colore in risalto:** in *Impostazioni → Aspetto* il giallo è l'oro di NeferOS. Con un altro colore si usa quello di GNOME. Con WhiteSur si parte dal blu.
- **Icone sul desktop:** GNOME non ne ha. Quelle che scegli nel Portale, in *Aspetto*, le disegna l'estensione di NeferOS: due clic per aprirle, tasto destro per toglierle. Stanno in colonna a sinistra, e non si spostano. I file che metti nella cartella Scrivania continuano a vedersi solo nel gestore dei file.
- **Panoramica:** tasto Windows, oppure *Attività* nel menu del logo. Per cercare basta premerlo e scrivere.
- **Lingua:** *Impostazioni → Sistema → Regione e lingua*. NeferOS la segue in italiano e in inglese.

Per rimettere tutto com'era all'inizio: `ujust neferos-aspetto iniziale`.

## Comandi

Sono gli stessi della [guida generale](README.md#comandi). Cambia solo questo:

| Comando | Cosa fa |
|---|---|
| `ujust neferos-aspetto notte` | Passa alla versione scura (`giorno` per quella chiara, `notte whitesur` o `giorno whitesur` per l'altro stile, `iniziale` per rimettere barra, dock, colori e sfondo di partenza) |

**Scorciatoie di Windows:** `Windows + E` apre i file, `Windows + I` le impostazioni e `Windows + Maiusc + S` cattura una parte dello schermo. Per chiudere un gioco bloccato c'è *Forza chiusura applicazione*, nel menu del logo.

**Gestione attività:** `Ctrl + Maiusc + Esc` apre Mission Center, ed è una scorciatoia di Bazzite. Se non succede niente, Mission Center non è installato: apri **Gestione attività** dalla griglia delle app e si installa da solo.

## Cosa cambia rispetto a Bazzite GNOME

Le app, le estensioni e le scorciatoie di Bazzite restano tutte, e la costruzione si ferma se ne manca una. Di partenza cambia solo questo:

- Si accendono due estensioni in più: la nostra, `NeferOS`, e Dash to Dock.
- Tre scorciatoie che GNOME lascia libere aprono file, impostazioni e cattura dello schermo, come in Windows.
- **Hot Edge** è installata ma spenta: apre la panoramica quando si tocca il bordo in basso, proprio dove c'è il dock. Si riaccende dal Gestore di estensioni.
- Steam e il Portale di Bazzite non si aprono più da soli per gli utenti creati su NeferOS. Se il tuo l'hai creato con Bazzite, si spengono con `ujust neferos-avvio leggero` e si rimettono con `ujust neferos-avvio completo`.
- Se prima di passare a NeferOS hai già cambiato estensioni o icone del dock, al primo accesso le nostre si aggiungono alle tue. Succede una volta sola: poi decidi tu.
- L'accesso porta alla scrivania e non alla panoramica.
- Con la corrente attaccata il PC resta acceso anche se ti allontani, e lo schermo si spegne lo stesso. Bazzite GNOME dopo un quarto d'ora lo addormenta. Si cambia dal Portale NeferOS, in *Sistema*.

## Limiti noti

- **Schermi 4K con ingrandimento al 125% o 150%:** alcuni giochi possono vedere una risoluzione sbagliata. È un problema di GNOME. Se succede, imposta 100% o 200% in *Impostazioni → Schermi* prima di giocare.
- **Menu globale:** GNOME non lo prevede. Al suo posto c'è il nome dell'app con le sue azioni.
- **Aggiornamento del sistema** di Bazzite è un'app nata per KDE e tiene i suoi colori.

<!-- se: github -->
## Come viene costruita

Tutto quello che è solo di questa versione sta nella cartella `gnome/`, e la costruzione è in `.github/workflows/build-gnome.yml`. I colori non sono scritti a mano: `gnome/build_files/tema.py` legge i fogli di stile di GNOME che sono nell'immagine e li riscrive in blu e oro, così un aggiornamento di GNOME non li lascia indietro.

Alla fine GNOME Shell si accende davvero su uno schermo finto, con tutte le estensioni, di notte e di giorno. Se barra, dock, colori o estensioni non sono al loro posto l'immagine non viene pubblicata.
