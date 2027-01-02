"""Quello che c'è nel Portale NeferOS, sezione per sezione.

Tre tipi di voci:
  Bazzite    una voce del Portale di Bazzite, con il suo nome (id) e i nostri testi. Comandi e stato li legge bazzite.py dal
             suo file, yafti.yml, a ogni apertura: se Bazzite li cambia qui sono già quelli nuovi, e se toglie una voce sparisce
             anche da qui. Una voce che non conosciamo finisce in "Novità di Bazzite", con i testi suoi.
  Voce       un programma da installare o un servizio nel browser: è la stessa del Gaming Center, vedi catalogo.py
  Nostra     una riga scritta da noi: cosa fa sta in finestra.py, sotto lo stesso nome
"""

from dataclasses import dataclass, field

from catalogo import PLAY, Voce
from catalogo import Gruppo as GruppoProgrammi
from lingua import ITALIANO, dico


def _traduci(voce, *campi):
    """Mette nella lingua di questo PC i campi che una persona legge. In inglese si cerca con le parole inglesi, e quelle italiane restano buone."""
    for campo in campi:
        object.__setattr__(voce, campo, dico(getattr(voce, campo)))
    if hasattr(voce, "cerca") and not ITALIANO:
        object.__setattr__(voce, "cerca", f"{voce.cerca} {dico(voce.cerca)}")


@dataclass(frozen=True)
class Bazzite:
    id: str
    nome: str
    testo: str
    pulsante: str = ""       # per le voci che fanno una cosa sola
    opzioni: dict = field(default_factory=dict, hash=False)  # i nomi delle scelte, quando non sono quelli soliti
    terminale: bool = False  # fa domande, o mostra un risultato da leggere: si apre in un terminale
    chiedi: str = ""         # prima di cominciare, cosa succede
    riavvio: bool = False    # vale dal prossimo riavvio
    accesso: bool = False    # vale dal prossimo accesso
    cerca: str = ""
    scheda: str = ""         # serve solo con una scheda video di questa marca
    stati: dict = field(default_factory=dict, hash=False)    # com'è adesso, quando non bastano le parole solite
    fa: tuple = ()           # le scelte che fanno una cosa e basta, e quindi non dicono com'è adesso

    def __post_init__(self):
        _traduci(self, "nome", "testo", "pulsante", "chiedi")
        for campo in ("opzioni", "stati"):
            object.__setattr__(self, campo, {scelta: dico(scritta) for scelta, scritta in getattr(self, campo).items()})


@dataclass(frozen=True)
class Nostra:
    id: str
    nome: str
    testo: str = ""
    pulsante: str = ""
    cerca: str = ""

    def __post_init__(self):
        _traduci(self, "nome", "testo", "pulsante")


@dataclass(frozen=True)
class Gruppo:
    titolo: str
    voci: tuple
    testo: str = ""

    def __post_init__(self):
        _traduci(self, "titolo", "testo")


SOLITE = {"enable": dico("Accendi"), "disable": dico("Spegni"), "install": dico("Installa"), "uninstall": dico("Togli"), "update": dico("Aggiorna")}
STATI = {"enable": dico("Acceso"), "disable": dico("Spento"), "disabled": dico("Spento"), "install": dico("Installato"), "uninstall": dico("Non installato"),
         "on": dico("Acceso"), "off": dico("Spento"), "start": dico("Acceso fino al riavvio")}

