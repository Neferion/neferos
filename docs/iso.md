# Installare NeferOS

**Italiano** · [English](en/install.md)

Avvii il PC da una chiavetta, guardi NeferOS senza toccare niente e poi, se vuoi, la installi. L'installatore è quello di Bazzite, con NeferOS al posto di Bazzite. Dalla RC 2, se c'è Internet, si aggiorna mentre la installi.

![La prima pagina dell'installatore, in blu notte e oro: lingua e tastiera sono già in italiano](installatore.jpg)

> La versione attuale è la 1.0 RC 1, e la RC 2 esce il 9 gennaio 2027. Questa guida è già aggiornata alla RC 2: nella ISO attuale manca solo la pagina Internet, che viene prima dell'installatore. In ogni caso, prima di installare fai una copia dei tuoi dati. Se vuoi solo guardarla, puoi farlo in una [macchina virtuale](macchina-virtuale.md).

<!-- se: github -->
Sul sito questa guida ti segue passo per passo, e mostra solo quello che riguarda il tuo PC: **[neferos.org/guida](https://neferos.org/guida/)**

<!-- se: github -->
1. [Quale scegliere](#quale-scegliere)
2. [Scaricare la ISO](#scaricare-la-iso)
3. [Preparare la chiavetta](#preparare-la-chiavetta)
4. [Preparare Windows, se resta](#preparare-windows-se-resta)
5. [Installare su un PC](#installare-su-un-pc)
6. [La schermata blu](#la-schermata-blu)
7. [Primi passi](README.md#primi-passi)

<!-- se: github -->
Se ti serve: [Accanto a Windows](#accanto-a-windows) · [Secure Boot e avvio](#secure-boot-e-avvio) · [Da Bazzite, senza reinstallare](#da-bazzite-senza-reinstallare) · [Tornare indietro](#tornare-indietro)

<!-- passo -->
## Quale scegliere

<!-- qui: scelta -->

<!-- se: github -->
| Scheda video | Desktop KDE | Desktop GNOME |
|---|---|---|
| Nvidia GTX 16xx e RTX | `neferos-nvidia` | `neferos-gnome-nvidia` |
| Nvidia GTX 900 e GTX 10xx | `neferos-nvidia-legacy` | `neferos-gnome-nvidia-legacy` |
| AMD, Intel e macchine virtuali | `neferos` | `neferos-gnome` |

Non sai quale desktop prendere? **KDE**: è quello su cui NeferOS è nata ed è il più provato. [GNOME](gnome.md) è appena arrivata.

Non sai che scheda video hai? In Windows premi `Ctrl + Maiusc + Esc`, apri *Prestazioni* e poi *GPU*: il nome è in alto a destra.

Se la scheda del PC non è quella giusta per la ISO, un avviso compare prima di installare. Puoi anche andare avanti: l'edizione giusta arriva mentre si installa, se c'è Internet, o con il primo aggiornamento. I processori AMD e Intel usano la stessa immagine.

<!-- passo -->
## Scaricare la ISO

<!-- qui: scarica -->

<!-- se: github -->
Si scarica dal sito, senza account: **[neferos.org/scarica](https://neferos.org/scarica/)**. Scegli scheda video e desktop, e premi *Scarica la ISO*. Pesa 7-9 GB.

<!-- se: github -->
Lì ci sono anche il giorno in cui è stata fatta e l'impronta SHA-256. Per controllare che il file sia arrivato intero, in PowerShell scrivi `Get-FileHash` e il nome del file.

Quello che è uscito dopo quel giorno arriva mentre la installi, se c'è Internet, o con il primo aggiornamento.

<!-- se: github -->
Ogni ISO, prima di finire sul sito, viene provata davvero: in un PC virtuale con Secure Boot acceso si installa, si riavvia e arriva al desktop.

<!-- passo -->
## Preparare la chiavetta

Serve da almeno 16 GB, e tutto quello che contiene viene cancellato. Si scrive con Fedora Media Writer. Da Windows, in un terminale:

```
winget install Fedora.FedoraMediaWriter
```

Da NeferOS lo trovi in **Bazaar**. Da un altro Linux con Flatpak:

```
flatpak install flathub org.fedoraproject.MediaWriter
```

Aprilo, scegli *Seleziona file .iso*, poi la ISO e la chiavetta. I dischi interni non compaiono, ma quelli USB esterni sì: se ne hai uno collegato, staccalo prima.

<!-- passo -->
## Preparare Windows, se resta

NeferOS e Windows possono stare sullo stesso PC. **Meglio su due dischi:** ognuno ha il suo avvio, e se un giorno ne togli uno l'altro parte lo stesso. Va bene anche un disco solo, diviso in due.

<!-- qui: windows -->

<!-- se: windows -->
I comandi vanno in un terminale avviato come amministratore.

<!-- se: windows -->
1. **Copia i dati a cui tieni** su un altro disco.
2. **Salva la chiave di ripristino di BitLocker.** Windows 11 può aver cifrato il disco da solo, anche se non l'hai chiesto: per saperlo c'è `manage-bde -status`. La chiave di solito è nel tuo account Microsoft, su [aka.ms/myrecoverykey](https://aka.ms/myrecoverykey). Se il PC è dell'azienda, ce l'ha chi lo gestisce. BitLocker può restare acceso.
3. **Spegni l'avvio rapido** con `powercfg /h off`. Se resta acceso Windows non si spegne mai del tutto, e da NeferOS i suoi dischi possono non aprirsi.
4. **Con due dischi, guarda da quale parte Windows.** <!-- se: due dischi --> A volte il suo avvio sta su un disco diverso da C:, e se cancelli quello Windows non si accende più. In PowerShell:
   ```
   Get-Disk | Format-Table Number, FriendlyName, Size, IsBoot, IsSystem
   ```
   Il disco per NeferOS deve avere `False` in tutte e due le ultime colonne. Se sotto `IsSystem` c'è `True` l'avvio di Windows è lì: prima di installare va spostato sul disco di Windows.
5. **Con un disco solo, fai spazio:** <!-- se: un disco --> apri `diskmgmt.msc`, tasto destro su C:, *Riduci volume*. Servono almeno 64 GB, cioè 65536 MB, ma con i giochi stai largo. Lo spazio che si libera lascialo vuoto, *Non allocata*.

<!-- passo -->
## Installare su un PC

<!-- qui: telefono -->

> *Utilizza l'intero disco* cancella **tutto** quello che c'è sul disco che scegli. Prima fai una copia dei dati. Se sul PC c'è Windows e vuoi tenerlo, prima [preparalo](#preparare-windows-se-resta).

Servono almeno 64 GB, e per giocare molti di più. Se lo spazio non basta l'installatore lo dice subito, prima di cancellare qualcosa.

1. Accendi il PC dalla chiavetta. Il tasto per scegliere da dove partire cambia con la scheda madre: di solito è F8, F11 o F12.
2. Scegli **Avvia NeferOS**. Se lo schermo resta nero, riprova con **Avvia con la grafica di base**.
3. Nella finestra di benvenuto premi **Installa NeferOS**. Per avere tutto in inglese premi prima **English**: la scrivania riparte in pochi secondi, e cambia anche la tastiera.
4. **Internet**, dalla RC 2: con il cavo collegato premi *Continua*. Senza cavo scegli la tua rete Wi-Fi e scrivi la password: resta salvata nel PC, per tutti gli utenti. Così gli aggiornamenti arrivano mentre si installa, e al primo avvio il PC è già a posto. Puoi anche andare avanti senza Internet. Se il portatile va a batteria te lo dice qui: collega il caricatore.
5. **Benvenuto:** lingua e tastiera sono già in italiano.
6. **Data e ora:** con la rete collegata il fuso orario giusto si trova da solo. Se no, si sceglie *Europe* e *Rome*.
7. **Metodo di installazione:** se il PC ha più dischi, l'installatore non ne sceglie nessuno. Premi *Cambia destinazione* e spunta **solo** quello per NeferOS: lo riconosci da nome, dimensione e sistema già installato, che è scritto accanto. Poi:
   - **Se Windows è su un altro disco** <!-- se: due dischi --> scegli *Utilizza l'intero disco*. Quello di Windows può restare collegato: l'installatore non lo tocca, e se lo vede mette d'accordo l'ora.
   - **Se Windows è lì, e resta,** <!-- se: un disco --> l'installatore lo vede e propone già *Condividi il disco con altri sistemi operativi*. Lascia così: *Utilizza l'intero disco* cancellerebbe anche Windows.
   - **Se Windows non c'è, o lo cancelli,** <!-- se: senza windows --> scegli *Utilizza l'intero disco*.
8. **Configurazione dello storage:** *Cifra i miei dati* chiede una password a ogni accensione, dentro l'eclisse. Il primo avvio la chiede due volte, perché il PC si prepara e riparte da solo. È facoltativo, e se la dimentichi i dati sono persi.
9. **Creare account:** nome utente e password.
10. **Verifica e installa:** ricontrolla il disco, poi premi il pulsante in basso, **Cancella i dati e installa** o **Installa**. In fondo alla finestra vedi che cosa sta facendo, quanto manca e la console con tutto quello che succede. Può volerci anche più di mezz'ora: fa tutto da sola. Dalla RC 2 gli aggiornamenti arrivano per ultimi: se hai fretta premi *Salta gli aggiornamenti*, e li prende dopo.
11. Quando ha finito premi **Riavvio**, e togli la chiavetta quando lo schermo si spegne.

![La pagina Internet: l'elenco delle reti Wi-Fi, e in fondo il pulsante per continuare senza](internet.jpg)

![L'installatore mentre copia NeferOS: la percentuale, il tempo che manca e la console](installazione.jpg)

**Se si ferma**, lo stesso riquadro dice che cosa è successo e che cosa fare. *Copia tutto* copia la console, da incollare quando chiedi aiuto.

<!-- passo -->
## La schermata blu

Al primo riavvio compare una schermata blu, ed **è normale**: il PC chiede se ti fidi della chiave di Bazzite, che serve a partire con Secure Boot. Succede una volta sola.

1. Con la freccia in giù scegli **Enroll MOK** e premi Invio.
2. Scegli **Continue**, poi **Yes**.
3. Scrivi la password `universalblue` e premi Invio. Mentre scrivi non si vede niente: è giusto così.
4. Scegli **Reboot**.

Se premi *Continue boot* per sbaglio e poi NeferOS non parte, spegni Secure Boot nelle impostazioni UEFI, avvia NeferOS e lancia `ujust enroll-secure-boot-key`. Al riavvio ritrovi la schermata blu: fai i passi giusti, poi riaccendi Secure Boot.

<!-- se: github -->
Adesso NeferOS è tua. Il settimo passo è cominciare a usarla: i [primi passi](README.md#primi-passi).

<!-- passo: README.md#primi-passi -->

## Accanto a Windows

Come si mettono sullo stesso PC è nei passi qui sopra: prima si [prepara Windows](#preparare-windows-se-resta), poi si [installa](#installare-su-un-pc). Qui c'è come convivono.

Quando accendi il PC un menu chiede che cosa avviare: scegli con le frecce e premi Invio. Se per 10 secondi non tocchi niente parte NeferOS.

![Il menu all'accensione: NeferOS, Windows, e la voce per le versioni precedenti e il BIOS](accensione.jpg)

Compare da solo se Windows è sul PC e il suo disco non è cifrato con BitLocker. Dal Portale, in *Sistema*, lo accendi e lo spegni, e scegli quanto aspetta e chi parte da solo: NeferOS, Windows o quello dell'ultima volta. Se hai appena collegato un disco con Windows e nel menu non c'è, sempre dal Portale, in *Aiuto*, lo cerchi con un pulsante.

Da NeferOS puoi anche andarci direttamente: cerca **Riavvia in Windows** fra i programmi. Vale una volta sola, e a quella dopo si torna al solito.

![A sinistra «Riavvia in Windows» cercato fra i programmi, a destra la domanda prima di riavviare](windows.jpg)

- **Con BitLocker acceso** usa *Riavvia in Windows*. Dal menu si può, ma Windows chiede ogni volta la chiave di ripristino, e per questo resta spento finché non lo accendi tu.
- **Se un gioco con l'anti-cheat non parte**, riavvia e passa da *Riavvia in Windows*: così ad aprirlo è la scheda madre, come su un PC con Windows da solo. È successo con Battlefield 6.
- **Il menu di avvio della scheda madre** funziona sempre, è lo stesso della chiavetta. NeferOS lì si chiama *Bazzite*, perché l'avvio è il suo.
- **L'ora** la mette d'accordo l'installatore, se vede Windows. Se in Windows è sbagliata, apri il Portale e in *Sistema* accendi *Ora giusta anche in Windows*.
- **Se riparte sempre Windows**, per esempio dopo un suo aggiornamento grosso, nelle impostazioni UEFI rimetti *Bazzite* al primo posto.
- **Se reinstalli Windows**, prima scollega il disco di NeferOS, se è un altro.

Il menu è stato provato con un Windows 11 vero, su un altro disco e con Secure Boot acceso: apre tutti e due. Il disco diviso e BitLocker li prova GitHub: le partizioni di Windows e il suo avvio restano identici, byte per byte. Lì però quello che si avvia è un programma che gli somiglia, non un Windows vero: la copia dei dati falla comunque.

### Se vuoi togliere NeferOS

Quello che hai salvato in NeferOS si perde: prima copialo.

1. In Windows, da un terminale avviato come amministratore, rimetti Windows al primo posto. Poi riavvia, e controlla che parta lui:
   ```
   bcdedit /set "{fwbootmgr}" displayorder "{bootmgr}" /addfirst
   ```
2. Apri `diskmgmt.msc` ed elimina le partizioni di NeferOS. Con un disco solo sono le due subito dopo C:, una da 2 GB e una grande. La *Partizione di sistema EFI* e quella di *ripristino* servono a Windows: lasciale stare.
3. Tasto destro su C:, *Estendi volume*, e Windows si riprende lo spazio.

## Secure Boot e avvio

- **Accendere Secure Boot più tardi:** registra prima la chiave di Bazzite con `ujust enroll-secure-boot-key`, altrimenti il sistema non parte. La password chiesta al riavvio è `universalblue`.
- **NeferOS non compare più all'avvio:** riparti dalla chiavetta e scegli **Ripara l'avvio**. È uno strumento di Bazzite ancora in prova.

## Da Bazzite, senza reinstallare

Chi ha già [Bazzite](https://bazzite.gg) con lo stesso desktop può passare a NeferOS con un comando. I tuoi file, i programmi e le impostazioni restano al loro posto. Qui sotto c'è la versione KDE; per GNOME i passi sono [nella sua pagina](gnome.md#da-bazzite-gnome).

1. Blocca Bazzite, così resta nel menu di avvio anche dopo gli aggiornamenti:
   ```bash
   sudo ostree admin pin booted
   ```
2. Passa a NeferOS e riavvia. Al posto di `neferos-nvidia` va scritto il nome giusto per la tua scheda, dalla [tabella](#quale-scegliere):
   ```bash
   sudo bootc switch ghcr.io/neferion/neferos-nvidia:latest
   systemctl reboot
   ```
3. Applica l'aspetto, poi esci dalla sessione e rientra:
   ```bash
   ujust neferos-aspetto
   ```

`latest` è il canale stabile: si aggiorna ogni sabato, e solo con una versione che ha superato le prove. Con `testing` al suo posto le novità arrivano appena sono pronte, e ogni tanto qualcosa può non andare. Si cambia quando vuoi dal Portale, in *Aggiornamenti*, alla voce *Canale*.

## Tornare indietro

I file personali restano dove sono, in tutti i casi.

**Alla versione precedente, se un aggiornamento va storto.** Resta sul disco dopo ogni aggiornamento. Se il PC si accende, apri il Portale, *Aggiornamenti*, e premi *Torna indietro*. Se non si accende più, sta nel menu di avvio.

1. Riavvia, e scegli quella precedente:
   - **Se all'accensione compare «Che cosa avvio?»**, scegli *Versioni precedenti e BIOS*, poi *NeferOS precedente*.
   - **Se non compare**, l'elenco dei sistemi resta sullo schermo **un secondo solo**: premi subito la freccia in giù, e si ferma. Scegli la voce che finisce con `(ostree:1)`.
2. Se è quella buona, rendila la principale, altrimenti al prossimo riavvio torna l'altra:
   ```bash
   rpm-ostree rollback
   ```

**A Bazzite, per una volta.** Nell'elenco dei sistemi c'è ancora la sua voce, se l'hai bloccata prima di passare a NeferOS. Senza blocco sparisce dopo un paio di aggiornamenti. Se all'accensione compare «Che cosa avvio?», all'elenco completo ci arrivi con `Esc`.

**A Bazzite, per sempre.**

```bash
sudo bootc switch ghcr.io/ublue-os/bazzite:stable
systemctl reboot
```

Con una Nvidia, al posto di `bazzite` va scritto `bazzite-nvidia-open` (GTX 16xx e RTX) oppure `bazzite-nvidia` (GTX 900 e GTX 10xx).
