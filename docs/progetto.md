# Come è fatta NeferOS

Per chi vuole guardarci dentro, provarla a fondo o farne una versione propria. Per usarla c'è la [guida](README.md).

- [Immagini e canali](#immagini-e-canali)
- [Cosa c'è nelle cartelle](#cosa-cè-nelle-cartelle)
- [Le ISO](#le-iso)
- [Farne una versione propria](#farne-una-versione-propria)
- [Firma](#firma)
- [Cosa controllare](#cosa-controllare)
- [Prima di distribuirla](#prima-di-distribuirla)

## Immagini e canali

NeferOS è un'immagine [bootc](https://bootc-dev.github.io/bootc/) costruita sopra quella di Bazzite. GitHub Actions costruisce le immagini a ogni modifica e due volte a settimana, per seguire gli aggiornamenti di Bazzite. La build si ferma se cambia il kernel, se un'app di Bazzite viene tolta o cambiata, se manca un pezzo del tema, se un carattere non è quello previsto o se una delle nostre finestre non si apre.

| Canale | Chi lo aggiorna | A chi serve |
|---|---|---|
| `testing` | Ogni build, da sola | A chi prova |
| `latest` | Solo a mano, dopo una prova | A tutti gli altri |
| Una data, per esempio `20261226` | Nessuno: resta com'è | A chi vuole fermarsi su una versione |

**Per ora `latest` è rimasto alla prima versione, del 23 dicembre 2026:** tutto quello che descrivono queste pagine è in `testing`. La versione GNOME esiste solo lì.

Per provare una build, apri la sua pagina nella scheda Actions: in fondo c'è il comando `sudo bootc switch` da copiare. Se va bene, avvia **Promuovi a latest** dalla stessa scheda con il digest mostrato da `sudo bootc status`. L'immagine viene copiata, non ricostruita, quindi arriva a tutti identica a quella provata.

## Cosa c'è nelle cartelle

| Percorso | Contenuto |
|---|---|
| `Containerfile` | Punto di partenza della build |
| `build_files/` | Script eseguiti durante la build |
| `build_files/native.py` | Controlla che le app di Bazzite restino com'erano, ed elenca le poche eccezioni |
| `build_files/40-avvio.sh` | Mette la schermata di avvio. Il file di avvio di Bazzite, l'initramfs, resta com'è: il nostro pezzo si aggiunge in fondo |
| `build_files/aspetto/programmi.py` | Dà a ogni programma la sua icona: quella ufficiale ai programmi degli altri, le nostre a quelli di sistema, alle cartelle e al cestino |
| `build_files/aspetto/tema.py` | Crea i temi Notte e Giorno: colori, contrasto, pulsanti delle finestre |
| `system_files/` | File copiati nel sistema: tema, comandi, configurazioni |
| `system_files/usr/share/neferos/gaming-center/` | Il Gaming Center: catalogo, finestra e motore |
| `system_files/usr/share/neferos/portale/` | Il Portale NeferOS: testi in `voci.py`, comandi di Bazzite in `bazzite.py`, differenze fra KDE e GNOME in `pc.py` |
| `inglese.json`, accanto a Portale, Gaming Center e installatore | Le frasi in inglese. Nel codice sono in italiano, dentro `dico()`; se a una manca la sua, la costruzione si ferma |
| `system_files/usr/libexec/neferos-accensione` | Il menu che all'accensione chiede NeferOS o Windows. Si aggiunge a quello di Bazzite, che resta com'è: se il nostro non riesce ad avviare NeferOS, il PC riparte da solo con quello |
| `system_files/usr/libexec/neferos-windows` | *Riavvia in Windows*: lo chiede alla scheda madre, senza passare dal menu di avvio |
| `gnome/` | Tutto quello che è solo della [versione GNOME](gnome.md#come-viene-costruita) |
| `guida/` | La guida ai giochi: il programma che la costruisce e le note scritte a mano |
| `icone/` | Le icone: modelli 3D scritti in Python, da fotografare con Blender (`fai.py`), e le foto già pronte |
| `iso/` | I pezzi della ISO |
| `giro/` | Accende un'immagine in un PC virtuale, apre tutti i nostri programmi, li fotografa e racconta che cosa si è lamentato. Si lancia da GitHub, *Giro nel sistema* |
| `sfondi/` | Codice che disegna gli sfondi, la schermata di avvio e il menu all'accensione |
| `strumenti/logo-terminale.py` | Disegna il logo del terminale |
| `strumenti/cerca-mela.py` | Controlla che nelle icone non ci sia il logo Apple |
| `.github/workflows/build.yml` | Elenco delle immagini KDE e pubblicazione in `testing` |
| `.github/workflows/build-gnome.yml` | Lo stesso per GNOME |
| `.github/workflows/promuovi.yml` | Passaggio da `testing` a `latest` |
| `.github/workflows/guida.yml` | Ogni giorno ricostruisce la guida ai giochi e la pubblica nel ramo `guida` |
| `.github/workflows/iso.yml` | Costruisce e prova le ISO |
| `neferos.env` | Impostazioni del progetto |

I programmi del Gaming Center sono elencati in `catalogo.py`, uno per riga. A ogni build un controllo avvisa se qualcuno è sparito dal suo negozio.

## Le ISO

Il workflow scarica l'installatore di Bazzite a una versione fissa, `iso/adatta.py` ci mette nomi, colori e testi in italiano e in inglese, poi `iso/prova.py` lo usa come farebbe una persona: guarda lo schermo, clicca e scrive. Se Bazzite cambia uno dei pezzi da adattare, la costruzione si ferma invece di fare una ISO a metà.

Le immagini di NeferOS non vengono toccate: la ISO prende quelle già pubblicate, e il PC installato continua a seguire il canale scelto quando è stata costruita.

In fondo alla finestra dell'installatore c'è un riquadro nostro, con lo stato e la console. Lo riempie `neferos-installazione`, che legge il diario di sistema e guarda i dati arrivare sul disco: non tocca niente, e se si ferma lui l'installazione va avanti lo stesso. Per vedere se spiega bene un problema, il workflow sa anche provare una ISO già fatta con una chiavetta rovinata, un disco che si rompe o uno troppo piccolo.

Con l'opzione *lingua* la prova si fa in inglese: preme **English** nella prima finestra e continua così fino al desktop installato.

Con l'opzione *accanto* la prova installa NeferOS sullo stesso disco di Windows, anche protetto con BitLocker. Poi confronta byte per byte le partizioni di Windows e controlla che si riapra. Windows è finto: le partizioni sono le sue, ma quello che si avvia è un programma che ne scrive il nome.

## Farne una versione propria

Copia il repository, scrivi il tuo nome utente GitHub in minuscolo in `neferos.env` e avvia **Costruisci NeferOS** dalla scheda Actions.

## Firma

Serve a chi installa l'immagine per verificarne la provenienza. Quelle di NeferOS non sono ancora firmate.

1. Installa [cosign](https://github.com/sigstore/cosign) ed esegui `COSIGN_PASSWORD="" cosign generate-key-pair` nella cartella del progetto.
2. Copia il contenuto di `cosign.key` in *Settings → Secrets and variables → Actions*, con nome `SIGNING_SECRET`.
3. Carica `cosign.pub` nel repository. `cosign.key` non va **mai** caricata.

## Cosa controllare

Quando si prova una versione nuova:

- [ ] Barra in alto, dock e menu globale
- [ ] Temi Notte, Giorno e Automatico, anche in Dischi, Bazaar e in un'app Flatpak
- [ ] Pulsanti delle finestre a sinistra: chiudi, riduci, ingrandisci
- [ ] Icone: cartelle, cestino e programmi di sistema sono i nostri, e un programma appena installato mostra la sua
- [ ] Accensione e spegnimento: l'eclisse si vede, e fra l'anello chiuso e la schermata di accesso non ci sono salti
- [ ] Un nuovo utente trova barra e dock già pronti, e il Portale NeferOS si apre da solo la prima volta e poi basta
- [ ] Portale: cambia il tema, installa un programma, accende e spegne un interruttore che chiede la password
- [ ] Con Windows sullo stesso PC, il menu all'accensione apre tutti e due, e dal Portale si cambia chi parte da solo
- [ ] *Riavvia in Windows* lo apre senza che BitLocker chieda la chiave, e alla volta dopo si torna al solito. L'ora è giusta in tutti e due
- [ ] Gaming Center: installa, avvia e disinstalla un programma
- [ ] Con il sistema in inglese, Portale, Gaming Center, guida e comandi sono in inglese
- [ ] Guida ai giochi: *Prepara* su un gioco che ne ha bisogno, per esempio The Elder Scrolls Online. Steam si chiude e si riapre, e nelle proprietà del gioco, alla voce Compatibilità, c'è *GE-Proton (sempre l'ultimo)*
- [ ] `Ctrl + Maiusc + Esc` apre la gestione attività, anche sopra un gioco a tutto schermo
- [ ] Il testo è nitido e senza bordi colorati
- [ ] Sospensione e ripresa
- [ ] Con un gioco aperto, `systemctl status uupd.service` non mostra un aggiornamento in corso
- [ ] HDR acceso e spento: il desktop si legge bene in tutti e due i casi
- [ ] Claude e ChatGPT si installano, si aprono e dopo l'accesso dal browser tornano da soli nella loro finestra

Solo su un PC vero:

- [ ] Driver video, `ujust check-anticheat`, un gioco con V-Cache automatica e poi con `ujust neferos-x3d spento`
- [ ] GeForce NOW si apre, Shadow PC mostra il video, Battle.net si installa da Lutris, il controller funziona in Xbox Cloud Gaming
- [ ] Final Fantasy XIV con XIVLauncher, TexTools e ReShade
- [ ] Una macchina virtuale Windows 11 e una Linux
- [ ] Con il disco cifrato, la password si scrive dentro l'eclisse

## Prima di distribuirla

- [ ] Provarla su hardware reale
- [ ] Firmare le immagini
- [ ] Verificare che il nome non sia già usato
- [ ] Sostituire i pacchetti con nome e loghi Fedora, come chiedono le [regole sui Remix](https://www.fedoraproject.org/wiki/Remix)
- [ ] Sostituire il logo e il nome Bazzite rimasti nel sistema
- [ ] Indicare dove trovare i sorgenti dei componenti GPL
