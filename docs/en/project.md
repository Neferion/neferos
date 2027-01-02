# How NeferOS is made

[Italiano](../progetto.md) · **English**

For people who want to look inside, test it in depth or make their own version. To use it there's the [guide](README.md).

The project was born in Italian, so the names of files, workflows and options are in Italian. Here you'll find what they do.

- [Images and channels](#images-and-channels)
- [What's in the folders](#whats-in-the-folders)
- [The ISOs](#the-isos)
- [Making your own version](#making-your-own-version)
- [Signing](#signing)
- [Source code](#source-code)
- [What to check](#what-to-check)
- [Before 1.0](#before-10)

## Images and channels

NeferOS is a [bootc](https://bootc-dev.github.io/bootc/) image built on top of Bazzite's. GitHub Actions builds the images at every change and twice a week, to follow Bazzite's updates. The build stops if the kernel changes, if a Bazzite app is removed or altered, if a piece of the theme is missing, if a typeface isn't the expected one or if one of our windows doesn't open.

| Channel | Who updates it | Who it's for |
|---|---|---|
| `latest`, the stable one | Every Saturday, by itself, if the tests pass | Everyone |
| `testing`, the test one | Every build, by itself | People who want new things first |
| A date, for example `20261226` | Nobody: it stays as it is | People who want to stop at a version |

**How the stable channel is updated.** On Saturdays *Aggiorna lo stabile* ("Update the stable channel") takes the most recent version that has been in `testing` for at least two days, puts it on a virtual disk, turns it on, logs in and opens all our programs. If it finds nothing wrong it copies it to `latest`, without rebuilding it: PCs get exactly the one that was tested. If it does find something, `latest` stays as it is and an issue is opened. What a virtual PC can't tell is how things go with a real graphics card: that's what people on `testing` are for.

- **To stop it:** in the Actions tab, *Aggiorna lo stabile*, the three dots at the top right, *Disable workflow*.
- **Not to wait for Saturday:** start *Aggiorna lo stabile* by hand, with `testing` as the version. It runs the same tests.
- **To choose a specific build:** its page in the Actions tab has at the bottom the `sudo bootc switch` command to try it on your PC. If it goes well, *Promuovi a latest* ("Promote to latest") takes it to the stable channel, with the digest shown by `sudo bootc status`.

## What's in the folders

| Path | Content |
|---|---|
| `Containerfile` | Where the build starts |
| `build_files/` | Scripts that run during the build |
| `build_files/native.py` | Checks that Bazzite's apps stay as they were, and lists the few exceptions |
| `build_files/40-avvio.sh` | Installs the boot screen. Bazzite's boot file, the initramfs, stays as it is: our piece is added at the end |
| `build_files/aspetto/programmi.py` | Gives every program its icon: the official one to other people's programs, ours to system programs, folders and trash |
| `build_files/aspetto/tema.py` | Creates the Night and Day themes, and the light and dark WhiteSur style: colors, contrast, window buttons |
| `system_files/` | Files copied into the system: theme, commands, settings |
| `system_files/usr/share/neferos/versione` | The version number. It's changed only here, at the top of the README and in [what's new](changelog.md) |
| `system_files/usr/share/neferos/gaming-center/` | The Gaming Center: catalog, window and engine |
| `system_files/usr/share/neferos/portale/` | The NeferOS Portal: texts in `voci.py`, Bazzite's commands in `bazzite.py`, the Updates page in `aggiorna.py`, the desktop icons in `scrivania.py`, the disks of This PC in `computer.py`, differences between KDE and GNOME in `pc.py` |
| `inglese.json`, next to Portal, Gaming Center and installer | The English sentences. In the code they are in Italian, inside `dico()`; if one is missing its translation, the build stops |
| `system_files/usr/libexec/neferos-accensione` | The menu that asks for NeferOS or Windows when you turn on the PC. It's added to Bazzite's, which stays as it is: if ours can't start NeferOS, the PC starts again by itself with that one |
| `system_files/usr/libexec/neferos-windows` | *Restart in Windows*: it asks the motherboard, without going through the boot menu |
| `gnome/` | Everything that belongs only to the [GNOME version](gnome.md#how-its-built) |
| `guida/` | The game guide: the program that builds it and the handwritten notes |
| `icone/` | The icons: 3D models written in Python, to be photographed with Blender (`fai.py`), and the finished pictures |
| `iso/` | The parts of the ISO |
| `giro/` | Turns on an image in a virtual PC, opens all our programs, photographs them and reports what complained. You start it from GitHub, *Giro nel sistema* ("Tour of the system"). With the *foto* option it takes the pictures for these pages instead, in Italian or English. With *temi* it changes theme in every order, with *aggiornamento* it starts from the stable version and updates it, with *prova* it runs a single test among those in `giro/prove/` |
| `sfondi/` | Code that draws the wallpapers, the boot screen and the startup menu |
| `sito/` | The website, neferos.org. `costruisci.py` builds it: the front page is `casa.html`, the download one `scarica.html`, the guide, [what's new](changelog.md) and the [future plans](plans.md) come from these same pages through `guida.py` |
| `strumenti/logo-terminale.py` | Draws the terminal logo |
| `strumenti/cerca-mela.py` | Checks that the Apple logo isn't in the icons |
| `strumenti/foto-guida.py` | Crops the pictures from the tour and puts them in these pages |
| `strumenti/anteprime-temi.py` | Makes the previews of the themes, for the Portal and for Settings, from the pictures of the tour |
| `strumenti/documenti.py` | Checks these pages: links and pictures that exist, same sections and same commands in both languages |
| `docs/`, `docs/en/` | These pages and their pictures, in Italian and English. They can be read on the website too: the hidden comments, like `<!-- passo -->`, tell it how to show them, and are explained in `sito/guida.py` |
| `.github/workflows/build.yml` | List of the KDE images and publication in `testing` |
| `.github/workflows/build-gnome.yml` | The same for GNOME |
| `.github/workflows/stabile.yml` | Every Saturday it tests a version from `testing` and takes it to `latest` |
| `.github/workflows/promuovi.yml` | The same step, by hand |
| `.github/actions/giro/` | The steps of the tour, used by *Giro nel sistema* and *Aggiorna lo stabile* |
| `.github/workflows/guida.yml` | Rebuilds the game guide every day and publishes it in the `guida` branch |
| `.github/workflows/sito.yml` | Builds the website and publishes it: when it changes, and every day after the game guide |
| `.github/workflows/iso.yml` | Builds and tests the ISOs |
| `.github/workflows/iso-online.yml` | Takes the tested ISOs to their permanent place, then rebuilds the website |
| `.github/ISSUE_TEMPLATE/` | The forms for writing to us on GitHub: a problem, a test on another PC, an idea. In Italian and English |
| `neferos.env` | Project settings |

The programs in the Gaming Center are listed in `catalogo.py`, one per line. At every build a check warns if one has disappeared from its store.

## The ISOs

The workflow downloads a fixed version of Bazzite's installer, `iso/adatta.py` puts names, colors and texts in Italian and English into it, then `iso/prova.py` uses it as a person would: it looks at the screen, clicks and types. If Bazzite changes one of the parts to adapt, the build stops instead of making half an ISO.

The NeferOS images aren't touched: the ISO takes the ones already published, and the installed PC keeps following the channel chosen when it was built. If the ISO is for another graphics card, `neferos-edizione` makes it follow the right edition.

Before the installer there's the Internet page, `neferos-internet`, which talks to NetworkManager. When the installation is over, `neferos-aggiorna` puts today's version next to the one from the ISO, with the same command Fedora's installer would use, and then updates the programs. Until the new one is complete, the other isn't touched: if the network drops, the PC starts with it. With the *internet* option the test says no to the updates, skips them, makes the network disappear halfway or installs with Wi-Fi only. Wrong passwords, hidden networks and those that let you in from a web page are tested by `giro/prove/internet.py`. The router is a pretend one, made with the radios the kernel can simulate: `giro/rete-finta.sh`.

At the bottom of the installer window there's a panel of ours, with the status and the console. `neferos-installazione` fills it, reading the system journal and watching the data arrive on the disk: it doesn't touch anything, and if it stops, the installation goes on all the same. To see whether it explains a problem well, the workflow can also try a finished ISO with a damaged USB drive, a disk that breaks or one that's too small.

When an ISO for the stable channel passes its test, *Metti online le ISO* ("Put the ISOs online") copies it to its permanent place, `iso.neferos.org`, a Cloudflare R2 store. Then it rebuilds the website, which from that moment downloads the new one, and removes the old one. `iso/online.sh` does the work, with the keys kept in the repository's secrets: `R2_ENDPOINT`, `R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY`. If they are missing, the ISO stays on GitHub for 90 days and the website links to it there.

With the *lingua* option the test runs in English: it presses **English** in the first window and goes on like that up to the installed desktop.

With the *accanto* option the test installs NeferOS on the same disk as Windows, even when protected with BitLocker. Then it compares the Windows partitions byte for byte and checks that it opens again. Windows is a pretend one: the partitions are its own, but what starts is a program that writes its name.

## Making your own version

Copy the repository, write your GitHub user name in lowercase in `neferos.env` and start **Costruisci NeferOS** ("Build NeferOS") from the Actions tab.

## Signing

NeferOS images have been signed since January 2, 2027, and the public key is [cosign.pub](../../cosign.pub). To check one, from the project folder:

```bash
cosign verify --new-bundle-format=false --key cosign.pub ghcr.io/neferion/neferos:testing
```

The build stops if the Bazzite base doesn't carry Universal Blue's signature, and only images with ours get into the stable channel and the ISOs. For now PCs don't require it: they'll start when the stable channel has only signed images too.

To make your own version you need a key of your own:

1. Install [cosign](https://github.com/sigstore/cosign), which NeferOS already includes, and run `COSIGN_PASSWORD="" cosign generate-key-pair` in a folder outside the project.
2. Copy the content of `cosign.key` into *Settings → Secrets and variables → Actions*, with the name `SIGNING_SECRET`.
3. Put your `cosign.pub` in the repository, in place of ours. `cosign.key` must **never** be uploaded: keep a copy somewhere safe.

## Source code

What was written for NeferOS is in this repository. The other programs are packaged by others, and their source code, including what is under the GPL, is available from them:

| Who | What | Source code |
|---|---|---|
| Fedora | More than 9 packages out of 10 | [koji](https://koji.fedoraproject.org/koji/) and [src.fedoraproject.org](https://src.fedoraproject.org) |
| Terra | Mesa, gamescope, Bazzite's Portal | [terrapkg/packages](https://github.com/terrapkg/packages) |
| negativo17 | Codecs and graphics drivers | [negativo17.org](https://negativo17.org/repos/), in the `SRPMS` folders |
| Open Gaming Collective | The kernel | [OpenGamingCollective/linux](https://github.com/OpenGamingCollective/linux) |
| Universal Blue | Bazzite, its tools and the drivers added to the kernel | [bazzite](https://github.com/ublue-os/bazzite), [packages](https://github.com/ublue-os/packages), [akmods](https://github.com/ublue-os/akmods) and [Copr](https://copr.fedorainfracloud.org/coprs/ublue-os/bazzite/) |

For a single package there's `rpm -qi NAME`: *Vendor* says who packages it, *Source RPM* what its source package is called.

## What to check

When you try a new version:

- [ ] Bar at the top, dock and global menu
- [ ] Night, Day and Automatic themes, also in Disks, Bazaar and a Flatpak app
- [ ] Window buttons on the left: close, minimize, maximize
- [ ] Icons: folders, trash and system programs are ours, and a freshly installed program shows its own
- [ ] Turning on and off: the eclipse is visible, and there are no jumps between the closed ring and the login screen
- [ ] A new user finds bar and dock ready, and the NeferOS Portal opens by itself the first time and never again
- [ ] Portal: it changes the theme, installs a program, turns on and off a switch that asks for the password
- [ ] With Windows on the same PC, the startup menu opens both, and from the Portal you can change which one starts by default
- [ ] *Restart in Windows* opens it without BitLocker asking for the key, and the next time it's back to normal. The time is right in both
- [ ] Gaming Center: it installs, launches and uninstalls a program
- [ ] With the system in English, the Portal, the Gaming Center, the guide and the commands are in English
- [ ] Game guide: *Set up* on a game that needs it, for example The Elder Scrolls Online. Steam closes and opens again, and the game's properties, under Compatibility, show *GE-Proton (always the latest)*
- [ ] `Ctrl + Shift + Esc` opens the task manager, even on top of a full-screen game
- [ ] Text is sharp and has no colored edges
- [ ] Suspend and resume
- [ ] With a game open, `systemctl status uupd.service` doesn't show an update in progress
- [ ] HDR on and off: the desktop is easy to read in both cases
- [ ] Claude and ChatGPT install, open and, after signing in from the browser, come back to their window by themselves

Only on a real PC:

- [ ] Graphics driver, `ujust check-anticheat`, a game with automatic V-Cache and then with `ujust neferos-x3d off`
- [ ] GeForce NOW opens, Shadow PC shows the video, Battle.net installs from Lutris, the controller works in Xbox Cloud Gaming
- [ ] Final Fantasy XIV with XIVLauncher, TexTools and ReShade
- [ ] A Windows 11 virtual machine and a Linux one
- [ ] With an encrypted disk, you type the password inside the eclipse

## Before 1.0

- [x] Try it on a real PC: since December 29, 2026, with an RTX 4090 and next to Windows 11
- [x] Say where to find the [source code](#source-code)
- [ ] Use it every day for a couple of weeks, with its automatic updates
- [ ] Try it on other real PCs, with AMD cards, and with GNOME
- [ ] [Sign the images](#signing)
- [x] Bring everything to `latest`, GNOME too, and update it regularly: otherwise people who use it are left without security fixes
- [x] A permanent place for the ISOs: `iso.neferos.org`
- [x] The name: as of December 30, 2026 no other operating system turns out to be called NeferOS. On TMview the only identical trademark is from New Zealand, for cosmetics, and has expired. There is also a business service named Neferos, which has nothing to do with operating systems
- [ ] Fedora's trademarks: the logos are already the generic ones, `fedora-release` still has to be replaced, as the [Remix rules](https://fedoraproject.org/wiki/Remix) ask
- [ ] The Bazzite name, still visible in its programs, in the motherboard's boot entry and in `os-release`, where its tools need it
