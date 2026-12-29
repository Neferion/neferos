"""Quello che il Gaming Center sa installare e avviare.

Ogni voce è una riga: per aggiungere un programma basta scriverla qui.
Tipi:
  sistema   già dentro NeferOS; rif = nome del file .desktop
  flatpak   rif = identificativo; remoto = "flathub" o uno dei DEPOSITI qui sotto
  lutris    client per Windows installato da Lutris; rif = "installazione|gioco" su lutris.net
  web       servizio che gira nel browser, aperto in una finestra sua; rif = indirizzo
  steam     strumento che si aggiunge a Steam; rif = nome della cartella
  appimage  il produttore pubblica un file solo; rif = "foglio dell'ultima versione|nome del file .desktop che ha dentro"
  pacchetto programma ufficiale in un .deb o .rpm, aperto nella cartella della persona e aggiornato ogni giorno;
            rif = "deb o rpm, e il suo deposito firmato|nome del pacchetto|nome del file .desktop che ha dentro".
            La chiave del produttore sta in chiavi/ID.gpg, e la sua impronta in CHIAVI qui sotto
  ffxiv     file che vanno nella cartella di Final Fantasy XIV: vedi ffxiv.py
  portale   lo installa il Portale NeferOS; rif = cosa cercare lì, avvio = il file .desktop che compare quando c'è
  pagina    si fa da un'altra parte, per esempio dentro il gioco; rif = la pagina con i passi
"""

from dataclasses import dataclass

from lingua import ITALIANO, dico


@dataclass(frozen=True)
class Voce:
    id: str
    nome: str
    testo: str
    tipo: str
    rif: str
    icona: str = ""      # nome d'icona; vuoto = quella del programma
    cerca: str = ""      # giochi e parole che portano qui
    sito: str = ""
    remoto: str = "flathub"
    ramo: str = "stable"
    browser: str = ""    # lo stesso servizio nel browser, per i PC su cui il programma non va
    logo: str = ""       # dove il produttore pubblica il suo logo: un PNG o una pagina, e di riserva altri dopo uno spazio
    menu: str = "Game"   # categoria nel menu, per i servizi nel browser
    avvio: str = ""      # nome del file .desktop da aprire, se non è quello del programma
    cartelle: tuple = () # per i flatpak: cartelle della persona che deve vedere, oltre a quelle che ha già

    def __post_init__(self):
        for campo in ("nome", "testo"):
            object.__setattr__(self, campo, dico(getattr(self, campo)))
        if not ITALIANO:
            # In inglese si cerca con le parole inglesi, e quelle italiane restano buone
            object.__setattr__(self, "cerca", f"{self.cerca} {dico(self.cerca)}")


@dataclass(frozen=True)
class Gruppo:
    titolo: str
    voci: tuple
    testo: str = ""

    def __post_init__(self):
        for campo in ("titolo", "testo"):
            object.__setattr__(self, campo, dico(getattr(self, campo)))


# Produttori che non pubblicano su Flathub ma hanno un deposito loro, con lo stesso nome che usano nelle istruzioni
DEPOSITI = {
    "GeForceNOW": "https://international.download.nvidia.com/GFNLinux/flatpak/geforcenow.flatpakrepo",
    "modmanager-origin": "https://chrisdkn.github.io/Amethyst-Mod-Manager/amethyst.flatpakrepo",
    "dlss-updater": "https://recol.github.io/dlss-updater-flatpak/dlss-updater.flatpakrepo",
}

# Chi firma i pacchetti. Anthropic pubblica la sua impronta su code.claude.com/docs/en/desktop-linux,
# OpenAI mette la chiave dentro il pacchetto ufficiale per Fedora
CHIAVI = {
    "claude": "31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE",
    "chatgpt": "3BFA0E4AE8B8CC16A2D9BA684A3B4A566C4660E4",
}

# Le pagine del Play Store: lì chi fa un servizio mette il suo logo, grande e aggiornato, e si legge anche senza browser
PLAY = "https://play.google.com/store/apps/details?id="
# Le icone dei programmi che stanno su Flathub
FLATHUB = "https://dl.flathub.org/repo/appstream/x86_64/icons/128x128/"

