# Guida a NeferOS

- [Prova in una macchina virtuale](#prova-in-una-macchina-virtuale)
- [Prova su un PC](#prova-su-un-pc)
- [Comandi](#comandi)
- [Cosa controllare](#cosa-controllare)
- [Problemi noti](#problemi-noti)
- [Come viene costruita](#come-viene-costruita)
- [Prima di distribuirla](#prima-di-distribuirla)

## Prova in una macchina virtuale

Impostazioni per VMware Workstation Pro, versione 26H2 o successiva:

| Voce | Valore |
|---|---|
| Installazione | *I will install the operating system later* |
| Sistema | Linux, Fedora 64-bit |
| CPU e RAM | 8 core, 16 GB (minimo 8 GB) |
| Disco | 100 GB, tipo **SCSI** e non NVMe (vedi sotto) |
| Firmware | UEFI, Secure Boot disattivato (vedi sotto) |
| Display | *Accelerate 3D graphics* attivo |

**Impostare UEFI.** Con *Fedora 64-bit* VMware può non mostrare la scelta del firmware, o lasciarla grigia. In quel caso va scritta a mano, prima di installare:

1. Crea la macchina senza accenderla e chiudi VMware.
2. Apri con un editor di testo il file `.vmx` nella cartella della macchina e fai in modo che contenga queste righe, una volta sola:
   ```
   firmware = "efi"
   uefi.secureBoot.enabled = "FALSE"
   ```
3. Se la macchina era già stata accesa, elimina anche il file `.nvram` nella stessa cartella.

**Scegliere il disco.** VMware può proporre NVMe come tipo consigliato: scegli **SCSI**. Con il disco NVMe virtuale l'installazione può fermarsi per circa 30 secondi alla volta e sembrare bloccata. A macchina spenta, controlla poi che il file `.vmx` contenga questa riga, una volta sola:

```
scsi0.virtualDev = "pvscsi"
```

**Installare e passare a NeferOS:**

1. Installa Bazzite: desktop, GPU AMD/Intel, KDE, senza Steam Gaming Mode.
2. Se al riavvio appare una schermata blu, scegli **Enroll MOK → Continue → Yes**. La password è `universalblue`.
3. Spegni la macchina e crea uno snapshot.
4. Passa a NeferOS e riavvia:
   ```bash
   sudo bootc switch ghcr.io/neferion/neferos:latest
   systemctl reboot
   ```
5. Applica l'aspetto, poi esci dalla sessione e rientra:
   ```bash
   ujust neferos-aspetto
   ```

In una macchina virtuale non si possono valutare driver Nvidia, prestazioni nei giochi, anti-cheat e V-Cache.

## Prova su un PC

1. Installa Bazzite su un disco separato, nella versione KDE adatta alla scheda video.
2. Per usare Secure Boot, registra la chiave di Bazzite **prima** di attivarlo nel BIOS, altrimenti il sistema non parte:
   ```bash
   ujust enroll-secure-boot-key
   ```
   La password richiesta al riavvio è `universalblue`.
3. Passa all'immagine giusta e riavvia. Per esempio, con una Nvidia RTX:
   ```bash
   sudo bootc switch ghcr.io/neferion/neferos-nvidia:latest
   systemctl reboot
   ```
4. Applica l'aspetto con `ujust neferos-aspetto`, poi esci dalla sessione e rientra.

**Per tornare indietro:** scegli la voce precedente nel menu di avvio, oppure esegui `sudo bootc rollback` e riavvia.

## Comandi

| Comando | Cosa fa |
|---|---|
| `ujust neferos-aspetto` | Applica barra in alto e dock all'utente attuale |
| `ujust neferos-virt on` | Accende le macchine virtuali (`off` per spegnerle, `stato` per controllare) |
| `ujust neferos-x3d cache` | Preferisce i core con più cache fino al riavvio (`frequency` per l'opposto) |
| `ujust neferos-rapporto` | Mostra un riassunto del sistema, utile per segnalare un problema |
| `ujust check-anticheat` | Controllo di Bazzite per i giochi con Easy Anti-Cheat v2 |

Per avviare un gioco sui core con la V-Cache, nelle opzioni di avvio di Steam:

```
neferos-game %command%
```

Un gioco che usa più di 8 core può andare peggio: conviene misurare con e senza.

## Cosa controllare

- [ ] Barra in alto, dock e menu globale
- [ ] Pulsanti delle finestre a sinistra: chiudi, riduci, ingrandisci
- [ ] Un nuovo utente trova barra e dock già pronti
- [ ] Sospensione e ripresa
- [ ] Solo su PC: driver video, un gioco con e senza `neferos-game`, `ujust check-anticheat`
- [ ] Solo su PC: una macchina virtuale Windows 11 e una Linux

## Problemi noti

- **In VMware compare solo l'avvio da rete:** la macchina è in modalità BIOS, oppure la ISO non è collegata. Controlla il firmware e *Connect at power on* nel lettore CD.
- **In VMware l'installazione sembra ferma su *layers needed*:** apri un terminale ed esegui `journalctl -k -g polled`. Se compaiono righe con `timeout, completion polled`, la causa è il disco NVMe virtuale: usa un disco SCSI con `pvscsi`.
- **L'installer di Bazzite resta nero:** riavvia e scegli *Basic Graphics Mode*.
- **In VMware lo schermo diventa nero dopo aver bloccato Windows o dopo una richiesta UAC:** usa *Suspend* e poi *Resume*.
- **In VMware la memoria cresce senza fermarsi:** spegni la macchina e disattiva *Accelerate 3D graphics*.
- **Il menu globale non compare in alcune app:** funziona con le app KDE e Qt, mentre molte app GTK ed Electron non lo supportano.
- **App GTK e Flatpak con aspetto diverso:** il tema non le copre ancora.

## Come viene costruita

GitHub Actions costruisce le tre immagini a ogni modifica e due volte a settimana, per seguire gli aggiornamenti di Bazzite. La build si ferma se cambia il kernel o se manca un pezzo del tema.

| Percorso | Contenuto |
|---|---|
| `Containerfile` | Punto di partenza della build |
| `build_files/` | Script eseguiti durante la build |
| `system_files/` | File copiati nel sistema: tema, comandi, configurazioni |
| `.github/workflows/build.yml` | Elenco delle immagini e pubblicazione |
| `neferos.env` | Impostazioni del progetto |

Per farne una propria versione: copia il repository, scrivi il tuo nome utente GitHub in minuscolo in `neferos.env` e avvia **Costruisci NeferOS** dalla scheda Actions.

### Firma

Serve a chi installa l'immagine per verificarne la provenienza.

1. Installa [cosign](https://github.com/sigstore/cosign) ed esegui `COSIGN_PASSWORD="" cosign generate-key-pair` nella cartella del progetto.
2. Copia il contenuto di `cosign.key` in *Settings → Secrets and variables → Actions*, con nome `SIGNING_SECRET`.
3. Carica `cosign.pub` nel repository. `cosign.key` non va **mai** caricata.

## Prima di distribuirla

- [ ] Provarla su hardware reale
- [ ] Firmare le immagini
- [ ] Verificare che il nome non sia già usato
- [ ] Sostituire i pacchetti con nome e loghi Fedora, come chiedono le [regole sui Remix](https://www.fedoraproject.org/wiki/Remix)
- [ ] Sostituire il logo e il nome Bazzite rimasti nel sistema
- [ ] Sostituire le icone che imitano quelle di Apple
- [ ] Indicare dove trovare i sorgenti dei componenti GPL
