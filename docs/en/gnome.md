# NeferOS GNOME

[Italiano](../gnome.md) · **English**

The same NeferOS with the GNOME desktop in place of KDE Plasma. The two versions are separate in everything: images, building, settings and updates. What they share are the parts that have nothing to do with a desktop: NeferOS Portal, Gaming Center, game guide, virtual machines, icons, wallpapers and boot screen. For those, the [general guide](README.md) applies. What arrives with RC 2, on January 9, 2027, is already here too.

![The NeferOS GNOME desktop, Night version: Files, terminal with the logo, bar at the top and dock on the Dune wallpaper](gnome.jpg)

> It's younger than the KDE version, and it hasn't been tried on a real PC yet. Use it in a virtual machine, or on a disk you can erase.

## Which image to choose

| Image | Graphics card |
|---|---|
| `neferos-gnome` | AMD, Intel and virtual machines |
| `neferos-gnome-nvidia` | Nvidia GTX 16xx and RTX |
| `neferos-gnome-nvidia-legacy` | Nvidia GTX 900 and GTX 10xx |

In a virtual machine always use the first one, even if the PC that hosts it has an Nvidia card: without its card, the Nvidia driver closes the session.

## Trying it

You install it with its [ISO](install.md), on a new disk or in a new [virtual machine](virtual-machine.md). The look is ready at the first login.

**Don't move to GNOME from a KDE installation**, not even from NeferOS KDE: the settings of the two desktops get mixed up in your home folder, and Bazzite advises against it.

### From Bazzite GNOME

If you already have Bazzite with the **GNOME** desktop, you can move without reinstalling. These commands pin Bazzite, so it stays in the boot menu, then move to NeferOS and restart. Take the name of the image from the table above.

```bash
sudo ostree admin pin booted
sudo bootc switch ghcr.io/neferion/neferos-gnome:latest
systemctl reboot
```

## Look

- **Bar:** the logo opens the system menu. Next to it is the name of the app you're using: a click opens its actions, like *New Window* and *Quit*. Date, time and notifications are at the far right.
- **Dock:** at the bottom, it hides when a window needs the space. The [Windows-like taskbar](README.md#windows-like-taskbar) is only in the KDE version. A gold diamond marks the open apps. The last icon on the right opens the grid with all the apps.
- **Night and Day:** you change them from the quick settings, at the top right, with **Dark Style**. Bar, menus, apps, terminal, icons and wallpaper change together.
- **WhiteSur:** it's the other style, with the colors, buttons and icons of the themes by [Vince Liuice](https://github.com/vinceliuice/WhiteSur-gtk-theme) that look like the Mac, light or dark. You choose it in the Portal, in *Appearance → Style*, and you go back the same way. Open apps take it when you reopen them.
- **Accent color:** in *Settings → Appearance* yellow is the gold of NeferOS. With another color, GNOME's own is used. WhiteSur starts with blue.
- **Desktop icons:** GNOME has none. The ones you choose in the Portal, in *Appearance*, are drawn by the NeferOS extension: double-click to open them, right-click to remove them. They stay in a column on the left, and can't be moved. Files you put in the Desktop folder still show only in the file manager.
- **Overview:** the Windows key, or *Activities* in the logo menu. To search, just press it and type.
- **Language:** *Settings → System → Region & Language*. NeferOS follows it in Italian and in English.

To put everything back as it was at the beginning: `ujust neferos-look initial`.

## Commands

They are the same as in the [general guide](README.md#commands). Only this changes:

| Command | What it does |
|---|---|
| `ujust neferos-look night` | Switches to the dark version (`day` for the light one, `night whitesur` or `day whitesur` for the other style, `initial` to bring back the original bar, dock, colors and wallpaper) |

**Windows shortcuts:** `Windows + E` opens files, `Windows + I` the settings and `Windows + Shift + S` captures a part of the screen. To close a frozen game there's *Force Quit App*, in the logo menu.

**Task manager:** `Ctrl + Shift + Esc` opens Mission Center, and it's a Bazzite shortcut. If nothing happens, Mission Center isn't installed: open **Task Manager** from the app grid and it installs itself.

## What changes compared to Bazzite GNOME

Bazzite's apps, extensions and shortcuts all stay, and the build stops if one is missing. Out of the box only this changes:

- Two more extensions are turned on: ours, `NeferOS`, and Dash to Dock.
- Three shortcuts that GNOME leaves free open files, settings and screenshots, as in Windows.
- **Hot Edge** is installed but off: it opens the overview when you touch the bottom edge, right where the dock is. You can turn it back on from Extension Manager.
- Steam and Bazzite's Portal no longer open by themselves for users created on NeferOS. If yours was created with Bazzite, turn them off with `ujust neferos-startup light` and bring them back with `ujust neferos-startup full`.
- If you had already changed extensions or dock icons before moving to NeferOS, at the first login ours are added to yours. It happens only once: after that it's up to you.
- Logging in takes you to the desktop and not to the overview.
- When plugged in, the PC stays on even if you step away, and the screen turns off all the same. Bazzite GNOME puts it to sleep after a quarter of an hour. You change this in the NeferOS Portal, under *System*.

## Known limits

- **4K screens scaled to 125% or 150%:** some games may see the wrong resolution. It's a GNOME issue. If it happens, set 100% or 200% in *Settings → Displays* before playing.
- **Global menu:** GNOME doesn't have one. In its place there's the name of the app with its actions.
- **System Updater**, from Bazzite, is an app made for KDE and keeps its own colors.

<!-- se: github -->
## How it's built

Everything that belongs only to this version is in the `gnome/` folder, and the build is in `.github/workflows/build-gnome.yml`. The colors aren't written by hand: `gnome/build_files/tema.py` reads the GNOME style sheets inside the image and rewrites them in blue and gold, so a GNOME update doesn't leave them behind.

At the end GNOME Shell really starts on a pretend screen, with all the extensions, by night and by day. If the bar, the dock, the colors or the extensions aren't in place, the image isn't published.