NEGOZI = (
    Gruppo("Dove hai comprato i giochi", (
        Voce("steam", "Steam", "Il negozio più grande. I giochi per Windows partono da soli con Proton.",
             "sistema", "steam", cerca="valve counter strike dota star wars the old republic swtor", sito="https://store.steampowered.com"),
        Voce("heroic", "Heroic", "Epic Games, GOG e Amazon in un programma solo.",
             "flatpak", "com.heroicgameslauncher.hgl", cerca="epic games gog galaxy amazon prime gaming cyberpunk witcher", sito="https://heroicgameslauncher.com"),
        Voce("battlenet", "Battle.net", "World of Warcraft, Diablo, Overwatch. Lo installa Lutris.",
             "lutris", "battlenet-standard|battlenet", icona="gc-gioco",
             cerca="blizzard wow world of warcraft classic midnight forever diablo overwatch starcraft hearthstone warcraft", sito="https://www.battle.net",
             logo=PLAY + "com.blizzard.messenger"),
        Voce("ea", "EA app", "The Sims, Mass Effect, It Takes Two. Lo installa Lutris.",
             "lutris", "ea-app-standard|ea-app", icona="gc-negozio-arancio", cerca="origin electronic arts sims mass effect dragon age need for speed it takes two", sito="https://www.ea.com/ea-app",
             logo="https://www.google.com/s2/favicons?sz=256&domain=help.ea.com"),
        Voce("ubisoft", "Ubisoft Connect", "Assassin's Creed, Far Cry, Anno. Lo installa Lutris.",
             "lutris", "ubisoft-connect-latest|ubisoft-connect", icona="gc-negozio-blu", cerca="uplay assassin creed far cry anno the division", sito="https://www.ubisoft.com",
             logo="https://lutris.net/games/icon/ubisoft-connect.png"),
        Voce("rockstar", "Rockstar Games Launcher", "GTA e Red Dead Redemption. Lo installa Lutris.",
             "lutris", "rockstar-games-launcher-latest|rockstar-games-launcher", icona="gc-negozio-acqua", cerca="gta grand theft auto red dead redemption rdr2", sito="https://www.rockstargames.com",
             logo="https://www.rockstargames.com/"),
        Voce("epic", "Epic Games Launcher", "Il launcher di Epic per Linux, quello di Fortnite. Pacchetto non ufficiale.",
             "flatpak", "com.epicgames.launcher", icona="gc-negozio-notte", cerca="fortnite epic games rocket league fall guys", sito="https://store.epicgames.com",
             logo=FLATHUB + "com.epicgames.launcher.png"),
        Voce("itch", "itch", "Giochi indipendenti, tanti gratuiti.",
             "flatpak", "io.itch.itch", cerca="indie indipendenti gratis", sito="https://itch.io"),
    )),
    Gruppo("Giochi con un launcher tutto loro", (
        Voce("ffxiv", "Final Fantasy XIV", "Il launcher ufficiale, per chi non l'ha comprato su Steam. Lo installa Lutris.",
             "lutris", "final-fantasy-xiv-online-official|final-fantasy-xiv-online", icona="gc-gioco", cerca="ffxiv ff14 square enix", sito="https://www.finalfantasyxiv.com",
             logo="https://eu.finalfantasyxiv.com/"),
        Voce("minecraft", "Minecraft Launcher", "Quello di Mojang, per la versione Java. Il pacchetto non è ufficiale.",
             "flatpak", "com.mojang.Minecraft", cerca="minecraft java mojang microsoft", sito="https://www.minecraft.net"),
        Voce("prism", "Prism Launcher", "Minecraft Java, con mod e modpack.",
             "flatpak", "org.prismlauncher.PrismLauncher", cerca="minecraft java forge fabric modpack curseforge", sito="https://prismlauncher.org"),
        Voce("bedrock", "Minecraft Bedrock Launcher", "La versione di telefoni e console. Non è ufficiale, e serve il gioco comprato sul Play Store.",
             "flatpak", "io.mrarm.mcpelauncher", cerca="minecraft bedrock pocket edition android xbox realms", sito="https://minecraft-linux.github.io"),
        Voce("sober", "Sober", "Per giocare a Roblox.",
             "flatpak", "org.vinegarhq.Sober", cerca="roblox", sito="https://sober.vinegarhq.org"),
        Voce("bolt", "Bolt Launcher", "RuneScape e Old School RuneScape.",
             "flatpak", "com.adamcake.Bolt", cerca="runescape osrs old school jagex runelite", sito="https://github.com/Adamcake/Bolt"),
    )),
    Gruppo("Tutti gli altri giochi per Windows", (
        Voce("lutris", "Lutris", "Migliaia di installazioni guidate, anche per giochi di vent'anni fa.",
             "sistema", "net.lutris.Lutris", cerca="windows exe wine vecchi giochi star citizen guild wars elder scrolls", sito="https://lutris.net"),
        Voce("faugus", "Faugus Launcher", "Hai un file .exe? Lo apri e giochi, senza altro da impostare.",
             "flatpak", "io.github.Faugus.faugus-launcher", cerca="windows exe umu proton", sito="https://github.com/Faugus/faugus-launcher"),
        Voce("bottles", "Bottles", "Ogni programma per Windows nel suo spazio separato.",
             "flatpak", "com.usebottles.bottles", cerca="windows exe wine programmi", sito="https://usebottles.com"),
    )),
)

