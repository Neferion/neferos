# NeferOS in a virtual machine

[Italiano](../macchina-virtuale.md) · **English**

It's the safest way to look at it: it runs in a window and doesn't touch your PC. You can try the look, the Gaming Center and the programs. For Nvidia drivers, game performance, anti-cheat and V-Cache you need a real PC.

These settings are for VMware Workstation Pro, version 26H2 or later.

<!-- se: github -->
- [Creating the machine](#creating-the-machine)
- [Installing](#installing)
- [If something's wrong](#if-somethings-wrong)

## Creating the machine

You need the [ISO](install.md#downloading-the-iso) **without** `nvidia` in its name, that is `neferos` for KDE or `neferos-gnome` for GNOME. That's true even if the PC that hosts it has an Nvidia card: without its card, the Nvidia driver closes the session.

| Item | Value |
|---|---|
| Installation | *I will install the operating system later* |
| System | Linux, Fedora 64-bit |
| CPU and RAM | 8 cores, 16 GB (8 GB at least) |
| Disk | 100 GB, type **SCSI** and not NVMe |
| Firmware | UEFI, Secure Boot off |
| Display | *Accelerate 3D graphics* on |

If VMware doesn't show the choice of firmware, or leaves it grayed out, you write those two items by hand before installing:

1. Create the machine without turning it on, and close VMware.
2. With a text editor, open the `.vmx` file in the machine's folder and make sure it contains these lines, only once:
   ```
   firmware = "efi"
   uefi.secureBoot.enabled = "FALSE"
   scsi0.virtualDev = "pvscsi"
   ```
3. If the machine had already been turned on, also delete the `.nvram` file in the same folder.

The third line is about the disk. VMware may suggest NVMe as the recommended type, but with that the installation can stop for about 30 seconds at a time and look stuck.

## Installing

1. Connect the ISO to the machine's CD drive, with *Connect at power on* active, and turn it on.
2. Follow the steps in [Installing on a PC](install.md#installing-on-a-pc). They are the same, and here the disk to erase is the pretend one.
3. When everything works, shut down the machine and take a snapshot. If you break something later, you're back there in a moment.

Do you already have a machine with Bazzite? You can [move to NeferOS from there](install.md#from-bazzite-without-reinstalling).

## If something's wrong

- **Only the network boot appears:** the machine is in BIOS mode, or the ISO isn't connected. Check the firmware and *Connect at power on* in the CD drive.
- **The installation seems stuck on *layers needed*:** open a terminal and run `journalctl -k -g polled`. If lines with `timeout, completion polled` appear, the cause is the virtual NVMe disk: use a SCSI disk with `pvscsi`.
- **The screen goes black after you lock Windows or after a UAC prompt:** use *Suspend* and then *Resume*.
- **Memory keeps growing:** shut down the machine and turn off *Accelerate 3D graphics*.
- **GeForce NOW doesn't start, with error 0xC0F11312:** the virtual machine lacks video decoding. When the Gaming Center asks, choose *Open in the browser*.