GIOCHI = (
    Gruppo("Per cominciare", (
        Nostra("gaming-center", "Gaming Center", "Store, Proton, emulatori, cloud gaming e la guida che dice come gira ogni gioco.", "Apri", "giochi launcher epic battle.net proton"),
        Nostra("da-solo", "Prepara da solo i giochi nuovi", "Quando ne installi uno da Steam, sceglie Proton e le impostazioni al posto tuo.", cerca="automatico proton opzioni di avvio"),
        Nostra("steam-avvio", "Apri Steam quando accendi il PC", "Parte insieme al desktop.", cerca="avvio automatico"),
        Bazzite("check-anticheat", "Controllo anti-cheat", "Guarda se questo PC è pronto per Fortnite e gli altri giochi con Easy Anti-Cheat 2.", "Controlla", cerca="eac fortnite secure boot tpm"),
    )),
    Gruppo("Qualità dell'immagine", (
        Bazzite("global-dlss", "DLSS più recente in tutti i giochi", "GE-Proton sostituisce il DLSS vecchio dei giochi con l'ultimo. Vale dal prossimo accesso.", cerca="nvidia rtx upscaling", scheda="nvidia"),
        Bazzite("global-fsr4", "FSR 4 in tutti i giochi", "Per le schede AMD. La guida fa qualche domanda, in inglese.", terminale=True, cerca="amd radeon upscaling", scheda="amd", opzioni={
            "setup": "Prepara, un passo alla volta", "extract": "Installa la versione 4.1.2", "select-model": "Cambia modello", "flatpak-permissions": "Permettilo a Heroic e agli altri"},
                stati={"enable": "La versione installata", "enable-manifest": "Quella che sceglie Proton"}, fa=("setup", "extract", "select-model", "flatpak-permissions")),
        Bazzite("lsfg-vk v2", "Generazione di fotogrammi", "Lossless Scaling, con qualsiasi gioco. Devi averlo comprato su Steam.", cerca="lossless scaling frame generation fps lsfg"),
    )),
    Gruppo("Steam", (
        Bazzite("steam-icons", "Desktop pulito", "Steam mette sul desktop un'icona per ogni gioco. Con questo spariscono da sole a ogni accesso.", opzioni={"remove": "Toglile adesso"}, fa=("remove",), cerca="icone collegamenti"),
        Bazzite("boot-to-windows", "Riavvia in Windows da Steam", "Aggiunge a Steam una voce che riavvia il PC in Windows, se hai anche quello.", "Aggiungi", terminale=True, cerca="dual boot"),
        Bazzite("proton-plus", "ProtonPlus", "Tutte le altre versioni di Proton, in ordine.", opzioni={"add-to-steam": "Mettilo anche in Steam a tutto schermo"}, fa=("add-to-steam",), cerca="ge-proton versioni"),
        Bazzite("amethyst-mod-manager", "Amethyst Mod Manager", "Le mod di molti giochi in un posto solo, sullo stile di Mod Organizer 2.", opzioni={"install-beta": "Installa la versione di prova", "add-to-steam": "Mettilo anche in Steam a tutto schermo"}, fa=("install-beta", "add-to-steam"), cerca="mod skyrim fallout"),
        Bazzite("boxtron", "Boxtron", "Fa partire i vecchi giochi DOS di Steam con il DOSBox di Linux.", cerca="dos dosbox"),
        Bazzite("steamcmd", "SteamCMD", "Steam senza finestra, per chi tiene acceso un server di gioco.", cerca="server dedicato"),
    )),
    Gruppo("Sul divano", (
        Bazzite("decky-loader", "Decky Loader", "I plugin per Steam a tutto schermo, nati per Steam Deck.", stati={"install-prerelease": "La versione di prova"}, cerca="steam deck plugin big picture"),
        Bazzite("decky-lossless-scaling", "Lossless Scaling per Decky", "Regola la generazione di fotogrammi senza uscire dal gioco.", cerca="plugin decky"),
        Bazzite("decky-framegen", "OptiScaler per Decky", "Per scegliere, gioco per gioco, upscaling e generazione di fotogrammi.", cerca="plugin decky fsr xess dlss"),
        Bazzite("decky-bazzite-buddy", "Bazzite Buddy per Decky", "Le novità di Bazzite dentro Steam a tutto schermo.", cerca="plugin decky"),
        Bazzite("emudeck", "EmuDeck", "Installa e configura gli emulatori, e li mette in Steam. I giochi li metti tu.", cerca="emulatori retro console"),
        Bazzite("htpc-auto-hdr", "HDR automatico in Steam a tutto schermo", "Si accende con i giochi che lo usano e poi si spegne.", cerca="tv salotto",
                chiedi="Finora è provato solo con schede AMD e con TV e schermi esterni. Quando l'HDR cambia, lo schermo può restare nero per un attimo."),
        Bazzite("default-deck-session", "Cosa si apre all'accensione", "Steam a tutto schermo, oppure il desktop.", opzioni={"set-to-game-mode": "Steam a tutto schermo", "set-default-desktop": "Desktop"},
                stati={"game": "Steam a tutto schermo", "desktop": "Desktop"}, fa=("set-to-game-mode", "set-default-desktop")),
        Bazzite("configure-opengamepadui", "OpenGamepadUI", "Un menu veloce sopra i giochi, in modalità gioco."),
    )),
    Gruppo("Giocare da un altro schermo", (
        Bazzite("sunshine", "Sunshine", "Manda i giochi di questo PC al telefono, alla TV o a un altro computer, che li ricevono con Moonlight.", terminale=True, cerca="moonlight streaming gamestream", opzioni={
            "portal": "Apri le impostazioni", "vmon": "Schermo virtuale, solo con KDE"},
                stati={"enable-brew": "Acceso, per la modalità gioco"}, fa=("update", "portal", "vmon")),
        Bazzite("punktfunk", "Punktfunk", "Fa lo stesso lavoro, con la sua app per telefoni e PC.", cerca="streaming moonlight"),
    )),
)

SVILUPPO = (
    Gruppo("Per chi programma", (
        Bazzite("visual-studio-code-linux", "Visual Studio Code", "L'editor di Microsoft.", cerca="vscode sviluppo codice"),
        Bazzite("vscodium-linux", "VSCodium", "Lo stesso editor, senza la parte di Microsoft.", cerca="vscode sviluppo codice"),
        Bazzite("jetbrains-toolbox-linux", "JetBrains Toolbox", "Installa e aggiorna IntelliJ, PyCharm, Rider e gli altri.", cerca="intellij pycharm sviluppo codice"),
        Bazzite("antigravity-linux", "Antigravity", "L'editor di Google con l'AI.", cerca="google ai sviluppo codice"),
        Bazzite("lm-studio-linux", "LM Studio", "Fa girare modelli AI su questo PC, senza internet.", cerca="ai llm intelligenza artificiale locale"),
        Bazzite("android-platform-tools", "Strumenti Android", "I comandi adb e fastboot, per lavorare su un telefono collegato.", cerca="adb fastboot telefono"),
        Bazzite("bazzite-cli", "Terminale più ricco", "Aggiunge comandi moderni e colori al terminale.", cerca="shell bash riga di comando"),
    )),
    Gruppo("Ancora altro", (
        Bazzite("davinci-resolve", "DaVinci Resolve", "Montaggio video professionale. Prima va scaricato dal sito di Blackmagic: la guida ti dice come.", terminale=True, cerca="video montaggio blackmagic"),
        Bazzite("resilio-sync", "Resilio Sync", "Tiene uguali le cartelle di più computer.", cerca="sincronizza file"),
        Bazzite("waydroid", "App Android", "Waydroid mette un Android intero dentro il PC. La prima volta va preparato.", terminale=True, cerca="waydroid telefono apk", opzioni={
            "init": "Prepara", "configure": "Configura", "gpu": "Scegli la scheda video", "reset": "Ricomincia da capo", "helper": "Installa Waydroid Helper"},
                stati={"pronto": "Pronto", "vuoto": "Da preparare"}, fa=("init", "configure", "gpu", "reset", "helper")),
    )),
)