MOD = (
    Gruppo("Final Fantasy XIV", (
        Voce("xivlauncher", "XIVLauncher", "Accesso rapido e plugin, con Dalamud. Non è ufficiale.",
             "flatpak", "dev.goats.xivlauncher", cerca="final fantasy xiv ffxiv ff14 dalamud penumbra", sito="https://goatcorp.github.io"),
        Voce("xlcore", "XIVLauncher per Steam", "La versione per chi ha comprato il gioco su Steam. Non è ufficiale.",
             "steam", "XLM", icona="gc-gioco", cerca="final fantasy xiv ffxiv ff14 xlcore xlm dalamud", sito="https://goatcorp.github.io/faq/steamdeck",
             logo=FLATHUB + "dev.goats.xivlauncher.png"),
        Voce("textools", "TexTools", "Le mod per l'aspetto di personaggi e oggetti. Trova da solo il gioco di XIVLauncher. Lo installa Lutris.",
             "lutris", "ffxiv-textools-v3100|textools", icona="gc-strumento", cerca="final fantasy xiv ffxiv ff14 tex tools mod modpack ttmp penumbra",
             sito="https://github.com/TexTools/FFXIV_TexTools_UI",
             logo="https://raw.githubusercontent.com/TexTools/FFXIV_TexTools_UI/master/FFXIV_TexTools/Resources/ffxivmeteorlogo.png"),
        Voce("gposingway", "ReShade per FFXIV", "Filtri grafici e preset, anche quelli nati per GShade. Lavora con XIVLauncher. Scarica 500 MB.",
             "ffxiv", "gposingway", icona="gc-strumento", cerca="final fantasy xiv ffxiv ff14 gshade reshade gposingway filtri preset shader foto gpose",
             sito="https://github.com/gposingway/gposingway",
             logo="https://www.google.com/s2/favicons?sz=256&domain=reshade.me"),
        Voce("iinact", "IINACT", "Misura danni e cure, al posto di ACT. È un plugin: si aggiunge dal gioco, aperto con XIVLauncher.",
             "pagina", "https://www.iinact.com/installation/", icona="gc-strumento", cerca="final fantasy xiv ffxiv ff14 act advanced combat tracker dps meter danni parser dalamud overlay cactbot",
             sito="https://github.com/marzent/IINACT",
             logo="https://raw.githubusercontent.com/marzent/IINACT/main/images/icon.png"),
    ), "Lavorano tutti sulla stessa cartella del gioco, quindi vanno d'accordo. Square Enix però vieta i programmi non suoi: può sospendere chi li usa."),
    Gruppo("World of Warcraft", (
        Voce("curseforge", "CurseForge", "Il catalogo di addon più grande, con il suo programma ufficiale. Va bene anche per Minecraft Java.",
             "flatpak", "com.overwolf.curseforge", cerca="wow world of warcraft addon overwolf weakauras dbm minecraft mod modpack hytale",
             sito="https://www.curseforge.com", cartelle=("~/Games",)),
        Voce("wowupcf", "WowUp (CurseForge)", "Gli stessi addon, in un programma a codice aperto fatto solo per WoW.",
             "appimage", "https://github.com/WowUp/WowUp.CF/releases/latest/download/latest-linux.yml|wowup-cf", icona="gc-mod",
             cerca="wow world of warcraft addon curseforge weakauras dbm", sito="https://wowup.io", logo="https://wowup.io/assets/icons/apple-touch-icon.png"),
        Voce("wowup", "WowUp (Wago)", "Lo stesso programma, ma con gli addon di Wago, TukUI e GitHub. Fa a meno di CurseForge.",
             "appimage", "https://github.com/WowUp/WowUp/releases/latest/download/latest-linux.yml|wowup", icona="gc-mod",
             cerca="wow world of warcraft addon wago elvui tukui weakauras", sito="https://wowup.io", logo="https://wowup.io/assets/icons/apple-touch-icon.png"),
    ), "Gli addon qui sono ammessi: Blizzard ha regole apposta per chi li fa. La prima volta questi programmi chiedono dov'è il gioco: "
       "con Battle.net installato da qui è in Games/battlenet/drive_c/Program Files (x86)/World of Warcraft."),
    Gruppo("AION 2", (
        Voce("aion2hub", "AION2 Hub", "Orari degli eventi, mappe, oggetti e build. Si apre nel browser, in inglese.",
             "web", "https://aion2hub.me/en", icona="gc-gioco", cerca="aion 2 ncsoft mappa build database timer fratture boss",
             sito="https://aion2hub.me/en", logo="https://aion2hub.me/api/og/icon.png"),
    ), "Il gioco si installa da Steam. Per i tuoi danni ha già un misuratore: Ctrl+X. Quelli esterni su Linux non funzionano, perché leggono la rete con un driver di Windows."),
    Gruppo("Giochi in solitaria", (
        Voce("amethyst", "Amethyst Mod Manager", "Le mod di Nexus Mods e Thunderstore per un centinaio di giochi. Fa su Linux quello che fa Vortex.",
             "flatpak", "io.github.Amethyst.ModManager", icona="gc-mod",
             cerca="vortex mod organizer nexus mods nexusmods thunderstore skyrim fallout witcher cyberpunk stardew baldurs gate valheim lethal company",
             sito="https://github.com/ChrisDKN/Amethyst-Mod-Manager", logo="https://raw.githubusercontent.com/ChrisDKN/Amethyst-Mod-Manager/main/src/icons/Logo.png",
             remoto="modmanager-origin"),
    ), "Online le mod possono costarti l'account: usale solo nei giochi in solitaria."),
)

