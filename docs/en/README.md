# NeferOS guide

[Italiano](../README.md) · **English**

How to use it every day. This is about the KDE version; the GNOME one has [its own page](gnome.md), but the part about games is the same.

> What arrives with **RC 2**, on January 9, 2027, is already here too. If something is still missing in your NeferOS, it comes by itself with that version. If you chose the *Testing* channel you already have everything.

<!-- se: github -->
**Don't have it yet?** [Install it](install.md) · [Look at it in a virtual machine](virtual-machine.md)

<!-- se: github -->
- [First steps](#first-steps)
- [If you come from Windows](#if-you-come-from-windows)
- [NeferOS Portal](#neferos-portal)
- [Gaming Center](#gaming-center)
- [Game guide](#game-guide)
- [Mods and add-ons](#mods-and-add-ons)
- [Games and performance](#games-and-performance)
- [4K and HDR screens](#4k-and-hdr-screens)
- [Look](#look)
- [Language](#language)
- [Commands](#commands)
- [If something's wrong](#if-somethings-wrong)

## First steps

1. **Connect to the Internet**, if you didn't while installing. You choose the Wi-Fi from the network icon in the bar.
2. **Have a look at the [NeferOS Portal](#neferos-portal).** It opens by itself the first time you log in. It asks how you want the taskbar, the NeferOS one or one at the bottom as on Windows. Then you choose the theme and install the programs you use, and at the top it says whether the graphics card is ready. Afterwards you'll find it in the menu.
3. **Open Steam** and sign in with your account. Windows games are downloaded and launched like any other.
4. **If a notification appears, press Set up.** While you download a game, NeferOS checks whether it needs something. Usually it doesn't, and you won't see anything.
5. **Do you play outside Steam too?** Epic, GOG, Battle.net, EA, Ubisoft and the others are installed from the [Gaming Center](#gaming-center), the purple icon in the dock.
6. **For every other program there's Bazaar**, the market stall in the dock. You search for the name and press install, without downloading anything from websites.
7. **Restart now and then.** Updates get ready by themselves and take effect when you restart.

![Two notifications while Steam is downloading: The Elder Scrolls Online needs GE-Proton, and there is a Set up button; Apex Legends can't be played on Linux](avvisi.jpg)

## If you come from Windows

Many shortcuts are the same.

| In Windows | In NeferOS |
|---|---|
| Start menu | The NeferOS logo, or the `Windows` key |
| Taskbar | It can sit at the bottom as on Windows: NeferOS asks you the first time you log in. [Windows-like taskbar](#windows-like-taskbar) |
| Search | `Alt + Space`: programs, settings and files |
| Task Manager | `Ctrl + Shift + Esc`, the same |
| File Explorer | `Windows + E`, the same |
| Settings | `Windows + I`, the same |
| Screenshot | `Windows + Shift + S`, the same, or `Print Screen` |
| Show desktop | `Windows + D`, the same |
| This PC, Recycle Bin and folders on the desktop | You choose them in the Portal, under *Appearance*. [Desktop icons](#desktop-icons) |
| The Windows `C:` drive | In *This PC*, in the Portal, with the other disks |
| Switch window, close window | `Alt + Tab` and `Alt + F4`, the same |
| Lock the PC | `Windows + L`, the same |
| Microsoft Store | Bazaar, in the dock |
| An `.exe` file | From the Gaming Center: Faugus Launcher for a game, Bottles for a program |
| Windows, if it's on the PC too | You choose it when you turn on the PC, or with *Restart in Windows* among the programs. [How they live together](install.md#next-to-windows) |

**If a game freezes:** press `Windows + Ctrl + Esc` and click on the game. It closes at once.

## NeferOS Portal

It opens by itself the first time you log in, and then it stays in the menu. It gathers in one window what you can do with this PC, explained in simple words. Next to every choice you can see the current one. If you don't know where to look, type it at the top: "headphones", "office" or "ssh" take you to the right place.

![The first page of the NeferOS Portal: choice of theme, game stores and everyday programs](portale.jpg)

| Section | What's in it |
|---|---|
| **Appearance** | The style, NeferOS or WhiteSur, by night, by day or automatic. The taskbar, the wallpaper and the desktop icons |
| **Games** | What goes around the Gaming Center: DLSS and FSR for every game, plugins for full-screen Steam, playing from another screen |
| **Programs** | Browsers, chat, office, photos and videos, already picked. All the others are in Bazaar |
| **Movies and music** | Netflix, RaiPlay, DAZN, Spotify and the others, each in its own window |
| **This PC** | Your disks, the space left and your folders |
| **Devices** | Bluetooth, screen and HDR, lights, mice, controllers, headsets, TV and disks |
| **System** | Power, battery percentage, sleep, language, virtual machines, and the choice between NeferOS and Windows when you turn on the PC |
| **Updates** | You look for the new version, download it and apply it from here. There are also the channel and the way back to the previous version |
| **Help** | There's no sound, a game won't close, things got worse after an update. There are also the table for people coming from Windows, and the forms to report a problem or leave feedback |

![The System section of the Portal: next to every item there is the current choice, such as Balanced and The PC stays on](portale-sistema.jpg)

### Updates

NeferOS looks for a new version once a day, downloads it while you use the PC and sets it aside. It applies from the next restart, whenever you like: it never restarts by itself.

![The Updates page of the Portal: a golden ring, the current version and the Check now button](aggiornamenti.jpg)

- **To do it right away** press *Check now*. The ring fills up as it downloads, and you can close the window. When the new version is ready it asks whether to restart. If you're doing something else, or you've closed the window, you get a notification with the same buttons: *Restart now* and *Later*.
- **If something gets worse with the new version**, you go back to the previous one from here. It always stays on the disk.
- **If your graphics card needs another edition**, the Portal tells you and switches to it. It happens when you install with the ISO for a different card, or change the card.
- **Bazzite's window** stays in the menu, is called *System Updater* and does the same job.

<details>
<summary><b>What about Bazzite's Portal?</b></summary>

It stays in the menu, as it was. Many items in ours use its very commands, and read them from its file every time it opens: if Bazzite changes one it changes here too, and if it adds one it appears under *New in Bazzite*. The ones that would take the PC back to Bazzite are missing on purpose: in their place there are the channel and the previous version of NeferOS.

When a password is needed, the Portal asks for it. The few items that ask questions open in the terminal.

</details>

## Gaming Center

It's the purple icon in the dock, next to Lutris. It installs what you need for playing, and then it launches it. You can also search for the name of a game: "wow" takes you to Battle.net, "fortnite" to Epic and GeForce NOW.

![The Gaming Center on the Stores and launchers page: Steam is ready to launch, next to Heroic, Battle.net, EA and the others with the Install button](gaming-center.jpg)

| Section | What's in it |
|---|---|
| **Game guide** | What each game needs to start, and the button that sets it in Steam: see [below](#game-guide) |
| **Stores and launchers** | Steam, Heroic (Epic, GOG and Amazon), Battle.net, EA, Ubisoft, Rockstar, Epic, itch, Final Fantasy XIV, the Minecraft, Roblox and RuneScape launchers, plus Lutris, Faugus and Bottles |
| **Mods and add-ons** | For [Final Fantasy XIV](#final-fantasy-xiv-with-mods), World of Warcraft and AION 2, and Amethyst for mods of single-player games: see [below](#mods-and-add-ons) |
| **Proton** | GE-Proton, which then updates itself, and a ready-to-copy line of launch options for Steam |
| **Tools** | Discord, recording and streaming, task manager, FPS counter, graphics card, fans, DLSS, FSR and XeSS, VPN, controllers, mice, wheels and lights |
| **Emulators** | RetroDECK, RetroArch and the emulators for single consoles |
| **Optimizations** | The ones already active, checked on the spot, and the ones you can turn on: power profile, DLSS or FSR, V-Cache, scheduler, anti-cheat |
| **Cloud gaming** | GeForce NOW, Xbox Cloud Gaming, Amazon Luna, Boosteroid and Shadow PC. For playing from another PC or console at home: Sunshine, Moonlight, Steam Link, chiaki-ng and XStreaming |
| **AI assistants** | Claude, ChatGPT, Gemini and Copilot |

<details>
<summary><b>Where the programs come from</b></summary>

- **Almost all of them from Flathub**, installed for the whole PC and updated together with the system. Amethyst and DLSS Updater arrive the same way, but from their makers' signed repository.
- **GeForce NOW from NVIDIA's repository**, which publishes it on its own. NVIDIA officially supports it only on Ubuntu. If the window doesn't open: `flatpak override --user --nosocket=wayland com.nvidia.geforcenow`. It wants a graphics card that decodes H.264 or H.265 with Vulkan: without one, for example in a virtual machine, it closes with error 0xC0F11312. In that case the Gaming Center tells you before starting it: you can try anyway, or open it in the browser, which uses the processor.
- **Battle.net, EA, Ubisoft, Rockstar, TexTools and the official Final Fantasy XIV launcher** are Windows programs: Lutris installs them, and the Gaming Center shows them when it's done.
- **Shadow PC from Shadow's website**, which publishes it as an AppImage. The Gaming Center checks its SHA-512 fingerprint and puts it in the menu; then it updates itself. If the video doesn't start there's the browser version, behind the three dots on its card, which stops at 1440p and 60 Hz.
- **WowUp from its GitHub page**, as an AppImage, with the same fingerprint check.
- **Xbox, Luna and Boosteroid** run in the browser, in a window of their own. If a suitable browser is missing Chrome is installed, with permission to see controllers.
- **Claude and ChatGPT from their makers' repositories**: they are the official Linux clients, still in testing. Anthropic publishes a `.deb` for Ubuntu and Debian, OpenAI an `.rpm` for Fedora 43 and 44, so NeferOS isn't among the systems they support. The Gaming Center checks the signature, unpacks them in `~/.local/share/neferos/programmi` without touching the system and looks for new versions once a day, never while you play. ChatGPT downloads 600 MB and takes up about 3 GB after the first start.
- **Gemini and Copilot** open in the browser: Google and Microsoft don't make a Linux client.
- **Sunshine and CoolerControl** are installed by the Portal with Bazzite's commands, because they need system permissions. The Gaming Center takes you there, and then launches them.
- **GE-Proton** from its official GitHub page, checked against its SHA-512 fingerprint before it's installed. In Steam it's called *GE-Proton (always the latest)*: once a day it looks for a new version, released at least two days before, about 600 MB, never while you play, and the games that use it move to it by themselves.

The Claude, ChatGPT, Gemini and Copilot logos are trademarks of Anthropic, OpenAI, Google and Microsoft. The project contains no copies of them: the Gaming Center downloads them from their websites when you open the section. The Portal does the same with Netflix, YouTube and the other services in *Movies and music*. NeferOS is not connected to any of these companies.

</details>

## Game guide

It's the second item in the Gaming Center. It shows the Steam games you have on this PC, the MMOs and the most searched online games. For all the others just type the name in the search box: there are about 35,000 of them, and it also understands "ff14", "swtor" or "gta 5".

![The Steam games on the PC: under each name it says whether it runs, and at the top there is the Set up button](guida-giochi.jpg)

Each card tells you:

- **whether the game starts**, and for how many Linux players it works;
- **which Proton to use**. Usually the one Steam chooses by itself. Another one is suggested only when the numbers clearly say it works better;
- **which launch options to turn on**, with what they're for and how many people use them;
- **whether the anti-cheat blocks it**, completely or only online;
- **what to try if it doesn't start**, in order;
- **how many hours you've played it**, when the last time was and how much space it takes, if it's on this PC. You can also uninstall it from there.

![The card of The Elder Scrolls Online: it runs for 51 players out of 53, it needs GE-Proton, and the Set up button installs it](guida-scheda.jpg)

It can't guarantee that a game will start: it tells you what worked for others.

### The Set up button

When a game on this PC needs something, NeferOS sets it up: it installs GE-Proton if it's missing, closes Steam, writes the Proton version and the launch options and opens it again on the game. You'll find it on the card, at the top of the page for all the games together, and in the notification that appears while you download one.

- It closes Steam only after asking, and never with a game open.
- The notification stays on the screen until you answer, for ten minutes at most. If you've already chosen a Proton for that game yourself, it doesn't appear.
- The launch options you had written stay. It adds the missing ones.
- To go back, open the game's card, *If it doesn't start*, *Put back*.
- With the *Set up new games automatically* switch it stops asking: it does it when Steam is closed, and only for games you've never opened and for which you haven't already made a choice. It's off to begin with.

DW-Proton, which a few games like Arknights: Endfield need, has to be installed first with ProtonPlus.

**Don't want the notifications?** `systemctl --user mask --now neferos-guida.path`

<details>
<summary><b>What changes in Steam</b></summary>

Proton and launch options live in two Steam files, `config/config.vdf` and `userdata/NUMBER/config/localconfig.vdf`. Only the lines of those games change, and a copy of how they were before the last time stays in `~/.local/share/neferos/steam`.

</details>

<details>
<summary><b>Where the advice comes from</b></summary>

Every day a GitHub action puts together open sources and publishes a single file, which the Gaming Center downloads when it needs it. There's no need to update NeferOS. The PC always downloads the whole file, so nobody gets to know which games you have.

| Source | What it gives | How often it changes |
|---|---|---|
| [ProtonDB](https://www.protondb.com) | Reports from people who play | About once a month |
| [AreWeAntiCheatYet](https://areweanticheatyet.com) | The state of anti-cheats | Every few days |
| Valve's [Proton](https://github.com/ValveSoftware/Proton/wiki/Changelog) | Games just fixed in Proton Experimental, and the options Proton still reads | Every few days |
| [umu-protonfixes](https://github.com/Open-Wine-Components/umu-protonfixes) | Games with a tailor-made fix in GE-Proton | Every few days |

When you open a game's card, the Gaming Center also asks ProtonDB for today's rating: at that moment, and only for that game, the site knows you're looking at it.

Reports from people who played with a crack, or with the anti-cheat turned off, are thrown away. Launch options come from a handwritten list, and are never copied from what strangers write.

To correct a piece of advice, or add a note to a game, there's [`guida/a-mano.json`](../../guida/a-mano.json).

</details>

## Mods and add-ons

They have their own section in the Gaming Center. Where your account is at risk, it says so.

- **World of Warcraft:** CurseForge, with its official program, or WowUp, which is open source. The *CurseForge* version of WowUp gets the same add-ons, the *Wago* version those from Wago, TukUI and GitHub. The first time they ask where the game is: with Battle.net installed from the Gaming Center it's `Games/battlenet/drive_c/Program Files (x86)/World of Warcraft`.
- **AION 2:** it's installed from Steam. The meter for your own damage is in the game, with `Ctrl + X`. External ones don't work here, because they read the network with a Windows driver.
- **Single-player games:** Amethyst does what Vortex does on Windows, with mods from Nexus Mods and Thunderstore for about a hundred games.

### Final Fantasy XIV with mods

XIVLauncher with Dalamud, TexTools and ReShade work together, without putting them in the same Lutris: each stands on its own, and they all work on the same game folder.

1. **XIVLauncher**, or its Steam version. Open it and let it download the game.
2. **TexTools**, installed by Lutris. The Gaming Center lets it find the game, the Dalamud settings and Penumbra's mod folder where it would look for them on Windows. If you already use Penumbra, before you begin open *Help* in TexTools and choose *Start Over*: the two together can clash.
3. **ReShade for FFXIV**, with the filters and presets from [GPosingway](https://github.com/gposingway/gposingway). In the game, `Shift + F2` opens it and `Shift + F3` turns the filters on and off. The three dots on its card turn it off completely, useful after a game update.

To measure damage and healing there's **IINACT**, in place of ACT. It's a plugin: the Gaming Center opens the page that explains how to add it from inside the game.

**What about GShade?** NeferOS doesn't install it. In 2023 its author put code in it that restarted the PC of people who updated it in a certain way. Of its 318 filters, 310 are also in GPosingway: presets made for GShade open here, and the ones already in the game folder are copied automatically.

> **Square Enix forbids all programs that aren't its own**, and can suspend the account of anyone who uses them. In World of Warcraft add-ons are allowed, but graphics filters are best left alone.

## Games and performance

The kernel, the drivers and most of the optimizations are Bazzite's, and they are already good. NeferOS adds this, without you having to do anything:

- **Automatic V-Cache.** On the 7900X3D, 7950X3D, 9900X3D and 9950X3D only half of the cores have the 3D V-Cache. Games from Steam, Heroic, Epic, Faugus, Lutris and XIVLauncher are kept on that half, while other programs stay free. On all other CPUs nothing happens.
- **Updates that wait.** Automatic ones start only if you aren't playing. If you open a game they stop, and later they pick up where they left off. If you never stop playing, after a week they start anyway, in the background. To do them right away: Portal, [*Updates*](#updates).
- **Shaders aren't rebuilt every time.** A game builds them the first time it needs them, and stutters while it does. The driver sets them aside for the next times, but on its own it stops at 1 GB or a little more: a big game fills that by itself, and starts over at every launch. Here it can keep up to 10 GB.
- **A download doesn't make the game stutter.** What you download first stays in memory and goes to disk later, all at once: at that moment whoever needs to read has to wait. Here it goes a little at a time. Measured while another program writes 5 GB: the waits you would notice are almost halved, and the 5 GB finish sooner.
- **ProtonDB's advice works.** Many people suggest `gamemoderun %command%`: Bazzite doesn't have GameMode, and there the game wouldn't start. Here it does.
- **The keys from Ctrl+F1 to Ctrl+F12 reach the game.** In World of Warcraft they change form and stance, but KDE kept some of them for itself. The same functions stay on the Windows key: `Windows + F9` shows the open windows, `Windows + D` the desktop.
- **Task manager with `Ctrl + Shift + Esc`**, even on top of a full-screen game. It opens Mission Center, if you've installed it from the Gaming Center: for every program it shows processor, memory, disk and graphics card, and it closes the frozen ones. If it isn't there, KDE's System Monitor opens, which in any case stays in its place with its own shortcut, `Windows + Esc`.
- **Fewer things running.** Virtual machines stay off until you turn them on, and new users don't find Steam and Bazzite's Portal already open.

### V-Cache in detail

To check that it works, with a Steam game open:

```bash
systemctl --user show 'app-steam-app*.scope' -p Id -p EffectiveCPUs
```

A game that uses many cores may do worse: measure with and without, and if needed use `ujust neferos-x3d exclude NUMBER`. The number is in the address of the game's Steam page.

For a game that doesn't go through those stores, put `neferos-game` in front of the command:

```bash
neferos-game command
```

## 4K and HDR screens

NeferOS is the same on SDR and HDR screens: wallpapers, icons and themes are in SDR, and Plasma adapts them to the screen.

- **Scaling:** Plasma chooses it according to the monitor. To change it: *System Settings → Display & Monitor → Display Configuration → Scale*. On a 27- or 32-inch 4K monitor 150% is usually right.
- **Turning on HDR:** on the same page, *Enable HDR*. It appears only if the monitor supports it. Right afterwards use *Calibrate HDR Brightness*, so the desktop doesn't stay too dark.
- **Games in HDR:** choose GE-Proton, write `PROTON_ENABLE_WAYLAND=1 %command%` in the Steam launch options and then turn on HDR in the game's settings. The other options you find around, like `PROTON_ENABLE_HDR=1` and `DXVK_HDR=1`, are no longer needed. If HDR doesn't appear in the game, do *Calibrate HDR Brightness* again and keep the normal brightness below the monitor's maximum: when they're equal, the game thinks the screen isn't HDR. If the game closes by itself, remove the option.

## Look

NeferOS has two themes: **Night**, midnight blue and gold, and **Day**, sand and gold. You change them from the NeferOS Portal, or in *System Settings → Quick Settings*. With **Automatic**, KDE goes from one to the other at sunrise and sunset.

![NeferOS Night: dark file manager and terminal on the Dune wallpaper at dusk](desktop-notte.jpg)

![NeferOS Day: the same windows, light, on the daytime Dune wallpaper](desktop-giorno.jpg)

If you'd rather have a look like the Mac's there's **WhiteSur**, the theme by [Vince Liuice](https://github.com/vinceliuice/WhiteSur-kde), light or dark. You choose it in the Portal, in *Appearance → Style*. Windows, menus, bar, terminal and icons all change: light blue folders, and programs in a rounded tile. The wallpaper stays the NeferOS one. Programs that are already open change completely when you reopen them. To go back, just choose **NeferOS** again.

![WhiteSur dark: gray file manager and terminal, with the red, yellow and green buttons](whitesur-notte.jpg)

![WhiteSur light: the same windows, in white](whitesur-giorno.jpg)

While the PC starts, the eclipse of the login screen lights up, and when the ring is closed you've arrived. If the disk is encrypted, you type the password inside it. When you shut down, the last thing to stay lit is the diamond.

![Three moments of the startup: only the diamond, half a ring, the whole eclipse](../avvio.jpg)

- **Window buttons:** a full diamond to close, a half one to minimize, an empty one to maximize. In WhiteSur they are red, yellow and green.
- **Icons:** folders, trash and system programs have ours, and with WhiteSur they have its own. Games and AI assistants always keep theirs, the official one. Those of the services in the Portal and the Gaming Center are downloaded by the PC the first time you see them, from their app's page or website.
- **Terminal:** it follows the style and the theme. The greeting with the logo can be hidden with `ujust toggle-user-motd`.
- **Battery:** on laptops the icon in the bar also shows the percentage. You can remove it from the Portal, under *System*.
- **After an update** changes to the look arrive by themselves at the first login, without touching what you've chosen in the Settings.

### Windows-like taskbar

On its own, NeferOS has a bar at the top and the dock at the bottom. If you come from Windows and want to feel at home right away, in *Portal → Appearance → Taskbar* choose **Like Windows**: a single bar at the bottom, with the menu on the left, your programs, and the time with the date. The window buttons move to the right and look the way you're used to: a dash, a square, and an X that turns red when you point at it. The WhiteSur style keeps its three circles. This PC and the Trash appear on the desktop.

![The desktop with the bar at the bottom: menu on the left, programs, time and date on the right. This PC and the Trash on the desktop](barra-windows.jpg)

The apps you have pinned are the same in both, and whatever you add to one bar is still there when you go back to it. Only the KDE version has this choice.

### Desktop icons

The desktop starts out empty. If you like it better the way it is on Windows, in *Portal → Appearance → Desktop icons* you choose what to keep there: This PC, your files, Documents, Downloads, Pictures, Music, Videos, Network, Trash, Gaming Center and Portal. One click adds them, another removes them. They open with a double click. On the KDE version you can move them wherever you like, and they stay there.

![The desktop with the icons on the left, and in front of it the This PC page of the Portal with disks and folders](questo-pc.jpg)

**This PC** shows all your disks, including the Windows one and the ones with your games. If a disk isn't open yet, just click on it.

## Language

The USB drive starts in Italian, and you switch to English from the first window. You then choose the system language on the first page of the installer.

The Portal, the Gaming Center, the game guide, notifications and commands speak Italian and English, and follow the system language. With the system in another language they are in English. The commands have an English name too: `neferos-look`, `neferos-startup` and `neferos-report`.

The spell checker is there in both languages.

You change the language in *System Settings → Language & Time → Region & Language*, and it applies from the next login. You can also get there from the Portal: *System → Language of menus and programs*. The words on the boot screen are in both languages, because at that point the PC doesn't know yet who is going to log in.

## Commands

You type them in the terminal, the icon with `>` in the dock. None of them is essential. For the full list, including Bazzite's: `ujust --choose`.

| Command | What it does |
|---|---|
| `ujust neferos-look` | Applies the theme again and puts back the NeferOS bar and dock (`day` for the light version, `night whitesur` or `day whitesur` for the other style) |
| `ujust neferos-virt on` | Turns on virtual machines, as Virtual Machine Manager also does (`off` to turn them off, `status` to check) |
| `ujust neferos-x3d status` | Shows whether games use the cores with the V-Cache (`auto` and `off` to change) |
| `ujust neferos-x3d exclude NUMBER` | Leaves all the cores to a Steam game (`include` to go back) |
| `ujust neferos-startup light` | Doesn't open Steam and Bazzite's Portal at every login (`full` to have them back) |
| `ujust neferos-report` | Shows a summary of the system, useful when you report a problem |
| `ujust check-anticheat` | Bazzite's check for games with Easy Anti-Cheat v2 |

## If something's wrong

- **A game doesn't start:** open its card in the [game guide](#game-guide). At the bottom, *If it doesn't start* lists what to try, in order.
- **A program won't install, and the Gaming Center says its maker has just changed version:** try again in a few days. It happens with programs that Flathub can only download from their maker's website, like TeamSpeak: until it catches up, it looks for a file that's no longer there.
- **Something broke after an update:** [go back to the previous version](install.md#going-back). Your files stay where they are.
- **When you turn on the PC everything stays black, or the drawing is ruined:** in the [list of systems](install.md#going-back) press `e`, add ` plymouth.enable=0` at the end of the line that starts with `linux` and press `F10`: the PC starts without the drawing. From the "What should I start?" menu, `Esc` takes you to the list. If that was it, turn it off for good with `sudo rpm-ostree kargs --append=plymouth.enable=0`.
- **The light goes round but the desktop doesn't arrive:** press `Esc`. System messages replace the drawing, and the last line says what it's waiting for.
- **Bar, dock or colors are wrong:** `ujust neferos-look` puts everything back in place.
- **The global menu doesn't appear in some apps:** it works with KDE and Qt apps, while many GTK and Electron apps don't support it.
- **The PC goes to sleep by itself, or you'd like it to:** in the Portal, under *System*, there's *If you step away*. When plugged in, NeferOS stays on, so a download gets to the end. The screen turns off all the same.
- **A Flatpak app looks different:** the ones made with recent GNOME libraries take NeferOS colors and buttons. The KDE ones take the colors but not the shape of the buttons.

With the Nvidia 620 driver, the one in the `neferos-nvidia` image in December 2026:

- **Black screen for about 3 seconds when the monitor or the PC wakes up:** a driver bug. The [fix](https://github.com/NVIDIA/open-gpu-kernel-modules/pull/1572) has been proposed to Nvidia and isn't included yet.
- **Screen that stays black on waking up, with an HDMI cable:** the PC is on, it's the driver that doesn't turn the screen back on. Unplug the cable and plug it in again. It happened with an RTX 4090, and [others have reported it to Nvidia](https://forums.developer.nvidia.com/t/391844).
- **Desktop frozen during a heavy game:** it can happen when the video memory fills up ([report](https://github.com/ublue-os/bazzite/issues/6398)). Lower the texture quality.
- **A one-second delay with two identical monitors:** add the boot option `nvidia_drm.fbdev=0`.

If these bugs bother you, `neferos-nvidia-legacy` has the 580 driver, which also supports RTX cards up to the 50 series and doesn't freeze in games. You switch with the same command as for [coming from Bazzite](install.md#from-bazzite-without-reinstalling).

### Reporting a problem

If the answer isn't here, open the Portal, go to *Help* and press *Report* next to *Report a problem*. The Portal copies the PC report and opens the form on GitHub: paste the report into the last box. You need a GitHub account, which is free, and what you write is public.

In the same place you'll find *Leave feedback*, to tell us how it went on your PC even if everything works, and *Suggest an idea*.

If the Portal doesn't open, the forms are [on GitHub](https://github.com/Neferion/neferos/issues/new/choose) and you get the report with `ujust neferos-report`. Don't write to Bazzite: they know nothing about what NeferOS changes.