DISPOSITIVI = (
    Gruppo("Per cominciare", (
        Nostra("bluetooth", "Bluetooth", "Controller, cuffie, mouse e tastiere senza filo.", "Apri", "joystick pad xbox playstation auricolari abbina"),
        Nostra("schermo", "Schermo", "Risoluzione, frequenza, HDR e grandezza di testi e finestre.", "Apri", "monitor 4k 1440p hz hertz 144 vrr g-sync gsync freesync sdr scala"),
        Nostra("suono", "Suono", "Da dove esce, e quale microfono si usa.", "Apri", "audio casse cuffie volume"),
        Nostra("stampanti", "Stampanti", "Aggiungi una stampante, o guarda cosa sta stampando.", "Apri", "stampa"),
    )),
    Gruppo("Mouse, tastiere e luci", (
        Bazzite("openrgb", "OpenRGB", "Le luci di scheda madre, RAM, ventole e tastiere di ogni marca.", cerca="rgb led asus aura msi corsair"),
        Bazzite("openrazer", "Dispositivi Razer", "Il driver, e un programma per luci e tasti.", cerca="synapse rgb mouse", accesso=True, stati={
            "install-razer-genie": "Con Razer Genie", "install-polychromatic": "Con Polychromatic", "install": "Solo il driver"}),
        Bazzite("restore-input-remapper", "Cambia tasti", "Input Remapper riassegna i tasti di tastiera, mouse e controller.", cerca="input remapper macro"),
        Bazzite("opentabletdriver", "Tavolette grafiche", "OpenTabletDriver, per Wacom, Huion, XP-Pen e altre.", cerca="penna disegno wacom"),
    )),
    Gruppo("Controller", (
        Bazzite("inputplumber", "InputPlumber", "Se un controller compare due volte, prova a spegnerlo.", cerca="joystick pad doppio"),
        Bazzite("add-input-group", "Permesso per i controller", "Alcuni driver lo chiedono. Vale dal prossimo accesso.", opzioni={"add": "Dai", "remove": "Togli"}, cerca="gruppo input joystick pad"),
    )),
    Gruppo("Audio", (
        Bazzite("bluetooth-headset-mic", "Cuffie Bluetooth sempre in alta qualità", "Spegne il loro microfono, che quando si accende rovina il suono.", cerca="microfono audio cuffie"),
        Bazzite("virtual-headphone-surround", "Surround 7.1 in cuffia", "Aggiunge un'uscita audio che simula sette casse. Poi la scegli dal volume.", cerca="cuffie spaziale hrtf"),
        Bazzite("virtual-audio-channels", "Un volume per ogni cosa", "Aggiunge quattro uscite audio: gioco, voce, browser e musica.", opzioni={"create": "Aggiungi", "remove": "Togli"}, cerca="mixer canali discord"),
        Bazzite("ac3-surround", "Dolby Digital 5.1 verso la TV", "Per TV e amplificatori che via HDMI prendono solo lo stereo. Fa qualche domanda, in inglese.", terminale=True, cerca="soundbar surround ac3 arc"),
    )),
    Gruppo("Schermo e TV", (
        Bazzite("displaylink", "Dock e adattatori DisplayLink", "Per le dock USB che portano anche il video.", cerca="monitor usb", riavvio=True),
        Bazzite("configure-amd-hdmi21", "HDMI 2.1 con le schede AMD", "Più risoluzione e frequenza sul cavo HDMI. Con certi schermi l'immagine può sfarfallare.", cerca="4k 120 hz", scheda="amd", riavvio=True),
        Bazzite("cec-sleep-standby", "Spegni la TV insieme al PC", "Quando il PC si sospende, la TV va in attesa. Serve una scheda video o un adattatore con HDMI-CEC.", cerca="hdmi cec salotto"),
        Bazzite("cec-mode", "Chi comanda la TV", "La strada che fanno i comandi HDMI-CEC. Per un PC da salotto va bene la scheda video, per una console portatile il collegamento diretto.", cerca="hdmi cec",
                stati={"dgpu": "La scheda video", "native": "Il collegamento diretto", "disabled": "Nessuno"}),
    )),
    Gruppo("Portatili e raffreddamento", (
        Bazzite("coolercontrol", "CoolerControl", "Temperature e curve delle ventole.", cerca="ventole dissipatore"),
        Bazzite("asus", "Portatili ASUS", "Ventole, luci e profili, con ROG Control Center.", terminale=True, cerca="rog asusctl"),
    )),
    Gruppo("Dischi e rete", (
        Bazzite("automounting", "Dischi interni pronti all'avvio", "I dischi Linux che hanno un nome si aprono da soli.", cerca="mount partizioni btrfs ext4"),
        Bazzite("steamos-automount", "Schede SD pronte quando le inserisci", "Quelle nel lettore del PC si aprono da sole, come su Steam Deck.", cerca="microsd lettore mount"),
        Bazzite("wake-on-lan", "Accendi il PC da lontano", "Wake-on-LAN, con il cavo di rete. Va permesso anche nel BIOS.", stati={"force-enable": "Acceso, e si ricontrolla a ogni avvio"}, cerca="wol rete"),
    )),
)

