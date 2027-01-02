# Come è fatta NeferOS

**Italiano** · [English](en/project.md)

Per chi vuole guardarci dentro, provarla a fondo o farne una versione propria. Per usarla c'è la [guida](README.md).

- [Immagini e canali](#immagini-e-canali)
- [Cosa c'è nelle cartelle](#cosa-cè-nelle-cartelle)
- [Le ISO](#le-iso)
- [Farne una versione propria](#farne-una-versione-propria)
- [Firma](#firma)
- [Sorgenti](#sorgenti)
- [Cosa controllare](#cosa-controllare)
- [Prima della 1.0](#prima-della-10)

## Immagini e canali

NeferOS è un'immagine [bootc](https://bootc-dev.github.io/bootc/) costruita sopra quella di Bazzite. GitHub Actions costruisce le immagini a ogni modifica e due volte a settimana, per seguire gli aggiornamenti di Bazzite. La build si ferma se cambia il kernel, se un'app di Bazzite viene tolta o cambiata, se manca un pezzo del tema, se un carattere non è quello previsto o se una delle nostre finestre non si apre.

| Canale | Chi lo aggiorna | A chi serve |
|---|---|---|
| `latest`, lo stabile | Ogni sabato, da solo, se le prove passano | A tutti |
| `testing`, quello di prova | Ogni build, da sola | A chi vuole le novità per primo |
| Una data, per esempio `20261226` | Nessuno: resta com'è | A chi vuole fermarsi su una versione |

**Come si aggiorna lo stabile.** Il sabato *Aggiorna lo stabile* prende la versione più recente che sta in `testing` da almeno due giorni, la mette su un disco virtuale, la accende, entra e apre tutti i nostri programmi. Se non trova difetti la copia in `latest`, senza ricostruirla: ai PC arriva identica a quella provata. Se ne trova, `latest` resta com'è e si apre una segnalazione. Quello che un PC virtuale non può dire è come va con una scheda video vera: per quello c'è chi segue `testing`.

- **Per fermarlo:** nella scheda Actions, *Aggiorna lo stabile*, i tre puntini in alto a destra, *Disable workflow*.
- **Per non aspettare sabato:** avvia *Aggiorna lo stabile* a mano, con `testing` come versione. Fa le stesse prove.
- **Per scegliere una build precisa:** la sua pagina nella scheda Actions ha in fondo il comando `sudo bootc switch` per provarla sul tuo PC. Se va bene, *Promuovi a latest* la porta nello stabile, con il digest mostrato da `sudo bootc status`.

## Cosa c'è nelle cartelle

| Percorso | Contenuto |
|---|---|
| `Containerfile` | Punto di partenza della build |
| `build_files/` | Script eseguiti durante la build |
| `build_files/native.py` | Controlla che le app di Bazzite restino com'erano, ed elenca le poche eccezioni |
| `build_files/40-avvio.sh` | Mette la schermata di avvio. Il file di avvio di Bazzite, l'initramfs, resta com'è: il nostro pezzo si aggiunge in fondo |
| `build_files/aspetto/programmi.py` | Dà a ogni programma la sua icona: quella ufficiale ai programmi degli altri, le nostre a quelli di sistema, alle cartelle e al cestino |
| `build_files/aspetto/tema.py` | Crea i temi Notte e Giorno, e lo stile WhiteSur chiaro e scuro: colori, contrasto, pulsanti delle finestre |
| `system_files/` | File copiati nel sistema: tema, comandi, configurazioni |
| `system_files/usr/share/neferos/versione` | Il numero di versione. Si cambia solo qui, in cima al README e nelle [novità](novita.md) |
| `system_files/usr/share/neferos/gaming-center/` | Il Gaming Center: catalogo, finestra e motore |
| `system_files/usr/share/neferos/portale/` | Il Portale NeferOS: testi in `voci.py`, comandi di Bazzite in `bazzite.py`, la pagina Aggiornamenti in `aggiorna.py`, le icone sul desktop in `scrivania.py`, i dischi di Questo PC in `computer.py`, differenze fra KDE e GNOME in `pc.py` |
| `inglese.json`, accanto a Portale, Gaming Center e installatore | Le frasi in inglese. Nel codice sono in italiano, dentro `dico()`; se a una manca la sua, la costruzione si ferma |
| `system_files/usr/libexec/neferos-accensione` | Il menu che all'accensione chiede NeferOS o Windows. Si aggiunge a quello di Bazzite, che resta com'è: se il nostro non riesce ad avviare NeferOS, il PC riparte da solo con quello |
| `system_files/usr/libexec/neferos-windows` | *Riavvia in Windows*: lo chiede alla scheda madre, senza passare dal menu di avvio |
| `gnome/` | Tutto quello che è solo della [versione GNOME](gnome.md#come-viene-costruita) |
| `guida/` | La guida ai giochi: il programma che la costruisce e le note scritte a mano |
| `icone/` | Le icone: modelli 3D scritti in Python, da fotografare con Blender (`fai.py`), e le foto già pronte |
| `iso/` | I pezzi della ISO |
| `giro/` | Accende un'immagine in un PC virtuale, apre tutti i nostri programmi, li fotografa e racconta che cosa si è lamentato. Si lancia da GitHub, *Giro nel sistema*. Con l'opzione *foto* fa invece le foto di queste pagine, in italiano o in inglese. Con *temi* cambia tema in tutti gli ordini, con *aggiornamento* parte dalla versione stabile e la aggiorna, con *prova* fa una sola prova fra quelle in `giro/prove/` |
| `sfondi/` | Codice che disegna gli sfondi, la schermata di avvio e il menu all'accensione |
| `sito/` | Il sito, neferos.org. Lo costruisce `costruisci.py`: la prima pagina è `casa.html`, quella per scaricare `scarica.html`, la guida, le [novità](novita.md) e i [piani futuri](piani.md) nascono da queste stesse pagine con `guida.py` |
| `strumenti/logo-terminale.py` | Disegna il logo del terminale |
| `strumenti/cerca-mela.py` | Controlla che nelle icone non ci sia il logo Apple |
| `strumenti/foto-guida.py` | Ritaglia le foto del giro e le mette in queste pagine |
| `strumenti/anteprime-temi.py` | Fa le anteprime dei temi, per il Portale e per le Impostazioni, dalle foto del giro |
| `strumenti/documenti.py` | Controlla queste pagine: collegamenti e foto che esistono, stesse sezioni e stessi comandi nelle due lingue |
| `docs/`, `docs/en/` | Queste pagine e le loro foto, in italiano e in inglese. Si leggono anche sul sito: i commenti nascosti, come `<!-- passo -->`, gli dicono come mostrarle, e sono spiegati in `sito/guida.py` |
| `.github/workflows/build.yml` | Elenco delle immagini KDE e pubblicazione in `testing` |
| `.github/workflows/build-gnome.yml` | Lo stesso per GNOME |
| `.github/workflows/stabile.yml` | Ogni sabato prova una versione di `testing` e la porta in `latest` |
| `.github/workflows/promuovi.yml` | Lo stesso passaggio, a mano |
| `.github/actions/giro/` | I passi del giro, usati da *Giro nel sistema* e da *Aggiorna lo stabile* |
| `.github/workflows/guida.yml` | Ogni giorno ricostruisce la guida ai giochi e la pubblica nel ramo `guida` |
| `.github/workflows/sito.yml` | Costruisce il sito e lo pubblica: quando cambia, e ogni giorno dopo la guida ai giochi |
| `.github/workflows/iso.yml` | Costruisce e prova le ISO |
| `.github/workflows/iso-online.yml` | Porta le ISO provate al loro posto fisso, poi rifà il sito |
| `.github/ISSUE_TEMPLATE/` | I moduli per chi scrive su GitHub: un problema, una prova su un altro PC, un'idea. In italiano e in inglese |
| `neferos.env` | Impostazioni del progetto |

I programmi del Gaming Center sono elencati in `catalogo.py`, uno per riga. A ogni build un controllo avvisa se qualcuno è sparito dal suo store.

## Le ISO

Il workflow scarica l'installatore di Bazzite a una versione fissa, `iso/adatta.py` ci mette nomi, colori e testi in italiano e in inglese, poi `iso/prova.py` lo usa come farebbe una persona: guarda lo schermo, clicca e scrive. Se Bazzite cambia uno dei pezzi da adattare, la costruzione si ferma invece di fare una ISO a metà.

Le immagini di NeferOS non vengono toccate: la ISO prende quelle già pubblicate, e il PC installato continua a seguire il canale scelto quando è stata costruita. Se la ISO è di un'altra scheda video, `neferos-edizione` gli fa seguire l'edizione giusta.

Prima dell'installatore c'è la pagina Internet, `neferos-internet`, che parla con NetworkManager. Quando l'installazione è finita, `neferos-aggiorna` mette accanto alla versione della ISO quella più recente, con lo stesso comando che userebbe l'installatore di Fedora, e poi aggiorna i programmi. Finché quella nuova non c'è tutta, l'altra non si tocca: se la rete cade il PC parte con lei. Con l'opzione *internet* la prova dice di no agli aggiornamenti, li salta, fa sparire la rete a metà o installa con il solo Wi-Fi. Le password sbagliate, le reti nascoste e quelle che fanno entrare da una pagina web le prova `giro/prove/internet.py`. Il router è finto, fatto con le radio che sa simulare il kernel: `giro/rete-finta.sh`.

In fondo alla finestra dell'installatore c'è un riquadro nostro, con lo stato e la console. Lo riempie `neferos-installazione`, che legge il diario di sistema e guarda i dati arrivare sul disco: non tocca niente, e se si ferma lui l'installazione va avanti lo stesso. Per vedere se spiega bene un problema, il workflow sa anche provare una ISO già fatta con una chiavetta rovinata, un disco che si rompe o uno troppo piccolo.

Quando una ISO del canale stabile passa la prova, *Metti online le ISO* la copia al suo posto fisso, `iso.neferos.org`, un magazzino di Cloudflare R2. Poi rifà il sito, che da quel momento scarica quella, e toglie la vecchia. Il lavoro lo fa `iso/online.sh`, con le chiavi che stanno nei segreti del repository: `R2_ENDPOINT`, `R2_ACCESS_KEY_ID` e `R2_SECRET_ACCESS_KEY`. Se mancano, la ISO resta su GitHub per 90 giorni e il sito manda lì.

Con l'opzione *lingua* la prova si fa in inglese: preme **English** nella prima finestra e continua così fino al desktop installato.

Con l'opzione *accanto* la prova installa NeferOS sullo stesso disco di Windows, anche protetto con BitLocker. Poi confronta byte per byte le partizioni di Windows e controlla che si riapra. Windows è finto: le partizioni sono le sue, ma quello che si avvia è un programma che ne scrive il nome.

## Farne una versione propria

Copia il repository, scrivi il tuo nome utente GitHub in minuscolo in `neferos.env` e avvia **Costruisci NeferOS** dalla scheda Actions.

## Firma

Dal 2 gennaio 2027 le immagini di NeferOS sono firmate, e la chiave pubblica è [cosign.pub](../cosign.pub). Per controllarne una, dalla cartella del progetto:

```bash
cosign verify --new-bundle-format=false --key cosign.pub ghcr.io/neferion/neferos:testing
```

La costruzione si ferma se la base di Bazzite non porta la firma di Universal Blue, e nello stabile e nelle ISO entrano solo immagini con la nostra. I PC per adesso non la pretendono: cominceranno quando anche lo stabile avrà solo immagini firmate.

Chi fa una versione propria ha bisogno di una chiave sua:

1. Installa [cosign](https://github.com/sigstore/cosign), che in NeferOS c'è già, ed esegui `COSIGN_PASSWORD="" cosign generate-key-pair` in una cartella fuori dal progetto.
2. Copia il contenuto di `cosign.key` in *Settings → Secrets and variables → Actions*, con nome `SIGNING_SECRET`.
3. Metti la tua `cosign.pub` nel repository, al posto della nostra. `cosign.key` non va **mai** caricata: tienine una copia in un posto sicuro.

## Sorgenti

Quello che è scritto per NeferOS è in questo repository. Gli altri programmi li preparano altri, e i loro sorgenti, compresi quelli con licenza GPL, si trovano da loro:

| Chi | Che cosa | Sorgenti |
|---|---|---|
| Fedora | Più di 9 pacchetti su 10 | [koji](https://koji.fedoraproject.org/koji/) e [src.fedoraproject.org](https://src.fedoraproject.org) |
| Terra | Mesa, gamescope, il Portale di Bazzite | [terrapkg/packages](https://github.com/terrapkg/packages) |
| negativo17 | Codec e driver video | [negativo17.org](https://negativo17.org/repos/), nelle cartelle `SRPMS` |
| Open Gaming Collective | Il kernel | [OpenGamingCollective/linux](https://github.com/OpenGamingCollective/linux) |
| Universal Blue | Bazzite, i suoi strumenti e i driver aggiunti al kernel | [bazzite](https://github.com/ublue-os/bazzite), [packages](https://github.com/ublue-os/packages), [akmods](https://github.com/ublue-os/akmods) e [Copr](https://copr.fedorainfracloud.org/coprs/ublue-os/bazzite/) |

Per un pacchetto solo c'è `rpm -qi NOME`: *Vendor* dice chi lo prepara, *Source RPM* come si chiamano i suoi sorgenti.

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

## Prima della 1.0

- [x] Provarla su un PC vero: dal 29 dicembre 2026, con una RTX 4090 e accanto a Windows 11
- [x] Indicare dove trovare i [sorgenti](#sorgenti)
- [ ] Usarla tutti i giorni per un paio di settimane, con i suoi aggiornamenti automatici
- [ ] Provarla su altri PC veri, con schede AMD, e con GNOME
- [ ] [Firmare le immagini](#firma)
- [x] Portare tutto in `latest`, anche GNOME, e aggiornarlo con regolarità: altrimenti chi lo usa resta senza correzioni di sicurezza
- [x] Un posto fisso per le ISO: `iso.neferos.org`
- [x] Il nome: al 30 dicembre 2026 non risultano altri sistemi operativi che si chiamano NeferOS. Su TMview l'unico marchio uguale è neozelandese, per cosmetici, e scaduto. C'è anche un servizio per aziende di nome Neferos, che non c'entra con i sistemi operativi
- [ ] I marchi di Fedora: i loghi sono già quelli generici, resta da sostituire `fedora-release`, come chiedono le [regole sui Remix](https://fedoraproject.org/wiki/Remix)
- [ ] Il nome Bazzite, che si vede ancora nei suoi programmi, nella voce di avvio della scheda madre e in `os-release`, dove serve ai suoi strumenti

