# Guida a NeferOS

**Italiano** · [English](en/README.md)

Come si usa tutti i giorni. Riguarda la versione KDE; quella con GNOME ha [la sua pagina](gnome.md), ma la parte sui giochi è la stessa.

> Questa guida è già aggiornata alla **RC 2**, in uscita il 9 gennaio 2027. Se nel tuo NeferOS manca ancora qualcosa, arriverà con quell'aggiornamento. Chi ha scelto il canale *Di prova* ha già tutto.

<!-- se: github -->
**Non ce l'hai ancora?** [Installarla](iso.md) · [Guardarla in una macchina virtuale](macchina-virtuale.md)

<!-- se: github -->
- [Primi passi](#primi-passi)
- [Se vieni da Windows](#se-vieni-da-windows)
- [Portale NeferOS](#portale-neferos)
- [Gaming Center](#gaming-center)
- [Guida ai giochi](#guida-ai-giochi)
- [Mod e addon](#mod-e-addon)
- [Giochi e prestazioni](#giochi-e-prestazioni)
- [Schermi 4K e HDR](#schermi-4k-e-hdr)
- [Aspetto](#aspetto)
- [Lingua](#lingua)
- [Comandi](#comandi)
- [Se qualcosa non va](#se-qualcosa-non-va)

## Primi passi

1. **Collegati a Internet**, se non l'hai fatto mentre la installavi. Il Wi-Fi si sceglie dall'icona della rete, nella barra.
2. **Guarda il [Portale NeferOS](#portale-neferos).** Si apre da solo al primo accesso. Ti chiede come vuoi la barra, quella di NeferOS o una in basso come su Windows. Poi scegli il tema e installi i programmi che usi, e in cima c'è scritto se la scheda video è pronta. Dopo lo ritrovi nel menu.
3. **Apri Steam** ed entra con il tuo account. I giochi per Windows si scaricano e si avviano come gli altri.
4. **Se compare un avviso, premi Prepara.** Mentre scarichi un gioco, NeferOS controlla se gli serve qualcosa. Di solito non serve niente e non vedi nulla.
5. **Giochi anche fuori da Steam?** Epic, GOG, Battle.net, EA, Ubisoft e gli altri si installano dal [Gaming Center](#gaming-center), l'icona viola nel dock.
6. **Per tutti gli altri programmi c'è Bazaar**, il banco del mercato nel dock. Cerchi il nome e premi installa, senza scaricare niente dai siti.
7. **Riavvia ogni tanto.** Gli aggiornamenti si preparano da soli e diventano attivi al riavvio.

![Due avvisi mentre Steam scarica: a The Elder Scrolls Online serve GE-Proton, e c'è il pulsante Prepara; Apex Legends su Linux non si può giocare](avvisi.jpg)

## Se vieni da Windows

Molte scorciatoie sono le stesse.

| In Windows | In NeferOS |
|---|---|
| Menu Start | Il logo di NeferOS, oppure il tasto `Windows` |
| Barra delle applicazioni | Può stare in basso come su Windows: te lo chiede NeferOS al primo accesso. [Barra come su Windows](#barra-come-su-windows) |
| Cerca | `Alt + Spazio`: programmi, impostazioni e file |
| Gestione attività | `Ctrl + Maiusc + Esc`, uguale |
| Esplora file | `Windows + E`, uguale |
| Impostazioni | `Windows + I`, uguale |
| Cattura dello schermo | `Windows + Maiusc + S`, uguale, oppure `Stamp` |
| Mostra desktop | `Windows + D`, uguale |
| Questo PC, Cestino e cartelle sul desktop | Si scelgono nel Portale, sotto *Aspetto*. [Icone sul desktop](#icone-sul-desktop) |
| Il disco `C:` di Windows | In *Questo PC*, nel Portale, con gli altri dischi |
| Cambia finestra, chiudi finestra | `Alt + Tab` e `Alt + F4`, uguali |
| Blocca il PC | `Windows + L`, uguale |
| Microsoft Store | Bazaar, nel dock |
| Un file `.exe` | Dal Gaming Center: Faugus Launcher per un gioco, Bottles per un programma |
| Windows, se sul PC c'è anche lui | Si sceglie all'accensione, oppure con *Riavvia in Windows* fra i programmi. [Come convivono](iso.md#accanto-a-windows) |

**Se un gioco si blocca:** premi `Windows + Ctrl + Esc` e fai clic sul gioco. Si chiude subito.

## Portale NeferOS

Si apre da solo al primo accesso, e poi sta nel menu. Raccoglie in una finestra quello che si può fare con questo PC, spiegato con parole semplici. Accanto a ogni voce vedi l'impostazione attuale. Se non sai dove cercare scrivilo in alto: «cuffie», «office» o «ssh» portano al punto giusto.

![Il Portale NeferOS alla prima pagina: scelta del tema, store di giochi e programmi di tutti i giorni](portale.jpg)

| Sezione | Cosa c'è |
|---|---|
| **Aspetto** | Lo stile, NeferOS o WhiteSur, di notte, di giorno o automatico. La barra, lo sfondo e le icone sul desktop |
| **Giochi** | Quello che sta intorno al Gaming Center: DLSS e FSR per tutti i giochi, plugin per Steam a tutto schermo, gioco da un altro schermo |
| **Programmi** | Browser, chat, ufficio, foto e video, già scelti. Tutti gli altri sono in Bazaar |
| **Film e musica** | Netflix, RaiPlay, DAZN, Spotify e gli altri, ognuno nella sua finestra |
| **Questo PC** | I dischi, lo spazio che resta e le tue cartelle |
| **Dispositivi** | Bluetooth, schermo e HDR, luci, mouse, controller, cuffie, TV e dischi |
| **Sistema** | Energia, percentuale della batteria, riposo, lingua, macchine virtuali, e la scelta fra NeferOS e Windows all'accensione |
| **Aggiornamenti** | La versione nuova si cerca, si scarica e si applica da qui. Ci sono anche il canale e il ritorno alla versione precedente |
| **Aiuto** | Non si sente niente, un gioco non si chiude, dopo un aggiornamento va peggio. Ci sono anche la tabella per chi viene da Windows e i moduli per segnalare un problema o lasciare un feedback |

![La sezione Sistema del Portale: accanto a ogni voce c'è l'impostazione attuale, come Bilanciato e Il PC resta acceso](portale-sistema.jpg)

### Aggiornamenti

NeferOS cerca una versione nuova una volta al giorno, la scarica mentre usi il PC e la mette da parte. Vale dal riavvio dopo, quando vuoi tu: da sola non riavvia mai.

![La pagina Aggiornamenti del Portale: un anello d'oro, la versione attuale e il pulsante Cerca adesso](aggiornamenti.jpg)

- **Per farlo subito** premi *Cerca adesso*. L'anello si riempie mentre scarica, e la finestra si può chiudere. Quando la versione nuova è pronta ti chiede se riavviare. Se fai altro, o hai chiuso la finestra, ti arriva una notifica con gli stessi pulsanti: *Riavvia adesso* e *Più tardi*.
- **Se con la versione nuova qualcosa va peggio**, da qui torni a quella precedente, che resta sempre sul disco.
- **Se la tua scheda video vuole un'altra edizione**, il Portale lo dice e ci passa. Succede installando con la ISO di un'altra scheda, o cambiando scheda.
- **La finestra di Bazzite** resta nel menu, si chiama *Aggiornamento del sistema* e fa lo stesso lavoro.

<details>
<summary><b>E il Portale di Bazzite?</b></summary>

Resta nel menu, com'era. Molte voci del nostro usano proprio i suoi comandi, e li leggono dal suo file a ogni apertura: se Bazzite ne cambia uno cambia anche qui, e se ne aggiunge uno compare sotto *Novità di Bazzite*. Mancano apposta quelle che riporterebbero il PC a Bazzite: al loro posto ci sono il canale e la versione precedente di NeferOS.

Quando serve la password la chiede il Portale. Le poche voci che fanno domande in inglese si aprono nel terminale.

</details>

## Gaming Center

È l'icona viola nel dock, accanto a Lutris. Installa quello che serve per giocare e poi lo avvia. Si può cercare anche il nome di un gioco: "wow" porta a Battle.net, "fortnite" a Epic e a GeForce NOW.

![Il Gaming Center alla pagina Store e launcher: Steam è pronto da avviare, accanto Heroic, Battle.net, EA e gli altri con il pulsante Installa](gaming-center.jpg)

| Sezione | Cosa c'è |
|---|---|
| **Guida ai giochi** | Cosa serve a ogni gioco per partire, e il pulsante che lo imposta in Steam: vedi [sotto](#guida-ai-giochi) |
| **Store e launcher** | Steam, Heroic (Epic, GOG e Amazon), Battle.net, EA, Ubisoft, Rockstar, Epic, itch, Final Fantasy XIV, i launcher di Minecraft, Roblox e RuneScape, più Lutris, Faugus e Bottles |
| **Mod e addon** | Per [Final Fantasy XIV](#final-fantasy-xiv-con-le-mod), World of Warcraft e AION 2, e Amethyst per le mod dei giochi in solitaria: vedi [sotto](#mod-e-addon) |
| **Proton** | GE-Proton, che poi si aggiorna da solo, e una riga di opzioni di avvio per Steam già pronta da copiare |
| **Strumenti** | Discord, registrazione e dirette, gestione attività, contatore degli FPS, scheda video, ventole, DLSS, FSR e XeSS, VPN, controller, mouse, volanti e luci |
| **Emulatori** | RetroDECK, RetroArch e gli emulatori delle singole console |
| **Ottimizzazioni** | Quelle già attive, controllate sul momento, e quelle da accendere: profilo di energia, DLSS o FSR, V-Cache, scheduler, anti-cheat |
| **Cloud gaming** | GeForce NOW, Xbox Cloud Gaming, Amazon Luna, Boosteroid e Shadow PC. Per giocare da un altro PC o da una console di casa: Sunshine, Moonlight, Steam Link, chiaki-ng e XStreaming |
| **Assistenti AI** | Claude, ChatGPT, Gemini e Copilot |

<details>
<summary><b>Da dove arrivano i programmi</b></summary>

- **Quasi tutti da Flathub**, installati per tutto il PC e aggiornati insieme al sistema. Amethyst e DLSS Updater arrivano allo stesso modo, ma dal deposito firmato di chi li fa.
- **GeForce NOW dal deposito di NVIDIA**, che lo pubblica per conto suo. NVIDIA lo supporta ufficialmente solo su Ubuntu. Se la finestra non si apre: `flatpak override --user --nosocket=wayland com.nvidia.geforcenow`. Vuole una scheda video che decodifichi H.264 o H.265 con Vulkan: se manca, per esempio in una macchina virtuale, si chiude con l'errore 0xC0F11312. In quel caso il Gaming Center te lo dice prima di avviarlo: puoi provare lo stesso, o aprirlo nel browser, che usa il processore.
- **Battle.net, EA, Ubisoft, Rockstar, TexTools e il launcher ufficiale di Final Fantasy XIV** sono programmi per Windows: li installa Lutris, e il Gaming Center li mostra quando ha finito.
- **Shadow PC dal sito di Shadow**, che lo pubblica come AppImage. Il Gaming Center controlla l'impronta SHA-512 e lo mette nel menu; poi si aggiorna da solo. Se il video non parte c'è la versione nel browser, dai tre puntini della sua scheda, che si ferma a 1440p e 60 Hz.
- **WowUp dalla sua pagina su GitHub**, come AppImage, con lo stesso controllo dell'impronta.
- **Xbox, Luna e Boosteroid** girano nel browser, in una finestra tutta loro. Se manca un browser adatto viene installato Chrome, con il permesso di vedere i controller.
- **Claude e ChatGPT dal deposito di chi li fa**: sono i client ufficiali per Linux, ancora in prova. Anthropic pubblica un `.deb` per Ubuntu e Debian, OpenAI un `.rpm` per Fedora 43 e 44, quindi NeferOS non è fra i sistemi che supportano. Il Gaming Center controlla la firma, li apre in `~/.local/share/neferos/programmi` senza toccare il sistema e cerca versioni nuove una volta al giorno, mai mentre giochi. ChatGPT scarica 600 MB e occupa circa 3 GB dopo il primo avvio.
- **Gemini e Copilot** si aprono nel browser: Google e Microsoft non fanno un client per Linux.
- **Sunshine e CoolerControl** li installa il Portale con i comandi di Bazzite, perché hanno bisogno di permessi di sistema. Il Gaming Center porta lì, e poi li avvia.
- **GE-Proton** dalla sua pagina ufficiale su GitHub, controllato con l'impronta SHA-512 prima di essere installato. In Steam si chiama *GE-Proton (sempre l'ultimo)*: una volta al giorno cerca una versione nuova, uscita da almeno due giorni, circa 600 MB, mai mentre giochi, e i giochi che lo usano ci passano da soli.

I loghi di Claude, ChatGPT, Gemini e Copilot sono marchi di Anthropic, OpenAI, Google e Microsoft. Il progetto non ne contiene copie: li scarica il Gaming Center dai loro siti, quando apri la sezione. Lo stesso fa il Portale con Netflix, YouTube e gli altri servizi di *Film e musica*. NeferOS non è legato a nessuna di queste aziende.

</details>

## Guida ai giochi

È la seconda voce del Gaming Center. Mostra i giochi di Steam che hai su questo PC, gli MMO e i giochi online più cercati. Per tutti gli altri basta scrivere il nome nella ricerca: ce ne sono circa 35.000, e capisce anche "ff14", "swtor" o "gta 5".

![I giochi di Steam sul PC: sotto ogni nome c'è scritto se gira, e in cima il pulsante Prepara](guida-giochi.jpg)

Ogni scheda dice:

- **se il gioco parte**, e a quanti giocatori su Linux funziona;
- **quale Proton usare**. Di solito quello che Steam sceglie da solo. Un altro viene consigliato solo quando i numeri dicono chiaramente che va meglio;
- **quali opzioni di avvio accendere**, con scritto a cosa servono e quanti le usano;
- **se l'anti-cheat lo blocca**, del tutto o solo per l'online;
- **cosa provare se non parte**, in ordine;
- **quante ore ci hai giocato**, quando l'ultima volta e quanto spazio occupa, se è su questo PC. Da lì si può anche disinstallare.

![La scheda di The Elder Scrolls Online: gira a 51 giocatori su 53, gli serve GE-Proton, e il pulsante Prepara lo mette](guida-scheda.jpg)

Non può garantire che un gioco parta: dice cosa ha funzionato agli altri.

### Il pulsante Prepara

Quando a un gioco che hai su questo PC serve qualcosa, lo imposta NeferOS: installa GE-Proton se manca, chiude Steam, scrive Proton e opzioni di avvio e lo riapre sul gioco. Lo trovi nella scheda, in cima alla pagina per tutti i giochi insieme, e nell'avviso che compare mentre ne scarichi uno.

- Chiude Steam solo dopo averlo chiesto, e mai con un gioco aperto.
- L'avviso resta sullo schermo finché non rispondi, al massimo dieci minuti. Se hai già scelto tu un Proton per quel gioco, non compare.
- Le opzioni di avvio che avevi scritto tu restano. Aggiunge quelle che mancano.
- Per tornare indietro apri la scheda del gioco, *Se non parte*, *Rimetti*.
- Con l'interruttore *Prepara da solo i giochi nuovi* non chiede più: lo fa quando Steam è chiuso, e solo per i giochi mai aperti in cui non hai già scelto tu. All'inizio è spento.

DW-Proton, che serve a pochi giochi come Arknights: Endfield, va installato prima con ProtonPlus.

**Non vuoi gli avvisi?** `systemctl --user mask --now neferos-guida.path`

<details>
<summary><b>Cosa cambia in Steam</b></summary>

Proton e opzioni di avvio stanno in due file di Steam, `config/config.vdf` e `userdata/NUMERO/config/localconfig.vdf`. Cambiano solo le righe di quei giochi, e una copia di com'erano prima dell'ultima volta resta in `~/.local/share/neferos/steam`.

</details>

<details>
<summary><b>Da dove vengono i consigli</b></summary>

Ogni giorno un'azione di GitHub mette insieme fonti aperte e pubblica un file solo, che il Gaming Center scarica quando serve. Non c'è bisogno di aggiornare NeferOS. Il PC scarica sempre il file intero, quindi nessuno viene a sapere quali giochi hai.

| Fonte | Cosa dà | Ogni quanto cambia |
|---|---|---|
| [ProtonDB](https://www.protondb.com) | Le segnalazioni di chi gioca | Circa una volta al mese |
| [AreWeAntiCheatYet](https://areweanticheatyet.com) | Lo stato degli anti-cheat | Ogni pochi giorni |
| [Proton](https://github.com/ValveSoftware/Proton/wiki/Changelog) di Valve | I giochi appena sistemati in Proton Experimental, e le opzioni che Proton legge ancora | Ogni pochi giorni |
| [umu-protonfixes](https://github.com/Open-Wine-Components/umu-protonfixes) | I giochi con una correzione su misura in GE-Proton | Ogni pochi giorni |

Quando apri la scheda di un gioco, il Gaming Center chiede a ProtonDB anche il voto di oggi: in quel momento, e solo per quel gioco, il sito sa che lo stai guardando.

Le segnalazioni di chi ha giocato con un crack, o spegnendo l'anti-cheat, vengono scartate. Le opzioni di avvio arrivano da un elenco scritto a mano, mai copiate da quello che scrivono gli sconosciuti.

Per correggere un consiglio, o aggiungere una nota a un gioco, c'è [`guida/a-mano.json`](../guida/a-mano.json).

</details>

## Mod e addon

Hanno una sezione loro nel Gaming Center. Dove l'account corre un rischio, c'è scritto.

- **World of Warcraft:** CurseForge, con il suo programma ufficiale, oppure WowUp, che è a codice aperto. La versione *CurseForge* di WowUp prende gli stessi addon, la versione *Wago* quelli di Wago, TukUI e GitHub. La prima volta chiedono dov'è il gioco: con Battle.net installato dal Gaming Center è `Games/battlenet/drive_c/Program Files (x86)/World of Warcraft`.
- **AION 2:** si installa da Steam. Il misuratore dei tuoi danni è nel gioco, con `Ctrl + X`. Quelli esterni qui non funzionano, perché leggono la rete con un driver di Windows.
- **Giochi in solitaria:** Amethyst fa quello che su Windows fa Vortex, con le mod di Nexus Mods e Thunderstore per un centinaio di giochi.

### Final Fantasy XIV con le mod

XIVLauncher con Dalamud, TexTools e ReShade funzionano insieme, senza metterli nello stesso Lutris: ognuno sta per conto suo, e tutti lavorano sulla stessa cartella del gioco.

1. **XIVLauncher**, o la sua versione per Steam. Aprilo e fagli scaricare il gioco.
2. **TexTools**, installato da Lutris. Il Gaming Center gli fa trovare il gioco, le impostazioni di Dalamud e la cartella delle mod di Penumbra dove li cercherebbe su Windows. Se usi già Penumbra, prima di cominciare apri *Help* in TexTools e scegli *Start Over*: le due cose insieme possono litigare.
3. **ReShade per FFXIV**, con i filtri e i preset di [GPosingway](https://github.com/gposingway/gposingway). In gioco `Maiusc + F2` lo apre e `Maiusc + F3` accende e spegne i filtri. Dai tre puntini della sua scheda si spegne del tutto, utile dopo un aggiornamento del gioco.

Per misurare danni e cure c'è **IINACT**, al posto di ACT. È un plugin: il Gaming Center apre la pagina che spiega come aggiungerlo dal gioco.

**E GShade?** NeferOS non lo installa. Nel 2023 il suo autore ci ha messo dentro del codice che riavviava il PC a chi lo aggiornava in un certo modo. Dei suoi 318 filtri, 310 sono anche in GPosingway: i preset fatti per GShade si aprono qui, e quelli già presenti nella cartella del gioco vengono copiati da soli.

> **Square Enix vieta tutti i programmi non suoi**, e può sospendere l'account di chi li usa. Su World of Warcraft gli addon sono ammessi, ma è meglio lasciar perdere i filtri grafici.

## Giochi e prestazioni

Kernel, driver e gran parte delle ottimizzazioni sono di Bazzite, e sono già buone. NeferOS aggiunge questo, senza che tu debba fare niente:

- **V-Cache automatica.** Su 7900X3D, 7950X3D, 9900X3D e 9950X3D solo metà dei core ha la 3D V-Cache. I giochi di Steam, Heroic, Epic, Faugus, Lutris e XIVLauncher vengono tenuti su quella metà, gli altri programmi restano liberi. Su tutte le altre CPU non succede nulla.
- **Aggiornamenti che aspettano.** Quelli automatici partono solo se non stai giocando. Se apri un gioco si fermano, e riprendono dopo da dove erano arrivati. Se giochi sempre, dopo una settimana partono lo stesso, in secondo piano. Per farli subito: Portale, [*Aggiornamenti*](#aggiornamenti).
- **Gli shader non si rifanno ogni volta.** Un gioco li prepara la prima volta che gli servono, e in quel momento va a scatti. Il driver li tiene da parte per le volte dopo, ma di suo si ferma a 1 GB o poco più: un gioco grosso lo riempie da solo, e a ogni avvio ricomincia. Qui può tenerne fino a 10 GB.
- **Un download non inceppa il gioco.** Quello che si scarica resta prima in memoria, e va sul disco dopo, tutto insieme: in quel momento chi deve leggere aspetta. Qui ci va un po' alla volta. Misurato mentre un altro programma scrive 5 GB: le attese che si notano sono quasi la metà, e i 5 GB finiscono prima.
- **I consigli di ProtonDB funzionano.** Molti suggeriscono `gamemoderun %command%`: Bazzite non ha GameMode, e lì il gioco non partirebbe. Qui parte.
- **I tasti da Ctrl+F1 a Ctrl+F12 arrivano al gioco.** In World of Warcraft cambiano forma e posizione, ma KDE ne teneva una parte per sé. Le stesse funzioni restano sul tasto Windows: `Windows + F9` mostra le finestre aperte, `Windows + D` il desktop.
- **Gestione attività con `Ctrl + Maiusc + Esc`**, anche sopra un gioco a tutto schermo. Apre Mission Center, se l'hai installato dal Gaming Center: per ogni programma mostra processore, memoria, disco e scheda video, e chiude quelli bloccati. Se non c'è, apre il Monitor di sistema di KDE, che resta comunque al suo posto con la sua scorciatoia, `Windows + Esc`.
- **Meno cose accese.** Le macchine virtuali restano spente finché non le accendi, e i nuovi utenti non trovano Steam e il Portale di Bazzite già aperti.

### V-Cache nel dettaglio

Per controllare che funzioni, con un gioco di Steam aperto:

```bash
systemctl --user show 'app-steam-app*.scope' -p Id -p EffectiveCPUs
```

Un gioco che sfrutta molti core può andare peggio: misura con e senza, e se serve usa `ujust neferos-x3d escludi NUMERO`. Il numero è nell'indirizzo della pagina del gioco su Steam.

Per un gioco che non passa da quegli store, metti `neferos-game` davanti al comando:

```bash
neferos-game comando
```

## Schermi 4K e HDR

NeferOS è uguale su schermi SDR e HDR: sfondi, icone e temi sono in SDR, e Plasma li adatta allo schermo.

- **Ingrandimento:** Plasma lo sceglie in base al monitor. Per cambiarlo: *Impostazioni di sistema → Schermo e video → Configurazione dello schermo → Scala*. Su un 4K da 27 o 32 pollici di solito va bene 150%.
- **Accendere l'HDR:** nella stessa pagina, *Abilita HDR*. Compare solo se il monitor lo supporta. Subito dopo usa *Calibra la luminosità HDR*, così il desktop non resta troppo scuro.
- **Giochi in HDR:** scegli GE-Proton, nelle opzioni di avvio di Steam scrivi `PROTON_ENABLE_WAYLAND=1 %command%` e poi attiva l'HDR nelle impostazioni del gioco. Le altre opzioni che si trovano in giro, come `PROTON_ENABLE_HDR=1` e `DXVK_HDR=1`, non servono più. Se nel gioco l'HDR non compare, rifai *Calibra la luminosità HDR* e tieni la luminosità normale sotto il massimo del monitor: quando sono uguali, il gioco crede che lo schermo non sia HDR. Se il gioco si chiude da solo, togli l'opzione.

## Aspetto

NeferOS ha due temi: **Notte**, blu notte e oro, e **Giorno**, sabbia e oro. Si cambiano dal Portale NeferOS, o in *Impostazioni di sistema → Impostazioni rapide*. Con **Automatico** KDE passa dall'uno all'altro all'alba e al tramonto.

![NeferOS Notte: gestore file e terminale scuri sullo sfondo Dune al crepuscolo](desktop-notte.jpg)

![NeferOS Giorno: le stesse finestre, chiare, sullo sfondo Dune di giorno](desktop-giorno.jpg)

Se preferisci un aspetto come quello del Mac c'è **WhiteSur**, il tema di [Vince Liuice](https://github.com/vinceliuice/WhiteSur-kde), chiaro o scuro. Si sceglie nel Portale, in *Aspetto → Stile*. Cambiano finestre, menu, barra, terminale e icone: cartelle azzurre, e i programmi nel riquadro arrotondato. Lo sfondo resta quello di NeferOS. I programmi già aperti cambiano del tutto quando li riapri. Per tornare indietro basta scegliere di nuovo **NeferOS**.

![WhiteSur scuro: gestore file e terminale grigi, con i pulsanti rosso, giallo e verde](whitesur-notte.jpg)

![WhiteSur chiaro: le stesse finestre, bianche](whitesur-giorno.jpg)

Mentre il PC parte si accende l'eclisse della schermata di accesso, e quando l'anello è chiuso sei arrivato. Se il disco è cifrato, la password si scrive lì dentro. Quando spegni, l'ultimo a restare acceso è il diamante.

![Tre momenti dell'accensione: solo il diamante, mezzo anello, l'eclisse intera](avvio.jpg)

- **Pulsanti delle finestre:** diamante pieno per chiudere, mezzo per ridurre, vuoto per ingrandire. In WhiteSur sono rosso, giallo e verde.
- **Icone:** cartelle, cestino e programmi di sistema hanno le nostre, e con WhiteSur quelle sue. Giochi e assistenti AI tengono sempre la loro, quella ufficiale. Quelle dei servizi nel Portale e nel Gaming Center le scarica il PC la prima volta che le vedi, dalla pagina della loro app o dal loro sito.
- **Terminale:** segue lo stile e il tema. Il saluto con il logo si nasconde con `ujust toggle-user-motd`.
- **Batteria:** sui portatili l'icona nella barra mostra anche la percentuale. Si toglie dal Portale, in *Sistema*.
- **Dopo un aggiornamento** le novità dell'aspetto arrivano da sole al primo accesso, senza toccare quello che hai scelto tu nelle Impostazioni.

### Barra come su Windows

Di suo NeferOS ha una barra in alto e il dock in basso. Se arrivi da Windows e vuoi ritrovarti subito, in *Portale → Aspetto → Barra* scegli **Come su Windows**: una barra sola in basso, con il menu a sinistra, i programmi e l'ora con la data. I pulsanti delle finestre vanno a destra e sono quelli che conosci: trattino, quadrato e X, che diventa rossa quando ci passi sopra. Lo stile WhiteSur si tiene i suoi tre cerchi. Sul desktop compaiono Questo PC e il Cestino.

![Il desktop con la barra in basso: menu a sinistra, programmi, ora e data a destra. Sul desktop Questo PC e il Cestino](barra-windows.jpg)

Le app che hai fissato sono le stesse in tutte e due, e quello che aggiungi a una barra lo ritrovi quando ci torni. Questa scelta c'è solo nella versione KDE.

### Icone sul desktop

Il desktop parte vuoto. Se lo preferisci come su Windows, in *Portale → Aspetto → Icone sul desktop* scegli che cosa tenerci: Questo PC, i tuoi file, Documenti, Scaricati, Immagini, Musica, Video, Rete, Cestino, Gaming Center e Portale. Un clic le mette, un altro le toglie. Si aprono con due clic. Sulla versione KDE le sposti dove vuoi, e restano lì.

![Il desktop con le icone a sinistra, e davanti la pagina Questo PC del Portale con i dischi e le cartelle](questo-pc.jpg)

**Questo PC** mostra tutti i dischi, anche quello di Windows e quelli dei giochi. Se un disco non è ancora aperto basta farci clic.

## Lingua

Dalla chiavetta si parte in italiano, e all'inglese si passa dalla prima finestra. Quella del sistema si sceglie poi nella prima pagina dell'installatore.

Portale, Gaming Center, guida ai giochi, avvisi e comandi parlano italiano e inglese, e seguono la lingua del sistema. Con il sistema in un'altra lingua sono in inglese. I comandi hanno anche un nome inglese: `neferos-look`, `neferos-startup` e `neferos-report`.

Il correttore ortografico c'è in tutte e due le lingue.

Si cambia in *Impostazioni di sistema → Lingua e ora → Regione e lingua*, e vale dal prossimo accesso. Ci si arriva anche dal Portale: *Sistema → Lingua di menu e programmi*. Le scritte della schermata di avvio sono in tutte e due le lingue, perché lì il PC non sa ancora chi sta per accedere.

## Comandi

Si scrivono nel terminale, l'icona con `>` nel dock. Nessuno è indispensabile. Per l'elenco completo, con quelli di Bazzite: `ujust --choose`.

| Comando | Cosa fa |
|---|---|
| `ujust neferos-aspetto` | Riapplica il tema e rimette la barra e il dock di NeferOS (`giorno` per la versione chiara, `notte whitesur` o `giorno whitesur` per l'altro stile) |
| `ujust neferos-virt on` | Accende le macchine virtuali, come fa anche il Gestore macchine virtuali (`off` per spegnerle, `stato` per controllare) |
| `ujust neferos-x3d stato` | Mostra se i giochi usano i core con la V-Cache (`auto` e `spento` per cambiare) |
| `ujust neferos-x3d escludi NUMERO` | Lascia tutti i core a un gioco di Steam (`includi` per tornare indietro) |
| `ujust neferos-avvio leggero` | Non apre Steam e il Portale di Bazzite a ogni accesso (`completo` per riaverli) |
| `ujust neferos-rapporto` | Mostra un riassunto del sistema, utile per segnalare un problema |
| `ujust check-anticheat` | Controllo di Bazzite per i giochi con Easy Anti-Cheat v2 |

## Se qualcosa non va

- **Un gioco non parte:** apri la sua scheda nella [guida ai giochi](#guida-ai-giochi). In fondo, *Se non parte* elenca cosa provare, in ordine.
- **Un programma non si installa, e il Gaming Center dice che chi lo fa ha appena cambiato versione:** riprova fra qualche giorno. Succede con quelli che Flathub può solo scaricare dal sito di chi li fa, come TeamSpeak: finché non si aggiorna, cerca un file che non c'è più.
- **Qualcosa si è rotto dopo un aggiornamento:** [torna alla versione precedente](iso.md#tornare-indietro). I tuoi file restano dove sono.
- **All'accensione resta tutto nero, o il disegno è rovinato:** nell'[elenco dei sistemi](iso.md#tornare-indietro) premi `e`, aggiungi ` plymouth.enable=0` in fondo alla riga che comincia con `linux` e premi `F10`: il PC parte senza disegno. Dal menu «Che cosa avvio?» all'elenco si arriva con `Esc`. Se era quello, lo spegni per sempre con `sudo rpm-ostree kargs --append=plymouth.enable=0`.
- **La luce fa il giro ma il desktop non arriva:** premi `Esc`. Al posto del disegno compaiono i messaggi del sistema, e l'ultima riga dice che cosa sta aspettando.
- **Barra, dock o colori sono sbagliati:** `ujust neferos-aspetto` rimette tutto a posto.
- **Il menu globale non compare in alcune app:** funziona con le app KDE e Qt, mentre molte app GTK ed Electron non lo supportano.
- **Il PC si addormenta da solo, o vuoi che lo faccia:** nel Portale, in *Sistema*, c'è *Se ti allontani*. Con la corrente attaccata NeferOS resta acceso, così un download arriva in fondo. Lo schermo si spegne lo stesso.
- **Un'app Flatpak ha un aspetto diverso:** quelle fatte con le librerie recenti di GNOME prendono colori e pulsanti di NeferOS. Quelle KDE prendono i colori e non la forma dei pulsanti.

Con il driver Nvidia 620, presente nell'immagine `neferos-nvidia` a dicembre 2026:

- **Schermo nero per circa 3 secondi al risveglio del monitor o del PC:** difetto del driver. La [correzione](https://github.com/NVIDIA/open-gpu-kernel-modules/pull/1572) è stata proposta a Nvidia e non è ancora inclusa.
- **Schermo che resta nero al risveglio, con un cavo HDMI:** il PC è acceso, è il driver che non riaccende lo schermo. Stacca e riattacca il cavo. È successo con una RTX 4090, e [altri l'hanno segnalato a Nvidia](https://forums.developer.nvidia.com/t/391844).
- **Desktop bloccato durante un gioco pesante:** può succedere quando la memoria video si riempie ([segnalazione](https://github.com/ublue-os/bazzite/issues/6398)). Abbassa la qualità delle texture.
- **Un secondo di ritardo con due monitor identici:** aggiungi l'opzione di avvio `nvidia_drm.fbdev=0`.

Se questi difetti danno fastidio, `neferos-nvidia-legacy` ha il driver 580, che supporta anche le RTX fino alla serie 50 e non ha il blocco nei giochi. Si cambia con lo stesso comando del [passaggio da Bazzite](iso.md#da-bazzite-senza-reinstallare).

### Segnalare un problema

Se qui non c'è la risposta, apri il Portale, vai in *Aiuto* e premi *Segnala* accanto a *Segnala un problema*. Il Portale copia il rapporto del PC e apre il modulo su GitHub: incolla il rapporto nell'ultima casella. Serve un account GitHub, che è gratuito, e quello che scrivi è pubblico.

Nello stesso punto trovi *Lascia un feedback*, per dirci com'è andata sul tuo PC anche se funziona tutto, e *Proponi un'idea*.

Se il Portale non si apre, i moduli sono [su GitHub](https://github.com/Neferion/neferos/issues/new/choose) e il rapporto si crea con `ujust neferos-rapporto`. Non scrivere a Bazzite: delle modifiche di NeferOS non sanno niente.