PROTON = (
    Gruppo("Altri strumenti per Proton", (
        Voce("protonplus", "ProtonPlus", "Tutte le altre versioni di Proton, anche per Heroic, Lutris e Bottles.",
             "flatpak", "com.vysp3r.ProtonPlus", cerca="proton ge cachyos tkg wine versioni protonup", sito="https://github.com/Vysp3r/ProtonPlus"),
        Voce("protontricks", "Protontricks", "Aggiunge a un gioco di Steam i componenti di Windows che gli mancano.",
             "flatpak", "com.github.Matoking.protontricks", cerca="winetricks dll dotnet vcredist", sito="https://github.com/Matoking/protontricks"),
    )),
)

STRUMENTI = (
    Gruppo("Con gli amici", (
        Voce("discord", "Discord", "Voce, chat e schermo condiviso.",
             "flatpak", "com.discordapp.Discord", cerca="chat voce amici", sito="https://discord.com"),
        Voce("teamspeak", "TeamSpeak", "Voce con pochissimo ritardo. È la nuova versione 6, ancora in prova.",
             "flatpak", "com.teamspeak.TeamSpeak", cerca="chat voce ts3 ts6", sito="https://www.teamspeak.com"),
    )),
    Gruppo("Registrare e trasmettere", (
        Voce("registratore", "GPU Screen Recorder", "Salva gli ultimi minuti di gioco, e quasi non pesa sugli FPS.",
             "flatpak", "com.dec05eba.gpu_screen_recorder", cerca="shadowplay replay registra video clip nvidia app geforce experience medal", sito="https://git.dec05eba.com/gpu-screen-recorder/about"),
        Voce("obs", "OBS Studio", "Dirette su Twitch e YouTube, e registrazioni.",
             "flatpak", "com.obsproject.Studio", cerca="streaming twitch youtube diretta registra", sito="https://obsproject.com"),
    )),
    Gruppo("Prestazioni", (
        Voce("missioncenter", "Mission Center", "Somiglia alla Gestione attività di Windows. Si apre con Ctrl+Maiusc+Esc.",
             "flatpak", "io.missioncenter.MissionCenter", cerca="gestione attività task manager processi termina bloccato cpu gpu ram memoria hwmonitor process lasso", sito="https://missioncenter.io",
             avvio="org.neferos.Attivita"),
        Voce("mangojuice", "Mango Juice", "Decide cosa mostra il contatore degli FPS, e dove.",
             "flatpak", "io.github.radiolamp.mangojuice", cerca="mangohud fps contatore overlay temperature afterburner rivatuner rtss capframex", sito="https://github.com/radiolamp/mangojuice"),
        Voce("lact", "LACT", "Ventole, consumi e frequenze della scheda video.",
             "flatpak", "io.github.ilya_zlobintsev.LACT", cerca="overclock undervolt ventole gpu afterburner msi adrenalin nvidia app", sito="https://github.com/ilya-zlobintsev/LACT"),
        Voce("coolercontrol", "CoolerControl", "Temperature e curve delle ventole, anche dei dissipatori a liquido.",
             "portale", "CoolerControl", avvio="org.coolercontrol.CoolerControl", icona="gc-strumento", cerca="ventole dissipatore temperature pompa corsair icue nzxt hwinfo fan control", sito="https://docs.coolercontrol.org",
             logo="https://gitlab.com/coolercontrol/coolercontrol/-/raw/main/packaging/metadata/org.coolercontrol.CoolerControl.png"),
        Voce("cpux", "CPU-X", "Processore, scheda madre e memoria nei dettagli, come CPU-Z.",
             "flatpak", "io.github.thetumultuousunicornofdarkness.cpu-x", cerca="cpu-z cpuz hwinfo aida scheda madre ram frequenze tensioni modello", sito="https://thetumultuousunicornofdarkness.github.io/CPU-X"),
    )),
    Gruppo("DLSS, FSR e XeSS", (
        Voce("dlssupdater", "DLSS Updater", "Porta DLSS, FSR e XeSS all'ultima versione in tutti i giochi insieme, dopo averne fatto una copia.",
             "flatpak", "io.github.recol.dlss-updater", icona="gc-strumento", cerca="dlss fsr xess dll aggiornare upscaling frame generation nvidia rtx dlss swapper",
             sito="https://github.com/Recol/DLSS-Updater", logo="https://raw.githubusercontent.com/Recol/DLSS-Updater/main/dlss_updater/icons/dlss_updater.png",
             remoto="dlss-updater", ramo="master"),
        Voce("goverlay", "Goverlay", "Mette OptiScaler e la generazione di fotogrammi nei giochi che non li hanno. Regola anche contatore degli FPS e filtri. Occupa 1 GB.",
             "flatpak", "io.github.benjamimgois.goverlay", cerca="optiscaler lossless scaling lsfg frame generation dlss fsr xess mangohud vkbasalt reshade filtri fps swapper", sito="https://github.com/benjamimgois/goverlay"),
    ), "Cambiano i file dentro i giochi. Fallo solo in quelli in solitaria: online un anti-cheat può bloccarti l'account."),
    Gruppo("VPN", (
        Voce("protonvpn", "Proton VPN", "A codice aperto, con un piano gratuito senza limiti di traffico. Pacchetto non ufficiale.",
             "flatpak", "com.protonvpn.www", cerca="protonvpn privacy rete gratis nordvpn bitdefender expressvpn", sito="https://protonvpn.com/it"),
    ), "Protegge la connessione, ma di solito alza un po' il ping."),
    Gruppo("Controller, mouse, volanti e luci", (
        Voce("rimappa", "Cambia tasti", "Riassegna i tasti di tastiera, mouse e controller.",
             "sistema", "input-remapper-gtk", icona="input-remapper", cerca="input remapper rimappa macro controller"),
        Voce("piper", "Piper", "Tasti, DPI e luci dei mouse da gioco, Logitech soprattutto.",
             "flatpak", "org.freedesktop.Piper", cerca="logitech mouse dpi g hub steelseries", sito="https://github.com/libratbag/piper"),
        Voce("solaar", "Solaar", "Mouse e tastiere Logitech senza fili: batteria, tasti e abbinamento al ricevitore.",
             "flatpak", "io.github.pwr_solaar.solaar", cerca="logitech g hub options unifying bolt lightspeed batteria ricevitore", sito="https://pwr-solaar.github.io/Solaar"),
        Voce("polychromatic", "Polychromatic", "Luci ed effetti dei dispositivi Razer.",
             "flatpak", "app.polychromatic.controller", cerca="razer synapse rgb luci", sito="https://polychromatic.app"),
        Voce("openrgb", "OpenRGB", "Le luci di scheda madre, RAM e ventole, di ogni marca.",
             "flatpak", "org.openrgb.OpenRGB", cerca="rgb luci led asus aura msi corsair icue armoury crate mystic light signalrgb steelseries", sito="https://openrgb.org"),
        Voce("oversteer", "Oversteer", "Volanti Logitech, Thrustmaster e Fanatec.",
             "flatpak", "io.github.berarma.Oversteer", cerca="volante g29 g920 thrustmaster simulatore guida", sito="https://github.com/berarma/oversteer"),
    )),
)

