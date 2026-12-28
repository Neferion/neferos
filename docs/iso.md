# Installare NeferOS

Avvii il PC da una chiavetta, guardi NeferOS senza toccare niente e poi, se vuoi, la installi. L'installatore è quello di Bazzite, con NeferOS al posto di Bazzite.

![La prima pagina dell'installatore, in blu notte e oro: lingua e tastiera sono già in italiano](installatore.jpg)

> NeferOS è sperimentale: installala su un disco che puoi cancellare. Se vuoi solo guardarla, puoi farlo in una [macchina virtuale](macchina-virtuale.md).

- [Quale scegliere](#quale-scegliere)
- [Scaricare la ISO](#scaricare-la-iso)
- [Preparare la chiavetta](#preparare-la-chiavetta)
- [Installare su un PC](#installare-su-un-pc)
- [Dopo l'installazione](#dopo-linstallazione)
- [Da Bazzite, senza reinstallare](#da-bazzite-senza-reinstallare)
- [Tornare indietro](#tornare-indietro)

## Quale scegliere

| Scheda video | Desktop KDE | Desktop GNOME |
|---|---|---|
| Nvidia GTX 16xx e RTX | `neferos-nvidia` | `neferos-gnome-nvidia` |
| Nvidia GTX 900 e GTX 10xx | `neferos-nvidia-legacy` | `neferos-gnome-nvidia-legacy` |
| AMD, Intel e macchine virtuali | `neferos` | `neferos-gnome` |

Non sai quale desktop prendere? **KDE**: è quello su cui NeferOS è nata ed è il più provato. [GNOME](gnome.md) è appena arrivata.

Se la scheda del PC non è quella giusta per la ISO, un avviso compare prima di installare. I processori AMD e Intel usano la stessa immagine.

## Scaricare la ISO

Le ISO pesano 7-9 GB. Per scaricarle serve un account GitHub, e GitHub le tiene per 14 giorni.

1. Entra in GitHub, poi apri quella che ti serve. Queste restano fino all'11 gennaio 2027:
   - [`neferos-nvidia`](https://github.com/Neferion/neferos/actions/runs/52215084032)
   - [`neferos`](https://github.com/Neferion/neferos/actions/runs/52204827992)
   - [`neferos-gnome`](https://github.com/Neferion/neferos/actions/runs/52215089512)
   - [`neferos-gnome-nvidia`](https://github.com/Neferion/neferos/actions/runs/52215094553)
2. In fondo alla pagina, sotto *Artifacts*, clicca sul nome che finisce con `.iso`.

Sono del 28 dicembre: quello che è uscito dopo arriva da solo, con il primo aggiornamento.

Accanto al nome c'è l'impronta SHA-256. Per controllare che il file sia arrivato intero, in PowerShell: `Get-FileHash` seguito dal nome del file.

La spunta verde accanto al titolo vuol dire che GitHub l'ha provata davvero: in un PC virtuale con Secure Boot acceso l'ha installata, ha riavviato ed è entrato nel desktop.

**Manca la tua, o è scaduta?** Chi può modificare il progetto ne fa una nuova da [Costruisci le ISO](https://github.com/Neferion/neferos/actions/workflows/iso.yml), con **Run workflow**. Costruzione e prova insieme durano da una a due ore, e la nuova compare nell'elenco con il suo nome.

## Preparare la chiavetta

Serve da almeno 16 GB, e tutto quello che contiene viene cancellato. Da Windows, in un terminale:

```
winget install Fedora.FedoraMediaWriter
```

Apri Fedora Media Writer, scegli *Select .iso file*, poi la ISO e la chiavetta.

## Installare su un PC

> L'installazione cancella **tutto** il disco che scegli. Prima fai una copia dei dati. Se puoi, scollega gli altri dischi, per esempio quello di Windows: così non si può sbagliare.

Serve un disco da almeno 64 GB, e per giocare molto di più. Se lo spazio non basta l'installatore lo dice subito, prima di cancellare qualcosa.

**Se su quel PC c'è Windows con BitLocker**, salva prima la chiave di ripristino: cambiare Secure Boot o l'ordine di avvio può farla chiedere. Per saperlo, in un terminale di Windows avviato come amministratore: `manage-bde -status`.

1. Accendi il PC dalla chiavetta. Il tasto per scegliere da dove partire cambia con la scheda madre: di solito è F8, F11 o F12.
2. Scegli **Avvia NeferOS**. Se lo schermo resta nero, riprova con **Avvia NeferOS con la grafica di base**.
3. Nella finestra di benvenuto premi **Installa NeferOS**.
4. **Benvenuto:** lingua e tastiera sono già in italiano.
5. **Data e ora:** con la rete collegata il fuso orario giusto si trova da solo. Se no, si sceglie *Europe* e *Rome*.
6. **Metodo di installazione:** se il PC ha più dischi, l'installatore non ne sceglie nessuno. Premi *Cambia destinazione* e spunta **solo** quello che vuoi cancellare: lo riconosci da nome, dimensione e sistema già installato, che è scritto accanto.
7. **Configurazione dello storage:** *Cifra i miei dati* chiede una password a ogni accensione, dentro l'eclisse. Il primo avvio la chiede due volte, perché il PC si prepara e riparte da solo. È facoltativo, e se la dimentichi i dati sono persi.
8. **Creare account:** nome utente e password.
9. **Verifica e installa:** ricontrolla il disco, poi premi **Cancella i dati e installa**. In fondo alla finestra vedi che cosa sta facendo, quanto manca e la console con tutto quello che succede. Può volerci anche più di mezz'ora: fa tutto da sola.
10. Quando ha finito premi **Riavvio**, e togli la chiavetta quando lo schermo si spegne.

![L'installatore mentre copia NeferOS: la percentuale, il tempo che manca e la console](installazione.jpg)

**Se si ferma**, lo stesso riquadro dice che cosa è successo e che cosa fare. *Copia tutto* copia la console, da incollare quando chiedi aiuto.

### La schermata blu

Al primo riavvio compare una schermata blu, ed **è normale**: il PC chiede se ti fidi della chiave di Bazzite, che serve a partire con Secure Boot. Succede una volta sola.

1. Con la freccia in giù scegli **Enroll MOK** e premi Invio.
2. Scegli **Continue**, poi **Yes**.
3. Scrivi la password `universalblue` e premi Invio. Mentre scrivi non si vede niente: è giusto così.
4. Scegli **Reboot**.

Se premi *Continue boot* per sbaglio e poi NeferOS non parte, spegni Secure Boot nelle impostazioni UEFI, avvia NeferOS e lancia `ujust enroll-secure-boot-key`. Al riavvio ritrovi la schermata blu: fai i passi giusti, poi riaccendi Secure Boot.

## Dopo l'installazione

Per cominciare a giocare ci sono i [primi passi](README.md#primi-passi).

- **Scegliere tra NeferOS e Windows:** dal menu di avvio della scheda madre, lo stesso che hai usato per la chiavetta. Lì NeferOS si chiama *Bazzite*, perché l'avvio è il suo.
- **Accendere Secure Boot più tardi:** registra prima la chiave di Bazzite con `ujust enroll-secure-boot-key`, altrimenti il sistema non parte. La password chiesta al riavvio è `universalblue`.
- **Windows su un altro disco segna l'ora sbagliata:** `timedatectl set-local-rtc 1` in NeferOS, poi riavvia.
- **NeferOS non compare più all'avvio:** riparti dalla chiavetta e scegli **Ripara l'avvio**. È uno strumento di Bazzite ancora in prova.

## Da Bazzite, senza reinstallare

Chi ha già [Bazzite](https://bazzite.gg) con lo stesso desktop può passare a NeferOS con un comando. I tuoi file, i programmi e le impostazioni restano al loro posto. Qui sotto c'è la versione KDE; per GNOME i passi sono [nella sua pagina](gnome.md#da-bazzite-gnome).

1. Blocca Bazzite, così resta nel menu di avvio anche dopo gli aggiornamenti:
   ```bash
   sudo ostree admin pin booted
   ```
2. Passa a NeferOS e riavvia. Al posto di `neferos-nvidia` va scritto il nome giusto per la tua scheda, dalla [tabella](#quale-scegliere):
   ```bash
   sudo bootc switch ghcr.io/neferion/neferos-nvidia:testing
   systemctl reboot
   ```
3. Applica l'aspetto, poi esci dalla sessione e rientra:
   ```bash
   ujust neferos-aspetto
   ```

`testing` è il canale di prova, e per ora è l'unico aggiornato. In `latest` c'è ancora la prima versione, senza Gaming Center e senza guida ai giochi: arriverà il resto dopo la prova su un PC vero.

## Tornare indietro

I file personali restano dove sono, in tutti i casi.

**Alla versione di prima, se un aggiornamento va storto.** Dopo ogni aggiornamento la versione precedente resta nel menu di avvio.

1. Riavvia. L'elenco dei sistemi resta sullo schermo **un secondo solo**: appena compare premi la freccia in giù, e si ferma.
2. Scegli la voce che finisce con `(ostree:1)`.
3. Se è quella buona, rendila la principale, altrimenti al prossimo riavvio torna l'altra:
   ```bash
   rpm-ostree rollback
   ```

**A Bazzite, per una volta.** Nello stesso elenco c'è la sua voce, se l'hai bloccata prima di passare a NeferOS. Senza blocco sparisce dopo un paio di aggiornamenti.

**A Bazzite, per sempre.**

```bash
sudo bootc switch ghcr.io/ublue-os/bazzite:stable
systemctl reboot
```

Con una Nvidia, al posto di `bazzite` va scritto `bazzite-nvidia-open` (GTX 16xx e RTX) oppure `bazzite-nvidia` (GTX 900 e GTX 10xx).