SISTEMA = (
    Gruppo("Processore ed energia", (
        Nostra("energia", "Profilo di energia", "Prestazioni tiene alte le frequenze. Consuma e scalda di più.", cerca="prestazioni risparmio batteria"),
        Nostra("vcache", "Giochi sui core con la 3D V-Cache", "", cerca="x3d ryzen 7950x3d 9950x3d"),
        Nostra("batteria", "Percentuale della batteria", "Quanta ne resta, accanto all'icona.", cerca="carica autonomia portatile notebook laptop"),
        Nostra("riposo", "Se ti allontani", "Con la corrente attaccata. Quando il PC si addormenta si fermano anche i download.", cerca="sospensione sospendi standby si spegne da solo inattivo schermo nero"),
    )),
    Gruppo("Lingua", (
        Nostra("lingua", "Lingua di menu e programmi", "Le finestre di NeferOS parlano italiano e inglese. Vale dal prossimo accesso.", "Apri", "language english italiano inglese traduzione"),
    )),
    Gruppo("Macchine virtuali", (
        Nostra("virtuali", "Macchine virtuali", "Per usare Windows o altri sistemi dentro una finestra. Spente, non pesano.", cerca="virtualbox vmware qemu kvm windows"),
        Nostra("virt-manager", "Gestore macchine virtuali", "Qui le crei e le accendi.", "Apri", "virtualbox vmware qemu"),
    )),
    Gruppo("Da un altro computer", (
        Bazzite("ssh-service", "Terminale da un altro PC", "Con SSH, chi conosce la tua password entra dalla rete di casa.", cerca="ssh remoto"),
        Bazzite("tailscale", "Tailscale", "Collega i tuoi dispositivi come se fossero nella stessa casa. Serve un account.", cerca="vpn rete remoto"),
        Bazzite("cockpit", "Cockpit", "Gestisce il PC da una pagina del browser. Ha bisogno di SSH acceso.", cerca="web amministrazione"),
    )),
    Gruppo("Accensione", (
        Nostra("accensione", "Quando accendi il PC", "Un menu ti fa scegliere cosa avviare, oppure parte subito NeferOS.", cerca="menu di avvio grub dual boot windows scelta sistema"),
        Nostra("accensione-chi", "Se non scegli", "Cosa parte quando il menu finisce di aspettare.", cerca="menu di avvio grub dual boot windows predefinito"),
        Nostra("accensione-secondi", "Quanto aspetta il menu", "Se tocchi una freccia, il conto si ferma.", cerca="menu di avvio grub timeout secondi"),
        Nostra("riavvia-windows", "Riavvia in Windows", "Una volta sola, senza passare dal menu. È la strada giusta se Windows ha BitLocker, o per i giochi con gli anti-cheat più severi.", "Riavvia", "dual boot altro sistema bitlocker"),
        Nostra("ora-windows", "Ora giusta anche in Windows", "I due sistemi leggono l'orologio del PC in modo diverso. Accendilo se in Windows l'ora è sbagliata.", cerca="orologio fuso orario dual boot"),
        Bazzite("Reboot to UEFI", "Entra nel BIOS", "Riavvia e apre le impostazioni della scheda madre.", "Riavvia", chiedi="Il PC si riavvia subito. Prima salva quello che stai facendo.", cerca="uefi firmware scheda madre"),
    )),
    Gruppo("Copie e spazio", (
        Bazzite("snapper", "Copie automatiche dei tuoi file", "Per ritrovare un file cancellato o cambiato. Stanno sullo stesso disco: non sono un backup.", opzioni={"wipe": "Spegni e cancella le copie", "btrfs-assistant": "Guarda le copie"}, fa=("wipe", "btrfs-assistant"), cerca="snapshot btrfs backup"),
        Bazzite("configure-beesd", "Risparmia spazio con i file doppi", "Le parti uguali si scrivono una volta sola. Fa qualche domanda, in inglese.", "Prepara", terminale=True, cerca="bees btrfs deduplica"),
    )),
    Gruppo("Per chi sa cosa sta facendo", (
        Bazzite("cancel-pending-deployment", "Annulla l'aggiornamento in attesa", "Quello pronto per il prossimo riavvio non si applica più.", "Annulla", cerca="rpm-ostree cleanup"),
        Bazzite("reset-bazzite", "Togli i pacchetti aggiunti al sistema", "Toglie quello che hai installato con rpm-ostree. I tuoi file non si toccano.", "Togli", chiedi="Il sistema torna quello di NeferOS, senza i pacchetti che hai aggiunto. Vale dal prossimo riavvio.", riavvio=True, cerca="rpm-ostree layer"),
        Bazzite("save-panics", "Tieni traccia dei blocchi", "Se il PC si blocca del tutto, al riavvio trovi scritto perché.", cerca="panic crash kernel", riavvio=True),
        Bazzite("watchdog", "Watchdog", "Fa ripartire il PC quando il sistema si blocca del tutto.", cerca="nowatchdog blocco", riavvio=True),
        Bazzite("reisub", "Tasti di emergenza", "REISUB riavvia un PC bloccato perdendo meno dati. Chi sta alla tastiera, però, può saltare certe protezioni.", cerca="sysrq reisub"),
        Bazzite("intel-i915-sleep-fix", "Risparmio energia delle vecchie schede Intel", "Da cambiare se un portatile non si risveglia dalla sospensione.", riavvio=True, cerca="i915 sospensione", scheda="intel", stati={
            "auto": "Automatico", "disable": "Spento", "level-1": "Livello 1", "level-2": "Livello 2", "level-3": "Livello 3", "level-4": "Livello 4", "unset": "Come all'inizio"}),
        Bazzite("password-asterisks", "Asterischi nel terminale", "Compaiono mentre scrivi la password.", stati={"on": "Visibili", "off": "Nascosti"}, cerca="sudo password"),
        Bazzite("benchmark", "Prova il processore", "Un minuto di calcoli a tutta forza, poi il punteggio.", "Prova", terminale=True, cerca="cpu test"),
    )),
)