EMULATORI = (
    Gruppo("Tutto in uno", (
        Voce("retrodeck", "RetroDECK", "Tutti gli emulatori già configurati, in una schermata sola. Occupa 6,5 GB.",
             "flatpak", "net.retrodeck.retrodeck", cerca="emudeck emulatore console retro es-de", sito="https://retrodeck.net"),
        Voce("retroarch", "RetroArch", "Decine di console in un programma. Più libertà, più impostazioni.",
             "flatpak", "org.libretro.RetroArch", cerca="emulatore nes snes megadrive gameboy retro", sito="https://www.retroarch.com"),
    )),
    Gruppo("Una console alla volta", (
        Voce("duckstation", "DuckStation", "PlayStation.", "flatpak", "org.duckstation.DuckStation", icona="", cerca="ps1 psx emulatore", sito="https://www.duckstation.org"),
        Voce("pcsx2", "PCSX2", "PlayStation 2.", "flatpak", "net.pcsx2.PCSX2", cerca="ps2 emulatore", sito="https://pcsx2.net"),
        Voce("rpcs3", "RPCS3", "PlayStation 3.", "flatpak", "net.rpcs3.RPCS3", cerca="ps3 emulatore", sito="https://rpcs3.net"),
        Voce("ppsspp", "PPSSPP", "PSP.", "flatpak", "org.ppsspp.PPSSPP", cerca="psp emulatore", sito="https://www.ppsspp.org"),
        Voce("dolphin", "Dolphin", "GameCube e Wii.", "flatpak", "org.DolphinEmu.dolphin-emu", cerca="gamecube wii emulatore", sito="https://dolphin-emu.org"),
        Voce("cemu", "Cemu", "Wii U.", "flatpak", "info.cemu.Cemu", cerca="wii u emulatore", sito="https://cemu.info"),
        Voce("scummvm", "ScummVM", "Le avventure punta e clicca, come Monkey Island.", "flatpak", "org.scummvm.ScummVM", cerca="monkey island lucasarts avventure grafiche", sito="https://www.scummvm.org"),
        Voce("dosbox", "DOSBox Staging", "I giochi per DOS.", "flatpak", "io.github.dosbox-staging", cerca="dos msdos emulatore", sito="https://www.dosbox-staging.org"),
    ), "I giochi li metti tu, dai dischi e dalle cartucce che possiedi."),
)

