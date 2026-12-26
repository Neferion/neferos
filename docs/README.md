# Guida a NeferOS

Questa guida riguarda la versione KDE. Per quella con GNOME c'è [una pagina a parte](gnome.md).

- [Prova in una macchina virtuale](#prova-in-una-macchina-virtuale)
- [Prova su un PC](#prova-su-un-pc)
- [Tornare a Bazzite](#tornare-a-bazzite)
- [Aspetto](#aspetto)
- [Comandi](#comandi)
- [Gaming Center](#gaming-center)
- [Guida ai giochi](#guida-ai-giochi)
- [Final Fantasy XIV con le mod](#final-fantasy-xiv-con-le-mod)
- [Giochi e prestazioni](#giochi-e-prestazioni)
- [Schermi 4K e HDR](#schermi-4k-e-hdr)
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

**Installare NeferOS.** La strada più corta è la [ISO](iso.md#in-una-macchina-virtuale) `neferos`: si installa ed è già NeferOS, con il suo aspetto.

**Oppure passare da Bazzite:**

1. Installa Bazzite: desktop, GPU AMD/Intel, KDE, senza Steam Gaming Mode.
2. Se al riavvio appare una schermata blu, scegli **Enroll MOK → Continue → Yes**. La password è `universalblue`.
3. Spegni la macchina e crea uno snapshot.
4. Blocca Bazzite, così resta nel menu di avvio, poi passa a NeferOS e riavvia:
   ```bash
   sudo ostree admin pin booted
   sudo bootc switch ghcr.io/neferion/neferos:latest
   systemctl reboot
   ```
5. Applica l'aspetto, poi esci dalla sessione e rientra:
   ```bash
   ujust neferos-aspetto
   ```

In una macchina virtuale non si possono valutare driver Nvidia, prestazioni nei giochi, anti-cheat e V-Cache.

## Prova su un PC

**Prima di toccare il disco:** fai una copia dei dati. Se Windows usa BitLocker, salva anche la chiave di ripristino, perché cambiare Secure Boot o l'ordine di avvio può farla chiedere. Per saperlo, in un terminale di Windows avviato come amministratore: `manage-bde -status`.

La strada più corta è la [ISO](iso.md). Per arrivarci invece da Bazzite:

1. Installa Bazzite su un disco separato, nella versione KDE adatta alla scheda video.
2. Per usare Secure Boot, registra la chiave di Bazzite **prima** di attivarlo nel BIOS, altrimenti il sistema non parte:
   ```bash
   ujust enroll-secure-boot-key
   ```
   La password richiesta al riavvio è `universalblue`.
3. Blocca Bazzite, passa all'immagine giusta e riavvia. Per esempio, con una Nvidia RTX:
   ```bash
   sudo ostree admin pin booted
   sudo bootc switch ghcr.io/neferion/neferos-nvidia:latest
   systemctl reboot
   ```
4. Applica l'aspetto con `ujust neferos-aspetto`, poi esci dalla sessione e rientra.

## Tornare a Bazzite

- **Per una volta:** all'avvio scegli la voce di Bazzite nel menu.
- **Per sempre:** passa alla sua immagine e riavvia.
  ```bash
  sudo bootc switch ghcr.io/ublue-os/bazzite:stable
  systemctl reboot
  ```

Con una Nvidia, al posto di `bazzite` va scritto `bazzite-nvidia-open` (GTX 16xx e RTX) oppure `bazzite-nvidia` (GTX 900 e GTX 10xx). I file personali e le impostazioni restano al loro posto.

Senza il blocco del punto 3, Bazzite sparisce dal menu dopo un paio di aggiornamenti.

## Aspetto

NeferOS ha due temi: **Notte**, blu notte e oro, e **Giorno**, sabbia e oro. Si cambiano in *Impostazioni di sistema → Impostazioni rapide*. Con **Automatico** KDE passa dall'uno all'altro all'alba e al tramonto.

![NeferOS Giorno: gestore file e terminale chiari sullo sfondo Dune di giorno](desktop-giorno.jpg)

- **Pulsanti delle finestre:** diamante pieno per chiudere, mezzo per ridurre, vuoto per ingrandire.
- **Ricerca:** `Alt + Spazio` trova programmi, impostazioni e file.
- **Terminale:** segue il tema. Il saluto con il logo si nasconde con `ujust toggle-user-motd`.
- **Dopo un aggiornamento** le novità dell'aspetto arrivano da sole al primo accesso, senza toccare quello che hai scelto tu nelle Impostazioni.

Se qualcosa resta con colori sbagliati, per esempio dopo essere tornati a una versione precedente, `ujust neferos-aspetto` rimette tutto a posto.

## Comandi

| Comando | Cosa fa |
|---|---|
| `ujust neferos-aspetto` | Riapplica il tema e ricrea barra e dock (`giorno` per la versione chiara) |
| `ujust neferos-virt on` | Accende le macchine virtuali, come fa anche il Gestore macchine virtuali (`off` per spegnerle, `stato` per controllare) |
| `ujust neferos-x3d stato` | Mostra se i giochi usano i core con la V-Cache (`auto` e `spento` per cambiare) |
| `ujust neferos-x3d escludi NUMERO` | Lascia tutti i core a un gioco di Steam (`includi` per tornare indietro) |
| `ujust neferos-avvio leggero` | Non apre Steam e il Portale di Bazzite a ogni accesso (`completo` per riaverli) |
| `ujust neferos-rapporto` | Mostra un riassunto del sistema, utile per segnalare un problema |
| `ujust check-anticheat` | Controllo di Bazzite per i giochi con Easy Anti-Cheat v2 |

## Gaming Center

È l'icona viola nel dock, accanto a Lutris. Installa quello che serve per giocare e poi lo avvia. Si può cercare anche il nome di un gioco: "wow" porta a Battle.net, "fortnite" a Epic e a GeForce NOW.

![Il desktop con il Gaming Center aperto: a sinistra le sezioni, al centro i programmi pronti da avviare](gaming-center.jpg)

| Sezione | Cosa c'è |
|---|---|
| **Guida ai giochi** | Cosa serve a ogni gioco per partire, e il pulsante che lo imposta in Steam: vedi [sotto](#guida-ai-giochi) |
| **Negozi e launcher** | Steam, Heroic, Battle.net, EA, Ubisoft, Rockstar, Epic, itch, i programmi per Final Fantasy XIV, i launcher di Minecraft, Roblox e RuneScape, più Lutris, Faugus e Bottles |
| **Proton** | GE-Proton, che poi si aggiorna da solo, e una riga di opzioni di avvio per Steam già pronta da copiare |
| **Strumenti** | Discord, registrazione e dirette, gestione attività, contatore degli FPS, scheda video, mouse, volanti e luci |
| **Emulatori** | RetroDECK, RetroArch e gli emulatori delle singole console |
| **Ottimizzazioni** | Quelle già attive, controllate sul momento, e quelle da accendere: profilo di energia, DLSS o FSR, V-Cache, scheduler, anti-cheat |
| **Cloud gaming** | GeForce NOW, Xbox Cloud Gaming, Amazon Luna, Boosteroid e Shadow PC. Per giocare da un altro PC o da una console di casa: Moonlight, Steam Link, chiaki-ng e XStreaming |
| **Assistenti AI** | Claude, ChatGPT e Gemini |

Da dove arrivano i programmi:

- **Quasi tutti da Flathub**, installati per tutto il PC e aggiornati insieme al sistema.
- **GeForce NOW dal deposito di NVIDIA**, che lo pubblica per conto suo. NVIDIA lo supporta ufficialmente solo su Ubuntu. Se la finestra non si apre: `flatpak override --user --nosocket=wayland com.nvidia.geforcenow`. Vuole una scheda video che decodifichi H.264 o H.265 con Vulkan: se manca, per esempio in una macchina virtuale, si chiude con l'errore 0xC0F11312. In quel caso il Gaming Center lo apre nel browser, che usa il processore.
- **Battle.net, EA, Ubisoft, Rockstar, TexTools e il launcher ufficiale di Final Fantasy XIV** sono programmi per Windows: li installa Lutris, e il Gaming Center li mostra quando ha finito.
- **Shadow PC dal sito di Shadow**, che lo pubblica come AppImage. Il Gaming Center controlla l'impronta SHA-512 e lo mette nel menu; poi si aggiorna da solo. Se il video non parte c'è la versione nel browser, dai tre puntini della sua scheda, che si ferma a 1440p e 60 Hz.
- **Xbox, Luna e Boosteroid** girano nel browser, in una finestra tutta loro. Se manca un browser adatto viene installato Chrome, con il permesso di vedere i controller.
- **Claude e ChatGPT dal deposito di chi li fa**: sono i client ufficiali per Linux, ancora in prova. Anthropic pubblica un `.deb` per Ubuntu e Debian, OpenAI un `.rpm` per Fedora 43 e 44, quindi NeferOS non è fra i sistemi che supportano. Il Gaming Center controlla la firma, li apre in `~/.local/share/neferos/programmi` senza toccare il sistema e cerca versioni nuove una volta al giorno, mai mentre giochi. ChatGPT scarica 600 MB e occupa circa 3 GB dopo il primo avvio.
- **Gemini** si apre nel browser: Google non fa un client per Linux.
- **GE-Proton** dalla sua pagina ufficiale su GitHub, controllato con l'impronta SHA-512 prima di essere installato. In Steam si chiama *GE-Proton (sempre l'ultimo)*: una volta al giorno cerca una versione nuova, circa 600 MB, mai mentre giochi, e i giochi che lo usano ci passano da soli.

I loghi di Claude, ChatGPT e Gemini sono marchi di Anthropic, OpenAI e Google. Il progetto non ne contiene copie: li scarica il Gaming Center dai loro siti, quando apri la sezione. NeferOS non è legato a nessuna delle tre aziende.

I programmi disponibili sono elencati in `system_files/usr/share/neferos/gaming-center/catalogo.py`, uno per riga. A ogni build un controllo avvisa se qualcuno è sparito dal suo negozio.

## Guida ai giochi

È la seconda voce del Gaming Center. Mostra i giochi di Steam che hai su questo PC, gli MMO e i giochi online più cercati. Per tutti gli altri basta scrivere il nome nella ricerca: ce ne sono circa 35.000, e capisce anche "ff14", "swtor" o "gta 5".

![La guida ai giochi: a sinistra l'elenco, a destra la scheda di The Elder Scrolls Online](guida-giochi.jpg)

Ogni scheda dice:

- **se il gioco parte**, e a quanti giocatori su Linux funziona;
- **quale Proton usare**. Di solito quello che Steam sceglie da solo. Un altro viene consigliato solo quando i numeri dicono chiaramente che va meglio;
- **quali opzioni di avvio accendere**, con scritto a cosa servono e quanti le usano;
- **se l'anti-cheat lo blocca**, del tutto o solo per l'online;
- **cosa provare se non parte**, in ordine.

**Il pulsante Prepara.** Quando a un gioco che hai su questo PC serve qualcosa, lo imposta NeferOS: installa GE-Proton se manca, chiude Steam, scrive Proton e opzioni di avvio e lo riapre sul gioco. Lo trovi nella scheda, in cima alla pagina per tutti i giochi insieme, e nell'avviso che compare mentre ne scarichi uno.

- Chiude Steam solo dopo averlo chiesto, e mai con un gioco aperto.
- Le opzioni di avvio che avevi scritto tu restano. Aggiunge quelle che mancano.
- Per tornare indietro apri la scheda del gioco, *Se non parte*, *Rimetti*.
- Con l'interruttore *Prepara da solo i giochi nuovi* non chiede più: lo fa quando Steam è chiuso, e solo per i giochi mai aperti in cui non hai già scelto tu. All'inizio è spento.

Proton e opzioni di avvio stanno in due file di Steam, `config/config.vdf` e `userdata/NUMERO/config/localconfig.vdf`. Cambiano solo le righe di quei giochi, e una copia di com'erano prima dell'ultima volta resta in `~/.local/share/neferos/steam`.

**Gli avvisi.** Se cominci a scaricare da Steam un gioco che non partirebbe, o a cui serve qualcosa, lo sai mentre lo scarichi. Per spegnerli: `systemctl --user mask --now neferos-guida.path`.

**Da dove vengono i consigli.** Ogni giorno un'azione di GitHub mette insieme fonti aperte e pubblica un file solo, che il Gaming Center scarica quando serve. Non c'è bisogno di aggiornare NeferOS. Il PC scarica sempre il file intero, quindi nessuno viene a sapere quali giochi hai.

| Fonte | Cosa dà | Ogni quanto cambia |
|---|---|---|
| [ProtonDB](https://www.protondb.com) | Le segnalazioni di chi gioca | Circa una volta al mese |
| [AreWeAntiCheatYet](https://areweanticheatyet.com) | Lo stato degli anti-cheat | Ogni pochi giorni |
| [Proton](https://github.com/ValveSoftware/Proton/wiki/Changelog) di Valve | I giochi appena sistemati in Proton Experimental, e le opzioni che Proton legge ancora | Ogni pochi giorni |
| [umu-protonfixes](https://github.com/Open-Wine-Components/umu-protonfixes) | I giochi con una correzione su misura in GE-Proton | Ogni pochi giorni |

Quando apri la scheda di un gioco, il Gaming Center chiede a ProtonDB anche il voto di oggi: in quel momento, e solo per quel gioco, il sito sa che lo stai guardando.

**Cosa non conta.** Le segnalazioni di chi ha giocato con un crack, o spegnendo l'anti-cheat, vengono scartate. Le opzioni di avvio arrivano da un elenco scritto a mano, mai copiate da quello che scrivono gli sconosciuti.

**Cosa non può fare.** Non garantisce che un gioco parta: dice cosa ha funzionato agli altri. DW-Proton, che serve a pochi giochi come Arknights: Endfield, va installato prima con ProtonPlus.

Per correggere un consiglio, o aggiungere una nota a un gioco, c'è [`guida/a-mano.json`](../guida/a-mano.json).

## Final Fantasy XIV con le mod

Nella sezione *Negozi e launcher* c'è un gruppo per questo gioco. XIVLauncher con Dalamud, TexTools e ReShade funzionano insieme, senza metterli nello stesso Lutris: ognuno sta per conto suo, e tutti lavorano sulla stessa cartella del gioco.

1. **XIVLauncher**, o la sua versione per Steam. Aprilo e fagli scaricare il gioco.
2. **TexTools**, installato da Lutris. Il Gaming Center gli fa trovare il gioco, le impostazioni di Dalamud e la cartella delle mod di Penumbra dove li cercherebbe su Windows. Se usi già Penumbra, prima di cominciare apri *Help* in TexTools e scegli *Start Over*: le due cose insieme possono litigare.
3. **ReShade per FFXIV**, con i filtri e i preset di [GPosingway](https://github.com/gposingway/gposingway). In gioco `Maiusc + F2` lo apre e `Maiusc + F3` accende e spegne i filtri. Dai tre puntini della sua scheda si spegne del tutto, utile dopo un aggiornamento del gioco.

**E GShade?** NeferOS non lo installa. Nel 2023 il suo autore ci ha messo dentro del codice che riavviava il PC a chi lo aggiornava in un certo modo. Dei suoi 318 filtri, 310 sono anche in GPosingway: i preset fatti per GShade si aprono qui, e quelli già presenti nella cartella del gioco vengono copiati da soli.

> **Square Enix vieta tutti i programmi non suoi**, e può sospendere l'account di chi li usa. Su World of Warcraft è meglio lasciar perdere i filtri grafici.

## Giochi e prestazioni

Kernel, driver e gran parte delle ottimizzazioni sono di Bazzite, e sono già buone. NeferOS aggiunge:

- **V-Cache automatica.** Su 7900X3D, 7950X3D, 9900X3D e 9950X3D solo metà dei core ha la 3D V-Cache. I giochi di Steam, Heroic, Epic, Faugus, Lutris e XIVLauncher vengono tenuti su quella metà, gli altri programmi restano liberi. Su tutte le altre CPU non succede nulla.
- **Aggiornamenti che aspettano.** Quelli automatici partono solo se non stai giocando. Se apri un gioco si fermano, e riprendono dopo da dove erano arrivati. Se giochi sempre, dopo una settimana partono lo stesso, in secondo piano. Per farli subito: *Aggiornamento del sistema* nel menu, oppure `ujust update`.
- **I consigli di ProtonDB funzionano.** Molti suggeriscono `gamemoderun %command%`: Bazzite non ha GameMode, e lì il gioco non partirebbe. Qui parte.
- **I tasti da Ctrl+F1 a Ctrl+F12 arrivano al gioco.** In World of Warcraft cambiano forma e posizione, ma KDE ne teneva una parte per sé. Le stesse funzioni restano sul tasto Windows: `Meta+F9` mostra le finestre aperte, `Meta+D` il desktop.
- **Gestione attività con `Ctrl + Maiusc + Esc`.** Come in Windows, e funziona anche sopra un gioco a tutto schermo. Apre Mission Center, se l'hai installato dal Gaming Center: per ogni programma mostra processore, memoria, disco e scheda video, e chiude quelli bloccati. Se non c'è, apre il Monitor di sistema di KDE, che resta comunque al suo posto con la sua scorciatoia, `Meta + Esc`.
- **Meno servizi accesi.** Le macchine virtuali restano spente finché non le accendi.
- **Accesso leggero.** I nuovi utenti non trovano Steam e il Portale di Bazzite già aperti.

**Se un gioco si blocca:** premi `Meta + Ctrl + Esc`, dove Meta è il tasto Windows, e fai clic sul gioco. Si chiude subito.

**V-Cache: controllare che funzioni.** Con un gioco di Steam aperto:

```bash
systemctl --user show 'app-steam-app*.scope' -p Id -p EffectiveCPUs
```

Un gioco che sfrutta molti core può andare peggio: misura con e senza, e se serve usa `ujust neferos-x3d escludi NUMERO`. Il numero è nell'indirizzo della pagina del gioco su Steam.

Per un gioco che non passa da quei negozi, metti `neferos-game` davanti al comando:

```bash
neferos-game comando
```

## Schermi 4K e HDR

NeferOS è uguale su schermi SDR e HDR: sfondi, icone e temi sono in SDR, e Plasma li adatta allo schermo.

- **Ingrandimento:** Plasma lo sceglie in base al monitor. Per cambiarlo: *Impostazioni di sistema → Schermo e video → Configurazione dello schermo → Scala*. Su un 4K da 27 o 32 pollici di solito va bene 150%.
- **Accendere l'HDR:** nella stessa pagina, *Abilita HDR*. Compare solo se il monitor lo supporta. Subito dopo usa *Calibra la luminosità HDR*, così il desktop non resta troppo scuro.
- **Giochi in HDR:** con una versione recente di GE-Proton, nelle opzioni di avvio di Steam scrivi `PROTON_ENABLE_WAYLAND=1 %command%`, poi attiva l'HDR nelle impostazioni del gioco. Se il gioco si chiude da solo, togli l'opzione e usa gamescope. Non ancora provato su NeferOS.

## Cosa controllare

- [ ] Barra in alto, dock e menu globale
- [ ] Temi Notte, Giorno e Automatico, anche in Dischi, Bazaar e in un'app Flatpak
- [ ] Pulsanti delle finestre a sinistra: chiudi, riduci, ingrandisci
- [ ] Un nuovo utente trova barra e dock già pronti
- [ ] Gaming Center: installa, avvia e disinstalla un programma
- [ ] Guida ai giochi: *Prepara* su un gioco che ne ha bisogno, per esempio The Elder Scrolls Online. Steam si chiude e si riapre, e nelle proprietà del gioco, alla voce Compatibilità, c'è *GE-Proton (sempre l'ultimo)*
- [ ] `Ctrl + Maiusc + Esc` apre la gestione attività, anche sopra un gioco a tutto schermo
- [ ] Il testo è nitido e senza bordi colorati
- [ ] Sospensione e ripresa
- [ ] Con un gioco aperto, `systemctl status uupd.service` non mostra un aggiornamento in corso
- [ ] HDR acceso e spento: il desktop si legge bene in tutti e due i casi
- [ ] Solo su PC: driver video, `ujust check-anticheat`, un gioco con V-Cache automatica e poi con `ujust neferos-x3d spento`
- [ ] Claude e ChatGPT si installano, si aprono e dopo l'accesso dal browser tornano da soli nella loro finestra
- [ ] Solo su PC: GeForce NOW si apre, Shadow PC mostra il video, Battle.net si installa da Lutris, il controller funziona in Xbox Cloud Gaming
- [ ] Solo su PC: una macchina virtuale Windows 11 e una Linux

## Problemi noti

- **In VMware compare solo l'avvio da rete:** la macchina è in modalità BIOS, oppure la ISO non è collegata. Controlla il firmware e *Connect at power on* nel lettore CD.
- **In VMware l'installazione sembra ferma su *layers needed*:** apri un terminale ed esegui `journalctl -k -g polled`. Se compaiono righe con `timeout, completion polled`, la causa è il disco NVMe virtuale: usa un disco SCSI con `pvscsi`.
- **L'installer di Bazzite resta nero:** riavvia e scegli *Basic Graphics Mode*.
- **In VMware lo schermo diventa nero dopo aver bloccato Windows o dopo una richiesta UAC:** usa *Suspend* e poi *Resume*.
- **In VMware la memoria cresce senza fermarsi:** spegni la macchina e disattiva *Accelerate 3D graphics*.
- **Il menu globale non compare in alcune app:** funziona con le app KDE e Qt, mentre molte app GTK ed Electron non lo supportano.
- **App Flatpak con aspetto diverso:** quelle fatte con le librerie recenti di GNOME prendono colori e pulsanti di NeferOS, come si è visto con Mission Center. Quelle KDE prendono i colori e non la forma dei pulsanti.

Con il driver Nvidia 620, presente nell'immagine `neferos-nvidia` a dicembre 2026:

- **Schermo nero per circa 3 secondi al risveglio del monitor o del PC:** difetto del driver. La [correzione](https://github.com/NVIDIA/open-gpu-kernel-modules/pull/1572) è stata proposta a Nvidia e non è ancora inclusa.
- **Desktop bloccato durante un gioco pesante:** può succedere quando la memoria video si riempie ([segnalazione](https://github.com/ublue-os/bazzite/issues/6398)). Abbassa la qualità delle texture.
- **Un secondo di ritardo con due monitor identici:** aggiungi l'opzione di avvio `nvidia_drm.fbdev=0`.

Se questi difetti danno fastidio, `neferos-nvidia-legacy` ha il driver 580, che supporta anche le RTX fino alla serie 50 e non ha il blocco nei giochi.

## Come viene costruita

GitHub Actions costruisce le tre immagini a ogni modifica e due volte a settimana, per seguire gli aggiornamenti di Bazzite. La build si ferma se cambia il kernel, se un'app di Bazzite viene tolta o cambiata, se manca un pezzo del tema o se un carattere non è quello previsto.

Le immagini passano da due canali:

| Canale | Chi lo aggiorna | A chi serve |
|---|---|---|
| `testing` | Ogni build, da sola | A chi prova |
| `latest` | Solo a mano, dopo una prova | A tutti gli altri |

Per provare una build, apri la sua pagina nella scheda Actions: in fondo c'è il comando `sudo bootc switch` da copiare. Se va bene, avvia **Promuovi a latest** dalla stessa scheda con il digest mostrato da `sudo bootc status`. L'immagine viene copiata, non ricostruita, quindi arriva a tutti identica a quella provata.

| Percorso | Contenuto |
|---|---|
| `Containerfile` | Punto di partenza della build |
| `build_files/` | Script eseguiti durante la build |
| `system_files/` | File copiati nel sistema: tema, comandi, configurazioni |
| `system_files/usr/share/neferos/gaming-center/` | Il Gaming Center: catalogo, finestra e motore |
| `guida/` | La guida ai giochi: il programma che la costruisce e le note scritte a mano |
| `build_files/native.py` | Controlla che le app di Bazzite restino com'erano, ed elenca le poche eccezioni |
| `build_files/aspetto/tema.py` | Crea i temi Notte e Giorno: colori, contrasto, pulsanti delle finestre |
| `sfondi/` | Codice che disegna gli sfondi |
| `strumenti/logo-terminale.py` | Disegna il logo del terminale |
| `strumenti/cerca-mela.py` | Controlla che nelle icone non ci sia il logo Apple |
| `.github/workflows/build.yml` | Elenco delle immagini e pubblicazione in `testing` |
| `.github/workflows/promuovi.yml` | Passaggio da `testing` a `latest` |
| `.github/workflows/guida.yml` | Ogni giorno ricostruisce la guida ai giochi e la pubblica nel ramo `guida` |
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
- [ ] Finire le icone: il tema ridisegna i loghi di molti programmi, che dovrebbero mostrare la loro icona originale
- [ ] Indicare dove trovare i sorgenti dei componenti GPL
