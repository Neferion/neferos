# NeferOS 0.1 (nome provvisorio)

Desktop Linux in stile macOS per gaming, macchine virtuali e uso quotidiano. È un'immagine derivata da [Bazzite](https://bazzite.gg): kernel, driver e aggiornamenti di sicurezza arrivano da lì, qui c'è solo quello che aggiungiamo.

> **Stato:** script e configurazioni sono stati provati in un ambiente simulato. L'immagine vera non è ancora mai stata costruita né avviata. Usa un disco che puoi cancellare.

## Quale immagine per quale PC

| Immagine | GPU | Base |
|---|---|---|
| `neferos-nvidia` | Nvidia GTX 16xx e RTX (20, 30, 40, 50) | `bazzite-nvidia-open` |
| `neferos` | AMD e Intel | `bazzite` |
| `neferos-nvidia-legacy` | Nvidia GTX 900 e GTX 10xx | `bazzite-nvidia` |

CPU AMD e Intel usano la stessa immagine. Il tipo di RAM non conta: DDR4 e DDR5 le gestisce il BIOS.

## Cosa aggiunge a Bazzite

- **Aspetto:** barra dei menu in alto con menu globale, dock, pulsanti a sinistra, tema WhiteSur scuro.
- **Virtualizzazione:** QEMU/KVM, libvirt e virt-manager di sistema, con TPM virtuale per Windows 11.
- **Ryzen X3D a due CCD:** `neferos-game` avvia i giochi sui core con la 3D V-Cache.
- **Controlli in build:** se cambia il kernel, o se al tema manca un pezzo, la build fallisce.

## Primo avvio del progetto

1. Crea un repository **pubblico** su GitHub, per esempio `neferos`, e caricaci tutti i file di questa cartella, compresa `.github`. GitHub Desktop è la via più semplice da Windows.
2. In `neferos.env` sostituisci `CAMBIAMI` con il tuo nome utente GitHub, in minuscolo.
3. Apri la scheda **Actions**. Se richiesto, abilita i workflow, poi avvia **Costruisci NeferOS** con *Run workflow*.
4. Quando la build è verde, apri i tre pacchetti (profilo GitHub, scheda **Packages**) e rendili pubblici da *Package settings*. Altrimenti il PC non riesce a scaricarli.

## Provarla sul PC con la RTX 4090

1. Installa Bazzite su un disco separato: versione desktop, KDE, per Nvidia RTX.
2. Se vuoi tenere Secure Boot attivo, prima di accenderlo nel BIOS registra la chiave di Bazzite, altrimenti il sistema non parte:
   ```bash
   ujust enroll-secure-boot-key
   ```
   La password richiesta al riavvio è `universalblue`.
3. Passa alla nostra immagine e riavvia:
   ```bash
   sudo bootc switch ghcr.io/TUO_UTENTE/neferos-nvidia:latest
   systemctl reboot
   ```
4. L'utente creato da Bazzite ha già i suoi pannelli. Per avere barra e dock:
   ```bash
   ujust neferos-aspetto
   ```

**Per tornare indietro:** scegli la voce precedente nel menu di avvio, oppure `sudo bootc rollback` e riavvia.

## Comandi

| Comando | Cosa fa |
|---|---|
| `ujust neferos-aspetto` | Applica barra in alto e dock all'utente attuale |
| `ujust neferos-virt on` | Accende le macchine virtuali (`off` per spegnerle, `stato` per controllare) |
| `ujust neferos-x3d cache` | Preferisce i core con più cache fino al riavvio (`frequency` per l'opposto) |
| `ujust neferos-rapporto` | Riassunto del sistema da copiare quando qualcosa non va |
| `ujust check-anticheat` | Controllo di Bazzite per i giochi con Easy Anti-Cheat v2 |

In Steam, per provare i core con la V-Cache, metti nelle opzioni di avvio di un gioco:

```
neferos-game %command%
```

Non è detto che convenga sempre: un gioco che usa più di 8 core può andare peggio. Misura con e senza.

## Cosa controllare al primo giro

- [ ] Barra in alto, dock e menu globale (Dolphin, Kate, una app GTK)
- [ ] Pulsanti delle finestre a sinistra: chiudi, riduci, ingrandisci
- [ ] Driver: `nvidia-smi`
- [ ] Un gioco con e senza `neferos-game`, stessi punti e stesse impostazioni
- [ ] Una VM Windows 11 e una Linux
- [ ] Sospensione e ripresa
- [ ] `ujust check-anticheat`

## Limiti noti

- Le app GTK e Flatpak non hanno ancora il tema macOS.
- Il menu globale funziona con le app KDE e Qt. Molte app GTK ed Electron non lo supportano.
- Manca una ISO: per ora si installa Bazzite e si passa alla nostra immagine.
- Dare una GPU intera a una VM non è ancora configurato.

## Firma

Per le prove non serve. Prima di dare l'immagine ad altri sì: chi la installa deve poter verificare che venga da te.

1. Installa [cosign](https://github.com/sigstore/cosign) ed esegui `COSIGN_PASSWORD="" cosign generate-key-pair` nella cartella del progetto.
2. Copia il contenuto di `cosign.key` in *Settings → Secrets and variables → Actions*, con nome `SIGNING_SECRET`.
3. Carica `cosign.pub` nel repository. `cosign.key` non va **mai** caricata.

## Prima di distribuirla

- Scegli un nome tuo e verifica che non sia già usato.
- Le icone WhiteSur imitano quelle di Apple. Abbiamo tolto il logo Apple dal menu e l'icona di Safari, ma le altre vanno riviste.
- Il marchio Bazzite è di Universal Blue: va detto che è un derivato, non un prodotto ufficiale.

## Cambiare nome

Il nome compare in `neferos.env`, `.github/workflows/build.yml`, nei file sotto `build_files` e in `system_files` (anche nei nomi dei file). Conviene farlo in un colpo solo, prima di installarla su altri PC.

## Crediti e licenze

- [Bazzite e Universal Blue](https://github.com/ublue-os/bazzite), Apache-2.0. Struttura del progetto da [image-template](https://github.com/ublue-os/image-template), Apache-2.0.
- Temi [WhiteSur](https://github.com/vinceliuice/WhiteSur-kde) di Vince Liuice, GPL-3.0, scaricati durante la build.

Fatto da Neferion & Claude AI