CLOUD = (
    Gruppo("Giochi dal cloud", (
        Voce("geforcenow", "GeForce NOW", "I giochi che hai già su Steam, Epic e altri, su un PC NVIDIA a distanza. Client ufficiale.",
             "flatpak", "com.nvidia.geforcenow", icona="gc-nube-acqua", cerca="nvidia gfn cloud streaming fortnite", sito="https://www.nvidia.com/it-it/geforce-now",
             remoto="GeForceNOW", ramo="master", browser="https://play.geforcenow.com/",
             logo=PLAY + "com.nvidia.geforcenow"),
        Voce("xbox", "Xbox Cloud Gaming", "Il catalogo di Game Pass, senza scaricare niente.",
             "web", "https://www.xbox.com/play", icona="gc-nube-viola", cerca="game pass xcloud microsoft cloud", sito="https://www.xbox.com/it-IT/cloud-gaming",
             logo=PLAY + "com.microsoft.xboxone.smartglass"),
        Voce("luna", "Amazon Luna", "Una scelta di giochi compresa in Prime.",
             "web", "https://luna.amazon.it/", icona="gc-nube-arancio", cerca="amazon prime gaming cloud", sito="https://luna.amazon.it",
             logo="https://luna.amazon.it/"),
        Voce("boosteroid", "Boosteroid", "I giochi che hai già su Steam, Epic, Battle.net e altri, su un PC a distanza.",
             "web", "https://cloud.boosteroid.com/", icona="gc-nube-blu", cerca="cloud streaming", sito="https://boosteroid.com",
             logo=PLAY + "com.boosteroid.streaming"),
        Voce("shadow", "Shadow PC", "Un PC Windows intero a distanza, con i giochi che ci metti tu. Client ufficiale.",
             "appimage", "https://update.shadow.tech/launcher/prod/linux/ubuntu_18.04/latest-linux.yml|shadow-launcher", icona="gc-nube-notte",
             cerca="shadowpc shadow tech cloud pc windows", sito="https://shadow.tech", browser="https://pc.shadow.tech/",
             logo=PLAY + "com.blade.shadowcloudgaming"),
    ), "Il gioco gira su un computer lontano e qui arriva il video. Servono un account e una connessione stabile, meglio se via cavo."),
    Gruppo("Dal tuo PC o dalla tua console", (
        Voce("sunshine", "Sunshine", "Porta i giochi di questo PC sul telefono, sulla TV e su altri computer, che li ricevono con Moonlight.",
             "portale", "Sunshine", avvio="dev.lizardbyte.app.Sunshine", icona="gc-nube-arancio", cerca="moonlight gamestream streaming locale tv telefono", sito="https://app.lizardbyte.dev/Sunshine",
             logo="https://raw.githubusercontent.com/LizardByte/Sunshine/master/sunshine.png"),
        Voce("moonlight", "Moonlight", "Gioca qui con un altro PC di casa che ha Sunshine.",
             "flatpak", "com.moonlight_stream.Moonlight", cerca="sunshine gamestream streaming locale", sito="https://moonlight-stream.org"),
        Voce("steamlink", "Steam Link", "I giochi di Steam di un altro PC, su questo schermo.",
             "flatpak", "com.valvesoftware.SteamLink", cerca="remote play streaming locale", sito="https://store.steampowered.com/remoteplay"),
        Voce("chiaki", "chiaki-ng", "La tua PlayStation 4 o 5 a distanza. Non è di Sony.",
             "flatpak", "io.github.streetpea.Chiaki4deck", cerca="playstation remote play ps5 ps4", sito="https://streetpea.github.io/chiaki-ng"),
        Voce("xstreaming", "XStreaming", "La tua Xbox a distanza, e Game Pass. Non è di Microsoft.",
             "flatpak", "io.github.Geocld.XStreamingDesktop", cerca="xbox remote play game pass xcloud", sito="https://github.com/Geocld/XStreaming-desktop"),
    ), "Il gioco gira a casa tua e qui arriva il video. Non si paga niente."),
)

