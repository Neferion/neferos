# NeferOS

[Italiano](README.md) · **English**

A Linux desktop inspired by gaming and simplicity, in midnight blue and gold. It's made for playing first of all: geeks, nerds and people who aren't good with computers sit down in front of the screen and just play. It's also fine for virtual machines and for everyday work.

![The NeferOS Night desktop with the Gaming Center open: bar at the top, dock at the bottom, Dune wallpaper](docs/en/desktop.jpg)

> **Version 1.0 RC 1.** "RC" means release candidate: it's almost 1.0, and it's there to find what doesn't work. **RC 2** arrives on **January 9, 2027**, and 1.0 is planned for February 27. NeferOS runs on two real PCs: since December 29, 2026 on a desktop with an RTX 4090 and Windows 11 on another disk, and since the 31st on a laptop with Intel graphics. On everything else it has only been tested in virtual machines, and the images are not signed yet. Back up your data before installing it.

**[neferos.org](https://neferos.org/en/)** · [Try it](#try-it) · [Guide](docs/en/README.md) · [What's new](docs/en/changelog.md) · [Future plans](#future-plans) · [GNOME version](docs/en/gnome.md) · [How it's made](docs/en/project.md)

NeferOS is based on [Bazzite](https://bazzite.gg): the kernel, the drivers and the updates come from there. It adds the rest alongside, without removing or changing Bazzite's apps.

## For playing

- **You know beforehand whether a game runs.** The *Game guide* knows about 35,000 of them and is updated every day: it says whether the game runs, with which Proton, and whether its anti-cheat blocks Linux. If you download one from Steam that wouldn't start, it tells you right away.
- **One button takes care of the settings.** When a game needs something you press *Set up*, and NeferOS chooses Proton and the launch options in Steam for you.
- **Stores and launchers in one window.** Steam is already there. Epic, GOG, Battle.net, EA, Ubisoft, mods, emulators, tools and cloud gaming are installed and launched from the *Gaming Center*. For every Steam game it also tells you how many hours you've played and how much space it takes.
- **Updates don't get in the way.** They start on their own, and if you're playing they wait.
- **The task manager opens with `Ctrl + Shift + Esc`**, as in Windows, even on top of a full-screen game.
- **On Ryzen X3D chips with two groups of cores**, games use the ones with the 3D V-Cache by themselves.

![Two notifications while Steam is downloading: The Elder Scrolls Online needs GE-Proton, and there is a Set up button; Apex Legends can't be played on Linux](docs/en/avvisi.jpg)

**What to expect.** We counted the 1,000 Steam games with the most reports on ProtonDB: in December 2026 more than 900 of them run, about 350 of those with a tweak or not always at the first attempt. What's left out are the games that shut the door on Linux with their anti-cheat, like Valorant, League of Legends, Call of Duty, Battlefield 6, Apex Legends and Rainbow Six Siege. It's the same on any Linux, and the guide tells you beforehand.

![The game guide: for every Steam game on the PC it says whether it runs, and at the top there is the Set up button](docs/en/guida-giochi.jpg)

## For everything else

![The first page of the NeferOS Portal: choice of theme, game stores and everyday programs](docs/en/portale.jpg)

- **A portal to get started:** the *NeferOS Portal* opens the first time you log in. Theme, programs, movies, devices, updates and help are all there, explained in simple words. Bazzite's own stays in the menu.
- **Look:** a bar at the top with a global menu, a dock and frameless windows, on KDE Plasma. From RC 2 on, if you come from Windows you can choose a single bar at the bottom. Two themes, *Night* and *Day*, which can take turns by themselves. Window buttons, wallpapers, boot screen, folders and system icons are original. Other people's programs keep their official icon.
- **Virtual machines:** QEMU/KVM and virt-manager are already installed, with a virtual TPM for Windows 11. They stay off until you open Virtual Machine Manager and say yes.
- **Next to Windows:** they can share the same PC, even the same disk. When you turn it on, a menu asks which of the two to start. [How to do it](docs/en/install.md#next-to-windows)
- **AI assistants:** Claude, ChatGPT, Gemini and Copilot, from the Gaming Center.
- **In English and Italian:** the Portal, the Gaming Center, the game guide and the commands follow the system language. The installer speaks both, too.
- **You can go back:** after an update, the previous version stays in the boot menu. If something goes wrong, you start again from that one.

## Try it

It works with AMD and Intel processors, and with AMD, Intel and Nvidia graphics cards from the GTX 900 series on.

| You want to | Start here |
|---|---|
| Download it | [neferos.org/en/download](https://neferos.org/en/download/) |
| Install it on a PC, from a USB drive | [Installing NeferOS](docs/en/install.md) |
| Look at it without touching your PC | [In a virtual machine](docs/en/virtual-machine.md) |
| Switch from Bazzite, without reinstalling | [From Bazzite](docs/en/install.md#from-bazzite-without-reinstalling) |

After installing, there are the [first steps](docs/en/README.md#first-steps), with a table for people coming from Windows.

The desktop is KDE Plasma. There is also a version with **GNOME**, separate and younger: [here's what changes](docs/en/gnome.md).

## What's missing

- Testing on other real PCs: with an AMD graphics card, and with the GNOME desktop
- Checking the signature of updates, on the PC
- Languages other than Italian and English
- The setup for giving a whole GPU to a virtual machine

## Future plans

| When | What |
|---|---|
| **January 9, 2027** | **1.0 RC 2:** a look that resembles the Mac, a Windows-like taskbar, and an installer that updates the PC while it works |
| **February 6, 2027** | **1.0 RC 3:** fixes only |
| **February 6, 2027**, beta | **NeferOS for work and coding:** an edition without games |
| **February 27, 2027** | **1.0**, the first complete version |
| **March 2027**, beta | **NeferOS with XFCE:** a light edition, for PCs that are a few years old |

If doing things well takes longer, a date moves. The details, and what comes further on, are on the [plans page](docs/en/plans.md).

## Credits and licenses

- [Bazzite](https://github.com/ublue-os/bazzite) and [image-template](https://github.com/ublue-os/image-template) by Universal Blue, Apache-2.0
- Shapes of windows, menus and panels, small icons and cursors, and all the icons of the WhiteSur style: [WhiteSur](https://github.com/vinceliuice/WhiteSur-kde) by Vince Liuice, GPL-3.0. The Night and Day themes are a modified version of it, and the WhiteSur style adapts it to our bar, under the [same license](build_files/aspetto/LICENSE): `build_files/aspetto/tema.py` creates them. On GNOME its colors come from [WhiteSur-gtk-theme](https://github.com/vinceliuice/WhiteSur-gtk-theme), MIT
- GNOME version: the colors come from the style sheets of [GNOME Shell](https://gitlab.gnome.org/GNOME/gnome-shell) and [Dash to Dock](https://github.com/micheleg/dash-to-dock), GPL-2.0-or-later, of [Blur my Shell](https://github.com/aunetx/blur-my-shell), GPL-3.0, and of [adw-gtk3](https://github.com/lassekongo83/adw-gtk3), LGPL-2.1. `gnome/build_files/tema.py`, GPL-3.0-or-later, rewrites them
- [Inter](https://github.com/rsms/inter) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) typefaces, OFL-1.1. The website also uses [Geologica](https://github.com/googlefonts/geologica), under the same license
- Game guide: it contains information from [ProtonDB](https://www.protondb.com), made available under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) license. Anti-cheat data from [AreWeAntiCheatYet](https://areweanticheatyet.com), MIT, and fixes from [umu-protonfixes](https://github.com/Open-Wine-Components/umu-protonfixes), BSD-2-Clause. The file published in the `guida` branch has the same license as ProtonDB's data
- NeferOS wallpapers and icons by Neferion & Claude AI, CC BY-SA 4.0. The code that draws the wallpapers and the boot screen is in `sfondi/`, the 3D models of the icons in `icone/`

Unless otherwise stated, the files in this repository are distributed under the [Apache-2.0](LICENSE) license. The programs included in the images keep their own licenses: [where their source code is](docs/en/project.md#source-code).

NeferOS is an independent project. It is not affiliated with or endorsed by Bazzite, Universal Blue, Fedora or Apple. The trademarks mentioned belong to their respective owners.

Made by Neferion (Massimiliano) & Claude AI
I really want to give a huge and special thanks and many hugs to https://github.com/Delfioh/ Delfioh that is and will always be my ispirer in everything, who has always been my inspiration for everything, without him this project, like many others past, present, and future, would never have existed.

Thanks Andre ❤️! 