AIUTO = (
    Gruppo("Cosa non va?", (
        Bazzite("restart-pipewire", "Non si sente niente", "Riavvia l'audio. Se stai ascoltando qualcosa, si ferma un attimo.", "Riavvia l'audio", cerca="audio suono volume muto pipewire"),
        Bazzite("fix-proton-hang", "Un gioco non si chiude", "Chiude di colpo tutti i giochi e i programmi per Windows.", "Chiudi tutto", chiedi="Quello che non hai salvato nei giochi aperti si perde.", cerca="bloccato proton wine"),
        Bazzite("fix-reset-steam", "Steam non si apre più", "Riscarica i file di Steam. Giochi e salvataggi restano.", "Ripara", chiedi="Steam si chiude e si riscarica. Giochi, salvataggi, musica e controller restano, ma poi dovrai rientrare con il tuo account.", cerca="errore steam ripara"),
        Nostra("indietro", "Dopo un aggiornamento va peggio", "Al prossimo riavvio parte la versione precedente. I tuoi file non vengono toccati.", "Torna indietro", "rollback downgrade"),
        Nostra("cerca-windows", "Windows non compare all'accensione", "Lo cerca su tutti i dischi, e lo mette nel menu che vedi quando accendi il PC.", "Cerca", "dual boot grub menu di avvio"),
        Bazzite("update-nvidia-runtime", "Un programma non usa la scheda NVIDIA", "Allinea il driver dei programmi a quello del sistema.", "Allinea", cerca="flatpak driver lento"),
    )),
    Gruppo("Assistenza e segnalazioni", (
        Nostra("segnala", "Segnala un problema", "Copia il rapporto del PC e apre il modulo su GitHub.", "Segnala", "bug errore non funziona github"),
        Nostra("feedback", "Lascia un feedback", "Com'è andata sul tuo PC, anche se funziona tutto.", "Scrivi", "recensione opinione github"),
        Nostra("idea", "Proponi un'idea", "Una funzione che manca, o qualcosa da migliorare.", "Scrivi", "suggerimento richiesta github"),
        Nostra("rapporto", "Rapporto sul PC", "Un riassunto di hardware e sistema, da copiare e incollare. Senza password né nomi di file.", "Crea", "log diagnostica"),
        Bazzite("get-logs", "Registri completi", "Li raccoglie in una pagina web. Chi ha l'indirizzo li può leggere.", "Raccogli", terminale=True, cerca="log journal"),
        Bazzite("bazzite-discord", "Discord di Bazzite", "Si parla in inglese, e rispondono in fretta. NeferOS è fatto su Bazzite: dillo.", "Apri", cerca="chat comunità"),
        Bazzite("bazzite-discourse", "Annunci di Bazzite", "Il forum con le novità, in inglese.", "Apri", cerca="forum notizie"),
        Bazzite("reddit", "Bazzite su Reddit", "Domande e idee di chi lo usa, in inglese.", "Apri", cerca="comunità"),
    ), "Le segnalazioni si scrivono su GitHub: serve un account gratuito, e tutti possono leggerle."),
    Gruppo("Da leggere", (
        Nostra("guida", "Guida di NeferOS", "Primi passi, giochi, schermi 4K e HDR, cosa fare se qualcosa non va.", "Apri", "manuale istruzioni documentazione"),
        Bazzite("bazzite-documentation", "Guida di Bazzite", "In inglese. Quasi tutto vale anche qui.", "Apri", cerca="manuale istruzioni documentazione"),
        Nostra("portale-bazzite", "Portale di Bazzite", "L'originale, com'era. In inglese.", "Apri", "yafti bazzite portal"),
    )),
)

# Su Windows, qui, e quello che apre il pulsante
DA_WINDOWS = (
    ("Menu Start", "Il logo di NeferOS, o il tasto Windows.", ""),
    ("Barra delle applicazioni", "Può stare in basso come su Windows: si sceglie in Aspetto.", "barra"),
    ("Cerca", "Alt + Spazio: programmi, impostazioni e file.", ""),
    ("Esplora file", "Windows + E, uguale.", "file"),
    ("Questo PC e il Cestino sul desktop", "Si scelgono in Aspetto, con le cartelle e il Gaming Center.", "icone-desktop"),
    ("Gestione attività", "Ctrl + Maiusc + Esc, uguale.", "attivita"),
    ("Impostazioni", "Windows + I, uguale.", "impostazioni"),
    ("Cattura dello schermo", "Windows + Maiusc + S, uguale. Oppure Stamp.", ""),
    ("Microsoft Store", "Bazaar: migliaia di programmi, quasi tutti gratis.", "bazaar"),
    ("Windows Update", "La pagina Aggiornamenti, qui a sinistra. Non riavvia mai da solo.", "aggiornamenti"),
    ("NVIDIA App, AMD Adrenalin, Intel Graphics", "Per Linux non ci sono. I driver arrivano con gli aggiornamenti; ventole, consumi e frequenze li regola LACT.", "schede"),
    ("Un file .exe", "Un gioco si apre con Faugus Launcher, un programma con Bottles. Sono nel Gaming Center.", "exe"),
    ("Microsoft Office", "ONLYOFFICE e LibreOffice aprono gli stessi file. Oppure office.com nel browser.", "ufficio"),
    ("Il disco C: di Windows", "È in Questo PC, qui a sinistra, con gli altri dischi. Da lì copi quello che ti serve.", "computer"),
    ("Chiudere un gioco bloccato", "Windows + Ctrl + Esc, poi un clic sul gioco.", ""),
)
# Dove GNOME fa in un altro modo
SU_GNOME = {
    "Menu Start": "Il tasto Windows, o i nove punti in fondo al dock.",
    "Cerca": "Il tasto Windows, e poi scrivi: programmi, impostazioni e file.",
    "Chiudere un gioco bloccato": "Logo in alto a sinistra, Forza chiusura applicazione, poi un clic sul gioco.",
}


