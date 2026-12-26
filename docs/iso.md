# Installare NeferOS da una ISO

Avvii dalla chiavetta, guardi NeferOS senza toccare niente e poi, se vuoi, la installi. L'installatore è quello di Bazzite, con NeferOS al posto di Bazzite.

![La prima pagina dell'installatore, in blu notte e oro: lingua e tastiera sono già in italiano](installatore.jpg)

- [Quale scegliere](#quale-scegliere)
- [Scaricarla](#scaricarla)
- [Preparare la chiavetta](#preparare-la-chiavetta)
- [Installare su un PC](#installare-su-un-pc)
- [In una macchina virtuale](#in-una-macchina-virtuale)
- [Dopo l'installazione](#dopo-linstallazione)
- [Come è fatta](#come-è-fatta)

## Quale scegliere

| Scheda video | Desktop KDE | Desktop GNOME |
|---|---|---|
| Nvidia GTX 16xx e RTX | `neferos-nvidia` | `neferos-gnome-nvidia` |
| Nvidia GTX 900 e GTX 10xx | `neferos-nvidia-legacy` | `neferos-gnome-nvidia-legacy` |
| AMD, Intel e macchine virtuali | `neferos` | `neferos-gnome` |

Se la scheda del PC non è quella giusta per la ISO, un avviso compare prima di installare.

## Scaricarla

Le ISO pesano 7-9 GB e GitHub le tiene per 14 giorni. Serve un account GitHub.

1. Entra in GitHub e apri [Costruisci le ISO](https://github.com/Neferion/neferos/actions/workflows/iso.yml).
2. Apri la riga più recente con la spunta verde.
3. In fondo alla pagina, sotto *Artifacts*, clicca sul nome della ISO.

La spunta verde vuol dire che GitHub l'ha provata davvero: in un PC virtuale con Secure Boot acceso l'ha installata, ha riavviato ed è entrato nel desktop.

**Farne una nuova.** Nella stessa pagina, chi può modificare il progetto preme **Run workflow** e sceglie quale ISO e quale canale. Costruzione e prova insieme durano da una a due ore.

## Preparare la chiavetta

Serve da almeno 16 GB, e tutto quello che contiene viene cancellato. Da Windows, in un terminale:

```
winget install Fedora.FedoraMediaWriter
```

Apri Fedora Media Writer, scegli *Select .iso file*, poi la ISO e la chiavetta.

## Installare su un PC

> L'installazione cancella **tutto** il disco che scegli. Prima fai una copia dei dati. Se puoi, scollega gli altri dischi, per esempio quello di Windows: così non si può sbagliare.

1. Accendi il PC dalla chiavetta. Il tasto per scegliere da dove partire cambia con la scheda madre: di solito è F8, F11 o F12.
2. Scegli **Avvia NeferOS**. Se lo schermo resta nero, riprova con **Avvia NeferOS con la grafica di base**.
3. Nella finestra di benvenuto premi **Installa NeferOS**.
4. **Benvenuto:** lingua e tastiera sono già in italiano.
5. **Data e ora:** con la rete collegata il fuso orario giusto si trova da solo. Se no, si sceglie *Europe* e *Rome*.
6. **Metodo di installazione:** se il PC ha più dischi, l'installatore non ne sceglie nessuno. Premi *Cambia destinazione* e spunta **solo** quello che vuoi cancellare: lo riconosci da nome, dimensione e sistema già installato, che è scritto accanto.
7. **Configurazione dello storage:** *Cifra i miei dati* chiede una password a ogni accensione. È facoltativo, e se la dimentichi i dati sono persi.
8. **Creare account:** nome utente e password.
9. **Verifica e installa:** ricontrolla il disco, poi premi **Cancella i dati e installa**. Può volerci anche più di mezz'ora, e per quasi tutto il tempo la scritta con i GB resta ferma: non si è bloccata.
10. Verso la fine compare una finestra che spiega la schermata blu: premi **Ho capito**, o l'installazione resta lì ad aspettare. Poi **Riavvio**, e togli la chiavetta.

**La schermata blu al riavvio è normale.** Il PC chiede se ti fidi della chiave di Bazzite, che serve a partire con Secure Boot. Con le frecce scendi su **Enroll MOK**, poi **Continue**, poi **Yes**. Scrivi la password `universalblue` e scegli **Reboot**. Compare una volta sola.

Se premi *Continue boot* per sbaglio e poi NeferOS non parte, spegni Secure Boot nelle impostazioni UEFI, avvia NeferOS e lancia `ujust enroll-secure-boot-key`. Al riavvio ritrovi la schermata blu: fai i passi giusti, poi riaccendi Secure Boot.

## In una macchina virtuale

Usa sempre la ISO senza `nvidia` nel nome, anche se il PC che la ospita ha una Nvidia. Le impostazioni per VMware sono nella [guida](README.md#prova-in-una-macchina-virtuale): contano UEFI, disco SCSI e almeno 8 GB di memoria. Poi i passi sono gli stessi, con la ISO nel lettore CD al posto della chiavetta.

## Dopo l'installazione

- **Aggiornamenti:** arrivano da soli, dal canale scelto quando la ISO è stata costruita. Per passare da quello di prova, `testing`, a quello stabile basta un comando, con il nome dell'immagine del PC:
  ```bash
  sudo bootc switch ghcr.io/neferion/neferos-nvidia:latest
  ```
  La versione GNOME per ora è solo in `testing`.
- **Scegliere tra NeferOS e Windows:** dal menu di avvio della scheda madre, lo stesso che hai usato per la chiavetta. Lì NeferOS si chiama *Bazzite*, perché l'avvio è il suo.
- **Windows su un altro disco segna l'ora sbagliata:** `timedatectl set-local-rtc 1` in NeferOS, poi riavvia.
- **NeferOS non compare più all'avvio:** riparti dalla chiavetta e scegli **Ripara l'avvio**. È uno strumento di Bazzite ancora in prova.

## Come è fatta

La costruzione è in `.github/workflows/iso.yml` e i pezzi sono nella cartella `iso/`. Il workflow scarica l'installatore di Bazzite a una versione fissa, `iso/adatta.py` ci mette nomi, testi in italiano e colori, poi `iso/prova.py` lo usa come farebbe una persona: guarda lo schermo, clicca e scrive. Se Bazzite cambia uno dei pezzi da adattare, la costruzione si ferma invece di fare una ISO a metà.

Le immagini di NeferOS non vengono toccate: la ISO prende quelle già pubblicate.