AI = (
    Gruppo("Per chiedere, scrivere e programmare", (
        Voce("claude", "Claude", "L'assistente di Anthropic, con Claude Code. Client ufficiale, in beta su Linux.",
             "pacchetto", "deb https://downloads.claude.ai/claude-desktop/apt/stable|claude-desktop|com.anthropic.Claude", icona="gc-ai",
             cerca="anthropic ai intelligenza artificiale assistente chat code cowork", sito="https://claude.com",
             browser="https://claude.ai/new", logo="https://claude.ai/apple-touch-icon.png https://claude.com/apple-touch-icon.png", menu="Network"),
        Voce("chatgpt", "ChatGPT", "L'assistente di OpenAI, con Codex. Client ufficiale, in anteprima su Linux. Occupa circa 3 GB.",
             "pacchetto", "rpm https://persistent.oaistatic.com/codex-app-prod/linux/rpm/x86_64|chatgpt|chatgpt", icona="gc-ai",
             cerca="openai gpt codex ai intelligenza artificiale assistente chat", sito="https://chatgpt.com",
             browser="https://chatgpt.com/", logo="https://openai.com/apple-icon.png https://chatgpt.com/", menu="Network"),
        Voce("gemini", "Gemini", "L'assistente di Google. Per Linux non c'è un client: si apre nel browser, in una finestra sua.",
             "web", "https://gemini.google.com/app", icona="gc-ai",
             cerca="google bard ai intelligenza artificiale assistente chat", sito="https://gemini.google.com",
             logo="https://gemini.google.com/app", menu="Network"),
        Voce("copilot", "Copilot", "L'assistente di Microsoft. Per Linux non c'è un client: si apre nel browser, in una finestra sua.",
             "web", "https://copilot.com/", icona="gc-ai",
             cerca="microsoft bing ai intelligenza artificiale assistente chat", sito="https://copilot.com",
             logo=PLAY + "com.microsoft.office.officehubrow https://copilot.com/", menu="Network"),
    ), "Serve un account. Quello che scrivi va sui server di chi li fa."),
)