def _f(id, nome, testo, rif, cerca="", sito=""):
    return Voce(id, nome, testo, "flatpak", rif, cerca=cerca, sito=sito)


PROGRAMMI = (
    GruppoProgrammi("Internet", (
        _f("chrome", "Google Chrome", "Il browser di Google.", "com.google.Chrome", "browser internet", "https://www.google.com/chrome"),
        _f("firefox", "Firefox", "Il browser di Mozilla, attento alla privacy.", "org.mozilla.firefox", "browser internet", "https://www.firefox.com"),
        _f("edge", "Microsoft Edge", "Per ritrovare preferiti e password di Windows.", "com.microsoft.Edge", "browser internet", "https://www.microsoft.com/edge"),
        _f("brave", "Brave", "Un browser che blocca la pubblicità.", "com.brave.Browser", "browser internet", "https://brave.com"),
        _f("thunderbird", "Thunderbird", "Posta e calendario, di qualsiasi account.", "org.mozilla.thunderbird", "email mail outlook", "https://www.thunderbird.net"),
        _f("bitwarden", "Bitwarden", "Le tue password in cassaforte, su tutti i dispositivi.", "com.bitwarden.desktop", "password", "https://bitwarden.com"),
    )),
    GruppoProgrammi("Parlare con gli altri", (
        _f("telegram", "Telegram", "Il client ufficiale.", "org.telegram.desktop", "chat messaggi", "https://telegram.org"),
        _f("whatsapp", "ZapZap", "WhatsApp in una finestra sua. Non è di Meta.", "com.rtosta.zapzap", "whatsapp chat messaggi", "https://github.com/rafatosta/zapzap"),
        _f("signal", "Signal", "Messaggi cifrati, senza pubblicità.", "org.signal.Signal", "chat messaggi", "https://signal.org"),
        _f("zoom", "Zoom", "Videochiamate e riunioni.", "us.zoom.Zoom", "videochiamata riunione", "https://zoom.us"),
        _f("teams", "Portal for Teams", "Microsoft Teams in una finestra sua. Non è di Microsoft.", "com.github.IsmaelMartinez.teams_for_linux", "teams videochiamata riunione microsoft", "https://github.com/IsmaelMartinez/teams-for-linux"),
        _f("rustdesk", "RustDesk", "Per vedere e comandare un altro PC, come TeamViewer.", "com.rustdesk.RustDesk", "teamviewer anydesk assistenza remota", "https://rustdesk.com"),
    )),
    GruppoProgrammi("Ufficio e studio", (
        _f("onlyoffice", "ONLYOFFICE", "Il più simile a Microsoft Office, e apre i suoi file.", "org.onlyoffice.desktopeditors", "office word excel powerpoint docx xlsx", "https://www.onlyoffice.com"),
        _f("libreoffice", "LibreOffice", "Documenti, fogli di calcolo e presentazioni.", "org.libreoffice.LibreOffice", "office word excel powerpoint docx xlsx", "https://it.libreoffice.org"),
        _f("obsidian", "Obsidian", "Appunti collegati fra loro.", "md.obsidian.Obsidian", "note appunti", "https://obsidian.md"),
        _f("xournalpp", "Xournal++", "Per scrivere a mano e annotare i PDF.", "com.github.xournalpp.xournalpp", "pdf penna appunti", "https://xournalpp.github.io"),
        _f("calibre", "calibre", "La libreria degli ebook, e li manda al lettore.", "com.calibre_ebook.calibre", "libri kindle ebook", "https://calibre-ebook.com"),
        _f("localsend", "LocalSend", "Manda foto e file fra PC e telefono, in casa e senza cavo.", "org.localsend.localsend_app", "airdrop telefono file", "https://localsend.org"),
    )),
    GruppoProgrammi("Foto, video e disegno", (
        _f("vlc", "VLC", "Apre qualsiasi video.", "org.videolan.VLC", "film video lettore", "https://www.videolan.org"),
        _f("gimp", "GIMP", "Fotoritocco, al posto di Photoshop.", "org.gimp.GIMP", "photoshop foto immagini", "https://www.gimp.org"),
        _f("krita", "Krita", "Per disegnare e dipingere.", "org.kde.krita", "photoshop disegno", "https://krita.org"),
        _f("shotcut", "Shotcut", "Montaggio video, facile da imparare.", "org.shotcut.Shotcut", "video montaggio editor", "https://www.shotcut.org"),
        _f("blender", "Blender", "Grafica 3D e animazione.", "org.blender.Blender", "3d modelli animazione", "https://www.blender.org"),
        _f("audacity", "Audacity", "Registra e taglia l'audio.", "org.audacityteam.Audacity", "audio podcast registra", "https://www.audacityteam.org"),
    )),
)


