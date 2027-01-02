# What's new in NeferOS

[Italiano](../novita.md) · **English**

What changes from one version to the next. If you already have NeferOS everything arrives by itself, with the updates: you don't need to download the ISO again.

## 1.0 RC 2

*Coming on January 9, 2027*

The second candidate. If you chose the *Testing* channel you already have everything. Then comes RC 3, and after that 1.0: see [Future plans](plans.md).

### New

- **WhiteSur, the other look.** Grey or white windows, with round red, yellow and green buttons, and its own icons: light blue folders and programs in a rounded tile. You choose it in the Portal, and go back to NeferOS whenever you like. The theme is by [Vince Liuice](https://github.com/vinceliuice/WhiteSur-kde).
- **A Windows-like taskbar, if you want it.** The first time you log in, NeferOS asks whether you want its own bar, at the top and with the dock, or a single one at the bottom with the menu on the left. With that one the window buttons look like the ones in Windows too. Afterwards you change it in the Portal, under *Appearance*. Only in the KDE version. See [Windows-like taskbar](README.md#windows-like-taskbar).
- **It updates while you install it.** Before the installer there's an Internet page: with the cable you just go on, with Wi-Fi you choose the network and type the password. System and program updates arrive at the end of the installation, and the PC is ready from its very first start. If the network drops, or if you're in a hurry and skip them, it starts all the same. See [Installing on a PC](install.md#installing-on-a-pc).
- **Desktop icons, like on Windows.** This PC, your files, your folders, the trash, the Gaming Center: in the Portal, under *Appearance*, you choose which ones to keep. On KDE you can move them wherever you like. The desktop starts out empty. See [Desktop icons](README.md#desktop-icons).
- **This PC.** A page of the Portal with your disks, the space left and your folders.
- **Updates have their own page in the Portal.** You look for them, download them and apply them from there, with a ring that fills up. When the new version is ready it asks whether to restart, and if you're doing something else in the meantime you get a notification. There are also the channel, automatic updates and the way back to the previous version. See [Updates](README.md#updates).
- **The right edition for the graphics card.** If you install with the ISO for a different card you're no longer stuck with the wrong drivers: the right one arrives while installing, if there is Internet, or with the first update. If you have already installed, the Portal gets it for you.
- **Reporting a problem is easier.** From the Portal, under *Help*, you copy the PC report and open the form on GitHub. In the same way you can leave feedback or suggest an idea.
- **Laptops:** the battery icon also shows the percentage.

### Faster

- **Shaders aren't rebuilt at every launch.** The driver can set aside up to 10 GB of them instead of 1 or a little more: big games stop stuttering every time to rebuild them.
- **A download no longer makes the game stutter.** While something writes a lot to the disk, a game that is loading waits less: the waits you would notice are almost halved.
- **Steam finds the games on your other disks right away.** On KDE the disks arrived 5 seconds after the login screen, and now they are ready before it.

### Safer

- **NeferOS images are signed.** Anyone can check that an update really comes from us: [here's how](project.md#signing). Later on the PC will do it by itself.
- **The Wi-Fi password stays only where it's needed.** If you chose the network while installing, the installer also wrote it in its log files, which only an administrator can read. That no longer happens, and it disappears by itself from PCs that are already installed.
- **Stricter checks on what gets downloaded.** XLM, ReShade and the Final Fantasy XIV filters are exact versions, verified before they're used. GE-Proton arrives two days after its release: if a version has a problem, it's usually withdrawn before that.

### Fixed

- **"NeferOS is up to date" is now true.** The Portal said it even without a network, or after an update that stopped halfway. And sometimes *Check now* kept looking forever.
- **Two Steam accounts on the same PC:** *Put it back as it was* could give one account the other one's launch options.
- **Menu when you turn on the PC:** a data disk protected with BitLocker was enough to keep Windows from showing up in the menu by itself. Now only the Windows disk counts.
- If you changed the look of GTK apps or the window buttons by hand, an update no longer changes them.
- **GNOME:** changing theme from the Portal could freeze the desktop.
- *Clean desktop*, which removes the icons added by Steam, couldn't find the folder on systems that aren't in English.
- If the automatic update started while you were installing a program, the program could end up without the parts it needs to play videos. The Gaming Center now notices and puts them back.
- **GeForce NOW with Intel cards, and with older AMD ones:** the Gaming Center thought they weren't enough, and opened the browser instead of NVIDIA's app. Now the app starts, and you only go to the browser if you choose to.
- **Maximized windows reach the corners of the screen.** In Bazaar, the Portal and many other apps the corners stayed round, and the wallpaper showed through.

### Good to know

- The KDE version runs on two real PCs: a desktop with an RTX 4090 and a laptop with Intel graphics. Everything else is tested in virtual machines.

## 1.0 RC 1

*December 30, 2026*

The first version you can download from the website. "RC" means release candidate: it's almost 1.0, and it's there to find what doesn't work.

### New

- **NeferOS or Windows, when you turn on the PC.** If both are on the PC, a menu asks which one to start. From NeferOS you go to the other side with *Restart in Windows*.
- **In English too.** Installer, Portal, Gaming Center, game guide, notifications and commands follow the system language.
- **The stable channel updates itself** every Saturday, KDE and GNOME, and only with a version that has passed the tests.
- **New icons.** The system ones, the folders and the trash are modeled in 3D for NeferOS. Other people's programs keep their own, the official one.
- **In the Portal** the current choice is written next to every item.
- **In the Gaming Center** there are now mods, Copilot and more programs. The card of a Steam game also tells you how many hours you've spent on it and how much space it takes.

### Fixed

Found by installing it on a real PC, on December 29, and in the tests after that.

- The Italian keyboard couldn't be chosen, because the installer left the security labels of some files wrong. If you installed before, they get fixed by themselves.
- The PC went to sleep after a quarter of an hour even when plugged in, and stopped the downloads.
- On some PCs, choosing Windows from the startup menu could leave the screen black.
- An installation from the Gaming Center could stop, if the automatic update started in the meantime. Now it picks up by itself.
- The spell checker was only in English.
- On some networks the PC took the name decided by the router.

### Good to know

- Only the KDE version has run on a real PC, with an RTX 4090. The rest has been tested in virtual machines.
- The images are not signed yet.
- The problems we know about, and how to get around them, are in [If something's wrong](README.md#if-somethings-wrong).

## Test versions

*December 23 to 29, 2026*

How it was born, one day at a time.

- **December 23:** the first version, with the bar at the top and the dock.
- **December 24:** the Night and Day themes, the eclipse, games on the cores with the 3D V-Cache, updates that wait for whoever is playing. In the evening the Gaming Center arrives.
- **December 25:** the task manager with `Ctrl + Shift + Esc`, and NeferOS GNOME.
- **December 26:** the first ISOs and the game guide.
- **December 27:** the *Set up* button, the NeferOS Portal and the boot screen.
- **December 28:** installing next to Windows, even on the same disk, and the installer that tells you how long is left.
- **December 29:** NeferOS runs on a real PC for the first time.
