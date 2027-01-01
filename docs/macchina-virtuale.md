# NeferOS in una macchina virtuale

**Italiano** · [English](en/virtual-machine.md)

È il modo più sicuro di guardarla: gira in una finestra e non tocca il tuo PC. Si provano aspetto, Gaming Center e programmi. Per driver Nvidia, prestazioni nei giochi, anti-cheat e V-Cache serve un PC vero.

Queste impostazioni sono per VMware Workstation Pro, versione 26H2 o successiva.

<!-- se: github -->
- [Creare la macchina](#creare-la-macchina)
- [Installare](#installare)
- [Se qualcosa non va](#se-qualcosa-non-va)

## Creare la macchina

Serve la [ISO](iso.md#scaricare-la-iso) **senza** `nvidia` nel nome, cioè `neferos` per KDE o `neferos-gnome` per GNOME. Vale anche se il PC che la ospita ha una Nvidia: senza la sua scheda, il driver Nvidia chiude la sessione.

| Voce | Valore |
|---|---|
| Installazione | *I will install the operating system later* |
| Sistema | Linux, Fedora 64-bit |
| CPU e RAM | 8 core, 16 GB (minimo 8 GB) |
| Disco | 100 GB, tipo **SCSI** e non NVMe |
| Firmware | UEFI, Secure Boot disattivato |
| Display | *Accelerate 3D graphics* attivo |

Se VMware non mostra la scelta del firmware, o la lascia grigia, quelle due voci si scrivono a mano prima di installare:

1. Crea la macchina senza accenderla e chiudi VMware.
2. Apri con un editor di testo il file `.vmx` nella cartella della macchina e fai in modo che contenga queste righe, una volta sola:
   ```
   firmware = "efi"
   uefi.secureBoot.enabled = "FALSE"
   scsi0.virtualDev = "pvscsi"
   ```
3. Se la macchina era già stata accesa, elimina anche il file `.nvram` nella stessa cartella.

La terza riga riguarda il disco. VMware può proporre NVMe come tipo consigliato, ma con quello l'installazione può fermarsi per circa 30 secondi alla volta e sembrare bloccata.

## Installare

1. Collega la ISO al lettore CD della macchina, con *Connect at power on* attivo, e accendila.
2. Segui i passi di [Installare su un PC](iso.md#installare-su-un-pc). Sono gli stessi, e qui il disco da cancellare è quello finto.
3. Quando funziona tutto, spegni la macchina e crea uno snapshot. Se poi rompi qualcosa, torni lì in un attimo.

Hai già una macchina con Bazzite? Puoi [passare a NeferOS da lì](iso.md#da-bazzite-senza-reinstallare).

## Se qualcosa non va

- **Compare solo l'avvio da rete:** la macchina è in modalità BIOS, oppure la ISO non è collegata. Controlla il firmware e *Connect at power on* nel lettore CD.
- **L'installazione sembra ferma su *layers needed*:** apri un terminale ed esegui `journalctl -k -g polled`. Se compaiono righe con `timeout, completion polled`, la causa è il disco NVMe virtuale: usa un disco SCSI con `pvscsi`.
- **Lo schermo diventa nero dopo aver bloccato Windows o dopo una richiesta UAC:** usa *Suspend* e poi *Resume*.
- **La memoria cresce senza fermarsi:** spegni la macchina e disattiva *Accelerate 3D graphics*.
- **GeForce NOW non parte, con l'errore 0xC0F11312:** nella macchina virtuale manca la decodifica video. Quando il Gaming Center te lo chiede, scegli *Apri nel browser*.