def _w(id, nome, testo, sito, app, cerca=""):
    """Un servizio nel browser. Il logo è quello vero: lo prende questo PC dalla pagina della sua app, o dal suo sito."""
    return Voce(id, nome, testo, "web", sito, icona="np-schermo", cerca=cerca, sito=sito, logo=f"{PLAY}{app} {sito}", menu="AudioVideo")


FILM = (
    GruppoProgrammi("Film e serie", (
        _w("netflix", "Netflix", "Film e serie.", "https://www.netflix.com/browse", "com.netflix.mediaclient"),
        _w("primevideo", "Prime Video", "Compreso in Amazon Prime.", "https://www.primevideo.com/", "com.amazon.avod.thirdpartyclient", "amazon"),
        _w("disneyplus", "Disney+", "Disney, Pixar, Marvel e Star Wars.", "https://www.disneyplus.com/", "com.disney.disneyplus"),
        _w("hbomax", "HBO Max", "Le serie HBO e i film Warner.", "https://www.hbomax.com/", "com.wbd.stream", "warner"),
        _w("appletv", "Apple TV", "Le produzioni Apple.", "https://tv.apple.com/", "com.apple.atve.androidtv.appletv"),
        _w("paramountplus", "Paramount+", "Film, serie e Star Trek.", "https://www.paramountplus.com/", "com.cbs.app"),
        _w("crunchyroll", "Crunchyroll", "Anime, anche appena usciti in Giappone.", "https://www.crunchyroll.com/", "com.crunchyroll.crunchyroid", "anime manga"),
        _w("curiositystream", "Curiosity Stream", "Documentari.", "https://curiositystream.com/", "com.curiosity.curiositystream", "documentari"),
    ), "Ognuno si apre in una finestra sua, senza le barre del browser. Servono il tuo abbonamento e Chrome, che si installa da solo."),
    GruppoProgrammi("La TV italiana", (
        _w("raiplay", "RaiPlay", "I programmi e le dirette della Rai. Gratis.", "https://www.raiplay.it/", "it.rainet", "rai tv diretta"),
        _w("mediasetinfinity", "Mediaset Infinity", "Canale 5, Italia 1 e Rete 4. Gratis, con pubblicità.", "https://mediasetinfinity.mediaset.it/", "it.fabbricadigitale.android.videomediaset", "tv diretta"),
        _w("now", "NOW", "Le serie, il cinema e lo sport di Sky.", "https://www.nowtv.it/", "com.nowtv.it", "sky"),
        _w("dazn", "DAZN", "Calcio e altri sport.", "https://www.dazn.com/", "com.dazn", "sport calcio serie a"),
        _w("discoveryplus", "discovery+", "Real Time, Nove, DMAX e gli altri canali.", "https://www.discoveryplus.com/", "com.discovery.dplay", "tv"),
        _w("timvision", "TIMVISION", "La TV di TIM.", "https://www.timvision.it/", "it.telecomitalia.cubovision", "tim"),
    )),
    GruppoProgrammi("Video e musica", (
        _w("youtube", "YouTube", "Tutti i video.", "https://www.youtube.com/", "com.google.android.youtube"),
        _w("youtubemusic", "YouTube Music", "Musica e video musicali.", "https://music.youtube.com/", "com.google.android.apps.youtube.music", "musica"),
        _f("spotify", "Spotify", "Musica e podcast.", "com.spotify.Client", "musica", "https://www.spotify.com"),
        _w("twitch", "Twitch", "Dirette di chi gioca.", "https://www.twitch.tv/", "tv.twitch.android.app", "streaming diretta"),
        _w("vimeo", "Vimeo", "Video e cortometraggi.", "https://vimeo.com/", "com.vimeo.android.videoapp"),
        _f("strawberry", "Strawberry", "Per la musica che hai già sul disco.", "org.strawberrymusicplayer.strawberry", "musica mp3 flac", "https://www.strawberrymusicplayer.org"),
    )),
    GruppoProgrammi("I tuoi film, da casa tua", (
        _f("plex", "Plex", "Vede i film del tuo server Plex.", "tv.plex.PlexDesktop", "server nas", "https://www.plex.tv"),
        _f("jellyfin", "Jellyfin", "Vede i film del tuo server Jellyfin.", "org.jellyfin.JellyfinDesktop", "server nas", "https://jellyfin.org"),
    )),
    GruppoProgrammi("In altri Paesi", (
        _w("hulu", "Hulu", "Solo negli Stati Uniti.", "https://www.hulu.com/", "com.hulu.plus"),
        _w("peacock", "Peacock", "Solo negli Stati Uniti.", "https://www.peacocktv.com/", "com.peacocktv.peacockandroid"),
        _w("slingtv", "Sling TV", "Solo negli Stati Uniti.", "https://www.sling.com/", "com.sling"),
        _w("youtubetv", "YouTube TV", "Solo negli Stati Uniti.", "https://tv.youtube.com/", "com.google.android.apps.youtube.unplugged"),
    ), "Dall'Italia non si vedono."),
)

# Gli stessi servizi in Steam a tutto schermo, per la TV: è la parte "Get Media Apps" del Portale di Bazzite
IN_STEAM = {"netflix": "netflix", "primevideo": "amazon-prime-video", "disneyplus": "disney-plus", "hbomax": "hbo-max", "appletv": "apple-tv", "paramountplus": "paramount-plus",
            "crunchyroll": "crunchyroll", "curiositystream": "curiosity-stream", "youtube": "youtube", "youtubemusic": "youtube-music", "spotify": "spotify", "vimeo": "vimeo",
            "plex": "plex-htpc", "jellyfin": "jellyfin", "hulu": "hulu", "peacock": "peacock", "slingtv": "sling-tv", "youtubetv": "youtube-tv", "xbox": "xbox-cloud-gaming", "luna": "amazon-luna"}

