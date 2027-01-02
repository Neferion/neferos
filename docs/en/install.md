# Installing NeferOS

[Italiano](../iso.md) · **English**

You start the PC from a USB drive, look at NeferOS without touching anything and then, if you like, install it. The installer is Bazzite's, with NeferOS in place of Bazzite. From RC 2 on, if there is Internet, it updates itself while you install it.

![The first page of the installer, in midnight blue and gold, with the choice of language](installatore.jpg)

> NeferOS is at 1.0 RC 1, and RC 2 arrives on January 9, 2027. This guide already covers it: the only thing missing in today's ISO is the Internet page, which comes before the installer. With either one, copy your data somewhere else before installing. If you only want to look at it, you can do that in a [virtual machine](virtual-machine.md).

<!-- se: github -->
On the website this guide follows you step by step, and shows only what concerns your PC: **[neferos.org/en/guide](https://neferos.org/en/guide/)**

<!-- se: github -->
1. [Which one to choose](#which-one-to-choose)
2. [Downloading the ISO](#downloading-the-iso)
3. [Preparing the USB drive](#preparing-the-usb-drive)
4. [Preparing Windows, if it stays](#preparing-windows-if-it-stays)
5. [Installing on a PC](#installing-on-a-pc)
6. [The blue screen](#the-blue-screen)
7. [First steps](README.md#first-steps)

<!-- se: github -->
If you need it: [Next to Windows](#next-to-windows) · [Secure Boot and startup](#secure-boot-and-startup) · [From Bazzite, without reinstalling](#from-bazzite-without-reinstalling) · [Going back](#going-back)

<!-- passo -->
## Which one to choose

<!-- qui: scelta -->

<!-- se: github -->
| Graphics card | KDE desktop | GNOME desktop |
|---|---|---|
| Nvidia GTX 16xx and RTX | `neferos-nvidia` | `neferos-gnome-nvidia` |
| Nvidia GTX 900 and GTX 10xx | `neferos-nvidia-legacy` | `neferos-gnome-nvidia-legacy` |
| AMD, Intel and virtual machines | `neferos` | `neferos-gnome` |

Don't know which desktop to pick? **KDE**: it's the one NeferOS was born on, and the most tested. [GNOME](gnome.md) has only just arrived.

Don't know which graphics card you have? In Windows press `Ctrl + Shift + Esc`, open *Performance* and then *GPU*: the name is at the top right.

If the PC's graphics card isn't the right one for the ISO, a warning appears before you install. You can also go on: the right edition arrives while installing, if there is Internet, or with the first update. AMD and Intel processors use the same image.

<!-- passo -->
## Downloading the ISO

<!-- qui: scarica -->

<!-- se: github -->
You download it from the website, without an account: **[neferos.org/en/download](https://neferos.org/en/download/)**. Choose your graphics card and desktop, and press *Download the ISO*. It weighs 7 to 9 GB.

<!-- se: github -->
There you also find the day it was made and the SHA-256 fingerprint. To check that the file arrived in one piece, in PowerShell type `Get-FileHash` and the name of the file.

Whatever came out after that day arrives while you install, if there is Internet, or with the first update.

<!-- se: github -->
Every ISO is really tested before it gets to the website: in a virtual PC with Secure Boot on it is installed, restarts and gets to the desktop.

<!-- passo -->
## Preparing the USB drive

It has to be at least 16 GB, and everything on it is erased. You write it with Fedora Media Writer. From Windows, in a terminal:

```
winget install Fedora.FedoraMediaWriter
```

From NeferOS you find it in **Bazaar**. From another Linux with Flatpak:

```
flatpak install flathub org.fedoraproject.MediaWriter
```

Open it, choose *Select .iso file*, then the ISO and the USB drive. Internal disks aren't listed, but external USB ones are: if you have one connected, unplug it first.

<!-- passo -->
## Preparing Windows, if it stays

NeferOS and Windows can share the same PC. **Two disks are better:** each has its own startup, and if one day you remove one the other still starts. A single disk, split in two, is fine too.

<!-- qui: windows -->

<!-- se: windows -->
The commands go in a terminal started as administrator.

<!-- se: windows -->
1. **Copy the data you care about** to another disk.
2. **Save the BitLocker recovery key.** Windows 11 may have encrypted the disk on its own, even if you didn't ask: `manage-bde -status` tells you. The key is usually in your Microsoft account, at [aka.ms/myrecoverykey](https://aka.ms/myrecoverykey). If the PC belongs to your company, whoever manages it has the key. BitLocker can stay on.
3. **Turn off fast startup** with `powercfg /h off`. If it stays on Windows never shuts down completely, and its disks may not open from NeferOS.
4. **With two disks, look at which one Windows starts from.** <!-- se: due dischi --> Sometimes its startup files are on a different disk from C:, and if you erase that one Windows won't start any more. In PowerShell:
   ```
   Get-Disk | Format-Table Number, FriendlyName, Size, IsBoot, IsSystem
   ```
   The disk for NeferOS must have `False` in both of the last two columns. If there is `True` under `IsSystem`, Windows starts from there: before installing, that has to be moved to the Windows disk.
5. **With a single disk, make room:** <!-- se: un disco --> open `diskmgmt.msc`, right-click on C:, *Shrink Volume*. You need at least 64 GB, that is 65536 MB, but with games give it plenty. Leave the space you free up empty, *Unallocated*.

<!-- passo -->
## Installing on a PC

<!-- qui: telefono -->

> *Use entire disk* erases **everything** on the disk you choose. Make a copy of your data first. If there is Windows on the PC and you want to keep it, [prepare it](#preparing-windows-if-it-stays) first.

You need at least 64 GB, and many more for playing. If there isn't enough space the installer says so right away, before erasing anything.

1. Start the PC from the USB drive. The key for choosing where to start from depends on the motherboard: usually it's F8, F11 or F12.
2. Choose **Avvia NeferOS / Start NeferOS**. If the screen stays black, try again with **Avvia con la grafica di base / Start with basic graphics**.
3. In the welcome window press **English**: the desktop restarts in a few seconds, and the keyboard changes too. Then press **Install NeferOS**.
4. **Internet**, from RC 2 on: with the cable plugged in, press *Continue*. Without a cable, choose your Wi-Fi network and type the password: it stays saved on the PC, for every user. That way the updates arrive while it installs, and the PC is ready from its very first start. You can also go on without Internet. If the laptop is running on battery it tells you here: plug in the charger.
5. **Welcome:** choose the language and the keyboard.
6. **Date and time:** with the network connected the right time zone is found automatically. If not, you choose it from the list.
7. **Installation method:** if the PC has more than one disk, the installer doesn't choose any. Press *Change destination* and tick **only** the one for NeferOS: you'll recognize it by its name, its size and the system already installed on it, which is written next to it. Then:
   - **If Windows is on another disk** <!-- se: due dischi --> choose *Use entire disk*. The Windows one can stay connected: the installer doesn't touch it, and if it sees it, it makes the two agree on the time.
   - **If Windows is there, and stays,** <!-- se: un disco --> the installer sees it and already suggests *Share disk with other operating systems*. Leave it like that: *Use entire disk* would erase Windows too.
   - **If there is no Windows, or you're erasing it,** <!-- se: senza windows --> choose *Use entire disk*.
8. **Storage configuration:** *Encrypt my data* asks for a password every time you turn on the PC, inside the eclipse. The first start asks for it twice, because the PC sets itself up and restarts on its own. It's optional, and if you forget it the data is lost.
9. **Create Account:** user name and password.
10. **Review and install:** check the disk again, then press the button at the bottom, **Erase data and install** or **Install**. At the bottom of the window you see what it's doing, how long is left and the console with everything that happens. It can take more than half an hour: it does everything by itself. From RC 2 on the updates come last: if you're in a hurry press *Skip updates*, and it gets them later.
11. When it's done press **Reboot**, and remove the USB drive when the screen goes dark.

![The Internet page: the list of Wi-Fi networks, and at the bottom the button to continue without](internet.jpg)

![The installer while it copies NeferOS: the percentage, the time left and the console](installazione.jpg)

**If it stops**, the same panel says what happened and what to do. *Copy all* copies the console, to paste when you ask for help.

<!-- passo -->
## The blue screen

At the first restart a blue screen appears, and **it's normal**: the PC is asking whether you trust Bazzite's key, which is needed to start with Secure Boot. It happens only once.

1. With the down arrow choose **Enroll MOK** and press Enter.
2. Choose **Continue**, then **Yes**.
3. Type the password `universalblue` and press Enter. Nothing shows while you type: that's how it should be.
4. Choose **Reboot**.

If you press *Continue boot* by mistake and then NeferOS doesn't start, turn off Secure Boot in the UEFI settings, start NeferOS and run `ujust enroll-secure-boot-key`. When you restart you'll find the blue screen again: follow the right steps, then turn Secure Boot back on.

<!-- se: github -->
Now NeferOS is yours. The seventh step is to start using it: the [first steps](README.md#first-steps).

<!-- passo: README.md#first-steps -->

## Next to Windows

How to put them on the same PC is in the steps above: first you [prepare Windows](#preparing-windows-if-it-stays), then you [install](#installing-on-a-pc). Here is how they live together.

When you turn on the PC a menu asks what to start: choose with the arrows and press Enter. If you don't touch anything for 10 seconds, NeferOS starts.

![The menu when you turn on the PC: NeferOS, Windows, and the item for earlier versions and the BIOS](accensione.jpg)

It appears by itself if Windows is on the PC and its disk isn't encrypted with BitLocker. From the Portal, under *System*, you turn it on and off, and choose how long it waits and who starts by default: NeferOS, Windows or whichever you used last. If you've just connected a disk with Windows and it isn't in the menu, there's a button that looks for it, again in the Portal, under *Help*.

From NeferOS you can also go there directly: look for **Restart in Windows** among the programs. It counts only once, and the time after that it's back to normal.

![On the left "Restart in Windows" searched among the programs, on the right the question before restarting](windows.jpg)

- **With BitLocker on** use *Restart in Windows*. You can do it from the menu, but Windows asks for the recovery key every time, and that's why it stays off until you turn it on yourself.
- **If a game with anti-cheat doesn't start**, restart and go through *Restart in Windows*: that way it's the motherboard that opens it, as on a PC with Windows alone. It happened with Battlefield 6.
- **The motherboard's boot menu** always works, it's the same one as for the USB drive. NeferOS is called *Bazzite* there, because its startup is Bazzite's.
- **The time** is sorted out by the installer, if it sees Windows. If it's wrong in Windows, open the Portal and under *System* turn on *Right time in Windows too*.
- **If Windows always starts again**, for example after a big update of its own, put *Bazzite* back in first place in the UEFI settings.
- **If you reinstall Windows**, disconnect the NeferOS disk first, if it's a different one.

The menu has been tried with a real Windows 11, on another disk and with Secure Boot on: it opens both. The split disk and BitLocker are tested by GitHub: the Windows partitions and its startup stay identical, byte for byte. There, though, what starts is a program that resembles Windows, not a real one: make a copy of your data anyway.

### If you want to remove NeferOS

What you've saved in NeferOS is lost: copy it first.

1. In Windows, from a terminal started as administrator, put Windows back in first place. Then restart, and check that it's the one that starts:
   ```
   bcdedit /set "{fwbootmgr}" displayorder "{bootmgr}" /addfirst
   ```
2. Open `diskmgmt.msc` and delete the NeferOS partitions. With a single disk they are the two right after C:, one of 2 GB and a big one. Windows needs the *EFI System Partition* and the *Recovery* one: leave them alone.
3. Right-click on C:, *Extend Volume*, and Windows takes its space back.

## Secure Boot and startup

- **Turning on Secure Boot later:** first enroll Bazzite's key with `ujust enroll-secure-boot-key`, otherwise the system won't start. The password asked at the restart is `universalblue`.
- **NeferOS no longer appears at startup:** start again from the USB drive and choose **Repair startup**. It's a Bazzite tool that is still being tested.

## From Bazzite, without reinstalling

If you already have [Bazzite](https://bazzite.gg) with the same desktop, you can move to NeferOS with one command. Your files, programs and settings stay where they are. Below is the KDE version; for GNOME the steps are [on its page](gnome.md#from-bazzite-gnome).

1. Pin Bazzite, so it stays in the boot menu even after updates:
   ```bash
   sudo ostree admin pin booted
   ```
2. Move to NeferOS and restart. In place of `neferos-nvidia` write the right name for your card, from the [table](#which-one-to-choose):
   ```bash
   sudo bootc switch ghcr.io/neferion/neferos-nvidia:latest
   systemctl reboot
   ```
3. Apply the look, then log out and back in:
   ```bash
   ujust neferos-look
   ```

`latest` is the stable channel: it's updated every Saturday, and only with a version that has passed the tests. With `testing` in its place new things arrive as soon as they're ready, and now and then something may not work. You can change whenever you like from the Portal, under *Updates*, with *Channel*.

## Going back

Your personal files stay where they are, in every case.

**To the previous version, if an update goes wrong.** After every update the previous version stays on the disk. If the PC starts, open the Portal, *Updates*, and press *Go back*. If it no longer starts, it's in the boot menu.

1. Restart, and choose the previous one:
   - **If "What should I start?" appears when you turn on the PC**, choose *Earlier versions and BIOS*, then *Previous NeferOS*.
   - **If it doesn't**, the list of systems stays on the screen **for just one second**: press the down arrow right away, and it stops. Choose the entry that ends in `(ostree:1)`.
2. If that's the good one, make it the main one, otherwise at the next restart the other comes back:
   ```bash
   rpm-ostree rollback
   ```

**To Bazzite, just once.** Its entry is still in the list of systems, if you pinned it before moving to NeferOS. Without the pin it disappears after a couple of updates. If "What should I start?" appears when you turn on the PC, `Esc` takes you to the full list.

**To Bazzite, for good.**

```bash
sudo bootc switch ghcr.io/ublue-os/bazzite:stable
systemctl reboot
```

With an Nvidia card, in place of `bazzite` write `bazzite-nvidia-open` (GTX 16xx and RTX) or `bazzite-nvidia` (GTX 900 and GTX 10xx).