# Nome, titolo, simbolo, riga sotto il titolo, gruppi
SEZIONI = (
    ("guida", dico("Guida ai giochi"), "gc-guida-symbolic", "", ()),
    ("negozi", dico("Negozi e launcher"), "gc-negozi-symbolic", dico("Installa quello dove hai i giochi. Poi lo apri da qui o dal menu."), NEGOZI),
    ("mod", dico("Mod e addon"), "gc-mod-symbolic", dico("Quello che si aggiunge ai giochi. Se l'account corre un rischio, lo trovi scritto."), MOD),
    ("proton", "Proton", "gc-proton-symbolic", dico("È il pezzo che fa girare i giochi per Windows su Linux."), PROTON),
    ("strumenti", dico("Strumenti"), "gc-strumenti-symbolic", dico("Amici, dirette, prestazioni, rete e periferiche."), STRUMENTI),
    ("emulatori", dico("Emulatori"), "gc-emulatori-symbolic", dico("Le console di una volta."), EMULATORI),
    ("ottimizza", dico("Ottimizzazioni"), "gc-ottimizza-symbolic", dico("Cosa è già acceso e cosa puoi accendere tu."), ()),
    ("cloud", "Cloud gaming", "gc-cloud-symbolic", dico("Giochi in streaming, dal cloud o da casa tua."), CLOUD),
    ("ai", dico("Assistenti AI"), "gc-ai-symbolic", dico("Claude, ChatGPT, Gemini e Copilot, ognuno nella sua finestra."), AI),
)

# In un browser qualsiasi della famiglia di Chrome i servizi cloud funzionano; Firefox a Luna non basta
BROWSER = ("com.google.Chrome", "com.microsoft.Edge", "com.brave.Browser", "org.chromium.Chromium")

CONSIGLIATI = ("heroic", "battlenet", "discord", "missioncenter", "geforcenow", "faugus", "registratore", "mangojuice")


def tutte():
    for _nome, _titolo, _simbolo, _testo, gruppi in SEZIONI:
        for gruppo in gruppi:
            yield from gruppo.voci


VOCI = {voce.id: voce for voce in tutte()}