# Voci di Bazzite che qui hanno già il loro posto, fatto a modo nostro. Quelle che cambiano immagine o controllano la firma
# vanno tenute lontane davvero: riporterebbero il PC a Bazzite, o si aspettano un'immagine sua.
FATTE_DA_NOI = {
    "bazaar": "Programmi", "update-bazzite": "Sistema", "virtualization": "Sistema",
    "hide-grub": "Sistema, accensione", "grub-timeout": "Sistema, accensione", "regenerate-grub": "Aiuto",  # il menu di avvio qui è il nostro
    "rebase-bazzite-stable": "Sistema, canale", "rebase-bazzite-testing": "Sistema, canale", "rollback-bazzite": "Aiuto", "verify-image": "non serve",
    **dict.fromkeys(IN_STEAM.values(), "Film e musica, e Gaming Center"),
}

AGGIORNAMENTI = (
    Gruppo("Come si aggiorna", (
        Nostra("da-soli", "Aggiornamenti automatici", "Una volta al giorno, e mai mentre giochi. Valgono dal riavvio dopo, quando vuoi tu.", cerca="update automatico timer uupd"),
        Nostra("canale", "Canale", "Di prova riceve prima le novità, e ogni tanto qualcosa può non andare.", cerca="stabile testing beta release"),
        Nostra("novita", "Che cosa cambia", "Le novità di ogni versione di NeferOS, sul sito.", "Leggi", "changelog note di versione"),
        Nostra("prima", "Torna alla versione precedente", "Resta sempre sul disco: se con quella nuova qualcosa va peggio, si torna indietro.", "Torna indietro", "rollback downgrade annulla"),
    )),
)

# La pagina Aspetto non ha righe: queste compaiono solo quando si cerca
ASPETTO = (
    Gruppo("Aspetto", (
        Nostra("barra", "Barra come su Windows", "Una sola, in basso, con il menu a sinistra. Anche i pulsanti delle finestre diventano come là.", "Scegli", "start avvio applicazioni taskbar dock pannello chiudi riduci ingrandisci pulsanti finestra"),
        Nostra("stile", "Tema e sfondo", "NeferOS o WhiteSur, di notte o di giorno, e l'immagine dietro alle finestre.", "Scegli", "scuro chiaro mac wallpaper colori aspetto"),
        Nostra("icone-desktop", "Icone sul desktop", "Questo PC, le cartelle, il cestino e il Gaming Center, come su Windows.", "Scegli", "collegamenti scrivania computer documenti cestino"),
    )),
)

# Voci che portano a un'altra pagina del Portale
PAGINE = {"ufficio": "programmi", "aggiornamenti": "aggiornamenti", "computer": "computer", "barra": "aspetto", "stile": "aspetto", "icone-desktop": "aspetto"}

# Nome, titolo, simbolo, riga sotto il titolo, gruppi
SEZIONI = (
    ("aspetto", dico("Aspetto"), "np-aspetto-symbolic", dico("Scegli come deve essere il desktop."), ASPETTO),
    ("giochi", dico("Giochi"), "gc-emulatori-symbolic", dico("Per installare e avviare c'è il Gaming Center. Qui c'è quello che gli sta intorno."), GIOCHI),
    ("programmi", dico("Programmi"), "gc-negozi-symbolic", dico("I più usati, già scelti. Tutti gli altri sono in Bazaar."), PROGRAMMI),
    ("film", dico("Film e musica"), "np-schermo-symbolic", dico("Ogni servizio nella sua finestra, e nel menu."), FILM),
    ("computer", dico("Questo PC"), "np-computer-symbolic", dico("I dischi, lo spazio che resta e le tue cartelle."), ()),
    ("dispositivi", dico("Dispositivi"), "np-mouse-symbolic", dico("Quello che colleghi al PC."), DISPOSITIVI),
    ("sistema", dico("Sistema"), "np-sistema-symbolic", dico("Energia, macchine virtuali, accensione e spazio."), SISTEMA),
    ("aggiornamenti", dico("Aggiornamenti"), "np-aggiorna-symbolic", dico("Si scaricano da soli, e si applicano quando riavvii."), AGGIORNAMENTI),
    ("aiuto", dico("Aiuto"), "np-aiuto-symbolic", dico("Quando qualcosa non va, o quando arrivi da Windows."), AIUTO),
)

BAZAAR = Nostra("bazaar", "Bazaar", "Lo store dei programmi: ce ne sono migliaia, quasi tutti gratuiti. È anche nel dock.", "Apri", "app store negozio installa")
INIZIO_GIOCHI = ("steam", "heroic", "battlenet", "xivlauncher", "geforcenow", "discord")
INIZIO_PROGRAMMI = ("chrome", "spotify", "whatsapp", "onlyoffice", "vlc", "telegram")


def programmi():
    for gruppi in (PROGRAMMI, FILM):
        for gruppo in gruppi:
            yield from gruppo.voci


def di_bazzite():
    for gruppi in (GIOCHI, SVILUPPO, DISPOSITIVI, SISTEMA, AIUTO):
        for gruppo in gruppi:
            yield from (v for v in gruppo.voci if isinstance(v, Bazzite))
