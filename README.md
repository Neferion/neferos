# NeferOS

Desktop Linux con l'aspetto di macOS, pensato per giocare, usare macchine virtuali e lavorare tutti i giorni.

È basato su [Bazzite](https://bazzite.gg): kernel, driver e aggiornamenti arrivano da lì, NeferOS aggiunge il resto.

> **Versione 0.1, sperimentale.** Le immagini si costruiscono correttamente, ma non sono ancora state provate su un sistema reale e non sono firmate. Usala solo in una macchina virtuale o su un disco che puoi cancellare.

## Cosa c'è dentro

- **Aspetto:** barra in alto con menu globale, dock e tema scuro, su KDE Plasma.
- **Gaming:** Steam, driver e kernel di Bazzite, senza modifiche al kernel.
- **Macchine virtuali:** QEMU/KVM e virt-manager già installati, con TPM virtuale per Windows 11.
- **Ryzen X3D con due blocchi di core:** `neferos-game` avvia i giochi sui core con la 3D V-Cache.

## Quale immagine scegliere

| Immagine | Scheda video |
|---|---|
| `neferos` | AMD, Intel e macchine virtuali |
| `neferos-nvidia` | Nvidia GTX 16xx e RTX |
| `neferos-nvidia-legacy` | Nvidia GTX 900 e GTX 10xx |

Le CPU AMD e Intel usano la stessa immagine.

## Come provarla

Una ISO non c'è ancora. Si installa [Bazzite](https://bazzite.gg) in versione KDE e poi si passa a NeferOS:

```bash
sudo bootc switch ghcr.io/neferion/neferos:latest
systemctl reboot
```

Con una scheda Nvidia, al posto di `neferos` va scritto il nome dell'immagine indicato nella tabella.

Dopo il riavvio, per avere barra e dock:

```bash
ujust neferos-aspetto
```

Per tornare a Bazzite: `sudo bootc rollback` e riavvio.

Istruzioni complete, comandi e soluzioni ai problemi sono nella [guida](docs/README.md).

## Cosa manca

- Una ISO installabile
- Il tema per le app GTK e Flatpak
- La configurazione per dare una GPU intera a una macchina virtuale
- Icone originali al posto di quelle attuali

## Crediti e licenze

- [Bazzite](https://github.com/ublue-os/bazzite) e [image-template](https://github.com/ublue-os/image-template) di Universal Blue, Apache-2.0
- Temi [WhiteSur](https://github.com/vinceliuice/WhiteSur-kde) di Vince Liuice, GPL-3.0

I file di questo repository sono distribuiti con licenza [Apache-2.0](LICENSE). I programmi inclusi nelle immagini mantengono le proprie licenze.

NeferOS è un progetto indipendente. Non è affiliato né approvato da Bazzite, Universal Blue, Fedora o Apple. I marchi citati appartengono ai rispettivi proprietari.

Fatto da Neferion & Claude AI
