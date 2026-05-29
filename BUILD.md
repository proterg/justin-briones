# BUILD.md : justin-briones bench build guide

End-to-end assembly for the PAR inventory appliance. Follow top to bottom. Each
section ends with a checkpoint you must pass before moving on.

Two people, two tracks where possible: the OS flash (section 1) can happen on
Andre's Windows PC while Justin preps the enclosure drilling (section 5). They
rejoin at section 6 (wiring) and section 7 (assembly).

What you have:
- CanaKit Pi 4 4GB Starter PRO kit (PSU, fan case, preloaded microSD, 2x micro-HDMI to HDMI cables, heatsinks)
- SSK 500GB USB-C SSD (this is the boot + data drive, NOT the microSD)
- GeeekPi 7" 1024x600 IPS HDMI display (non-touch), with its own USB power
- Gratury hinged junction box, 11.4 x 7.5 x 5.5 in
- EG Starts 30mm arcade buttons (5V LED), 4 needed + 1 spare
- KEYESTUDIO GPIO breakout kit (breakout board + 400-pt breadboard + 40-pin ribbon cable)
- Twidec 2.8mm/4.8mm female spade crimp wires
- Tera 9700 barcode scanner (keyboard-wedge USB, already owned)
- Justin's step drill bit

---

## 1. Flash the OS to the SSD (Windows PC)

We boot from the SSD, not the microSD. The microSD is only a fallback for
updating the Pi bootloader if the Pi will not boot from USB on the first try.

Use **Raspberry Pi OS Lite (64-bit)**, not the desktop image. The live display
is a terminal UI on the console, so we do not need a graphical desktop. Lite
boots faster and writes less.

1. On Andre's Windows PC, install Raspberry Pi Imager from raspberrypi.com/software.
2. Plug the SSK SSD into the PC with its USB-C cable.
3. In Imager:
   - Device: Raspberry Pi 4
   - OS: Raspberry Pi OS (other) -> Raspberry Pi OS Lite (64-bit)
   - Storage: the SSK 500GB SSD (double-check the size so you do not wipe the wrong drive)
4. Click the gear / "Edit Settings" before writing and set:
   - Hostname: `parscan`
   - Enable SSH, use password authentication (so Andre can remote in)
   - Username / password: pick and write them down
   - Wifi SSID + password + country code (US). Use the bar wifi if you know it now, otherwise a phone hotspot for setup and reconfigure on site later.
   - Locale / timezone: set to local time
5. Write. This erases the SSD and installs the OS.

**Checkpoint 1:** Imager reports "write successful and verified."

---

## 2. First boot from SSD

1. Do NOT insert the microSD yet. We want to prove USB boot works on its own.
2. Plug the SSD into one of the Pi's **blue USB 3.0 ports**.
3. Connect the Pi to the 7" display with a micro-HDMI to HDMI cable (use the
   micro-HDMI port nearest the USB-C power port, labeled HDMI0).
4. Power the display from its own USB brick.
5. Power the Pi from the CanaKit USB-C PSU.

You should see boot text on the display within a few seconds, ending at a login
prompt (`parscan login:`).

**If nothing boots from USB:** the Pi's bootloader is older than USB-boot
default. Fix it once:
- Insert the preloaded CanaKit microSD, boot from it.
- Run `sudo raspi-config` -> Advanced Options -> Bootloader Version -> Latest, then
  Boot Order -> USB Boot first. Reboot.
- Power off, remove the microSD, retry the SSD boot.

**Checkpoint 2:** Pi boots from the SSD (microSD removed) to a login prompt on
the 7" display.

---

## 3. Display tuning (only if the 7" looks wrong)

GeeekPi 1024x600 panels usually auto-detect over HDMI. If the image is the wrong
size, has black borders, or shows "no signal," force the mode.

On Bookworm the config file is `/boot/firmware/config.txt`. SSH in from Andre's
PC (`ssh parscan@parscan.local` or use the IP) and edit it:

```
sudo nano /boot/firmware/config.txt
```

Add at the end:

```
hdmi_force_hotplug=1
hdmi_group=2
hdmi_mode=87
hdmi_cvt=1024 600 60 6 0 0 0
hdmi_drive=2
```

Reboot. Adjust only if needed.

**Checkpoint 3:** the console fills the 7" screen cleanly, text is readable.

---

## 4. Scanner verification (Tera 9700)

Most Tera 9700 units ship in keyboard-wedge HID mode by default. Verify before
wiring anything.

1. Plug the Tera 9700 USB receiver/cable into a Pi USB 2.0 port (black), leaving
   the blue USB 3.0 ports for the SSD.
2. At the console login, log in, then scan any barcode (a bottle, a cereal box).
   The digits should "type" themselves at the prompt followed by a newline, as if
   from a keyboard.
3. Identify the device for the daemon later:
   ```
   ls -l /dev/input/by-id/
   ```
   Look for an entry with `kbd` in the name. Note the full
   `/dev/input/by-id/...-kbd` path. That symlink is stable across reboots, which
   is why we use it instead of `/dev/input/eventN`.

If it does NOT type digits: the scanner is in a non-HID mode. The Tera 9700 manual
has configuration barcodes. Scan the "USB Keyboard / HID" (or "USB-KBW") setup
barcode to switch it, then retest.

**Checkpoint 4:** scanning a barcode types its digits at the Linux console, and
you have recorded the `/dev/input/by-id/...-kbd` path.

---

## 5. Enclosure drilling (can run parallel to sections 1 to 4)

The Gratury box is IP67 but we are venting it, not sealing it. Hinged lid faces
the bartender; the 4 buttons go in the lid.

Order of operations matters: drill before any electronics go in the box.

### 5a. Button holes (lid)
- 30mm arcade buttons need a **28mm** mounting hole. Use Justin's step bit.
- Lay out 4 holes in a row (or 2x2) on the lid. Leave at least 35mm center-to-center
  so the button bodies and their spade tabs do not collide underneath.
- Mark, center-punch, then **test-drill and test-fit ONE button before drilling
  the other three.** Confirm the button snaps in and its retaining ring threads on.
- Suggested left-to-right order matching the daemon mapping: UNDO, MODE, OK, NEW-ITEM.
  Label each hole on the inside with a marker now so wiring is unambiguous later.

### 5b. Vent slots
- Drill a row of small holes (or slots) **low on one side wall** and another row
  **high on the opposite side wall**. Low-in / high-out drives passive convection.
- Keep the CanaKit case fan running; vents plus fan handle the 3 to 5W load.
- Do not vent the lid top directly over the Pi (dust falls in). Side walls only.

### 5c. Cable-exit holes
- One hole for the scanner USB cable (fit a cable gland here so the cable does not
  saw against bare plastic).
- One hole for the micro-HDMI to HDMI cable run to the external display.
- One hole for the Pi USB-C power lead.
- Optionally one for the display's own USB power if you route it near the box.
- Deburr every hole.

**Checkpoint 5:** all holes drilled, one button test-fit confirmed, edges
deburred, holes labeled inside.

---

## 6. Button wiring (GPIO)

Each EG Starts button has a microswitch with three flat spade tabs (COM, NO, NC)
and two LED tabs. We use COM + NO for press detection. NC is unused.

We use gpiozero, which enables the Pi's internal pull-up resistors, so the wiring
is dead simple: one switch tab to a GPIO pin, the other switch tab to ground.
No external resistors needed for the switch.

### Pin assignment (BCM numbering)

| Button   | BCM GPIO | Physical pin |
|----------|----------|--------------|
| UNDO     | GPIO5    | pin 29       |
| MODE     | GPIO6    | pin 31       |
| OK       | GPIO13   | pin 33       |
| NEW-ITEM | GPIO19   | pin 35       |
| Ground   | GND      | pin 39       |

These four are adjacent on the bottom row of the header, so the ribbon and
breadboard wiring stays tidy. Pin 39 GND is right next to them.

### Per-button wiring (switch)
For each button:
1. Twidec 2.8mm female spade onto the button's **COM** tab. Other end of that wire
   into the breadboard, in a row tied to the matching GPIO pin via the ribbon/breakout.
2. Twidec 2.8mm female spade onto the button's **NO** tab. Other end into the
   breadboard ground rail.

So: pressing the button closes COM-to-NO, which connects the GPIO pin to ground.
gpiozero sees that as a press.

### Breakout / ribbon
- Plug the KEYESTUDIO ribbon cable onto the Pi's 40-pin header and onto the breakout
  board seated on the 400-pt breadboard.
- Run one breadboard column to each of GPIO5/6/13/19 via the breakout's labeled pins.
- Tie the breadboard ground rail to a GND pin (pin 39) through the breakout.

### LEDs (optional, do last)
The EG Starts 5V buttons have a current-limited LED. If you want them lit:
- LED+ tab to the breadboard 5V rail (Pi pin 2 or pin 4).
- LED- tab to the ground rail.
8 more Twidec spades cover all four LEDs. The 20-pc kit has enough for switches +
LEDs + spares.

**Do NOT use the Arcity daisy-chain arcade harness for the switch lines.** It is
built for shared LED power, not independent per-button GPIO signals.

**Checkpoint 6:** all 4 buttons wired COM->GPIO, NO->GND through the breadboard;
continuity-check each with a multimeter if you have one (press = closed).

---

## 7. Assembly and cable routing

1. Mount the Pi (in its CanaKit fan case) inside the box. Stick-on standoffs or
   the case's own mounting, kept clear of the vent airflow path.
2. Seat the breadboard + breakout inside the box where the ribbon reaches the
   header without strain. Adhesive foam pad under the breadboard.
3. Route the scanner USB cable in through its gland to a black USB 2.0 port.
4. Route the micro-HDMI to HDMI cable out to the 7" display. Display sits outside
   the box on the bench, powered by its own USB brick.
5. Route the USB-C power lead out to the CanaKit PSU.
6. The SSD stays inside on a blue USB 3.0 port. Secure it so it does not dangle
   on the connector.
7. Close the lid on its hinge. Confirm no wire is pinched and the fan intake is clear.

**Checkpoint 7:** lid closes, fan spins on power-up, display lights, scanner has
power, nothing is under strain.

---

## 8. Software install and autostart

NOTE: the daemon itself is not written yet. The current `scan.py` is a
schema-validation CLI prototype only (and it increments on scan; the real daemon
decrements on scan, which is the bartender "taking a bottle out" behavior). This
section is the install procedure to run once the daemon exists. See the "Remaining
work" note at the bottom.

Provisional steps (will firm up with the daemon):

1. SSH in from Andre's PC: `ssh parscan@parscan.local`
2. Install system deps:
   ```
   sudo apt update
   sudo apt install -y python3-pip python3-venv git
   ```
3. Get the code onto the Pi (git clone of this repo, or rsync from the PC).
4. Create a venv and install Python deps (evdev, gpiozero, the TUI lib, the
   Supabase client). A `requirements.txt` lands with the daemon.
5. Put the scanner device path from Checkpoint 4 into the daemon config.
6. Create a systemd service so it autostarts on boot and restarts on crash:
   ```
   sudo nano /etc/systemd/system/parscan.service
   ```
   ```ini
   [Unit]
   Description=PAR inventory scan daemon
   After=multi-user.target

   [Service]
   Type=simple
   User=parscan
   WorkingDirectory=/home/parscan/justin-briones
   ExecStart=/home/parscan/justin-briones/.venv/bin/python daemon.py
   Restart=on-failure
   RestartSec=3
   StandardOutput=tty
   TTYPath=/dev/tty1

   [Install]
   WantedBy=multi-user.target
   ```
   ```
   sudo systemctl enable --now parscan
   ```
   Routing output to `/dev/tty1` puts the live log on the 7" display at boot with
   no login needed.

**Checkpoint 8:** power-cycle the Pi with nothing attached but power, display, and
scanner; the live scan log appears on the 7" display on its own, and a test scan
registers.

---

## 9. On-site placement (before calling it done)

From the project plan:
1. Confirm a power outlet reaches the inventory-section install spot.
2. Confirm wifi signal is usable at that exact spot (walk the Pi there and check,
   do not assume from the front of house).
3. If the bar wifi differs from what you flashed in section 1, reconfigure wifi
   (edit the connection via `nmcli` or re-run the network setup).
4. Confirm Supabase sync catches up once wifi is live (rows pushed, no errors in
   the daemon log).

---

## Remaining work (software, Track B)

The hardware build above is complete and followable. The one piece that still
needs writing is the **daemon** that replaces `scan.py`:
- Event loop: scanner via `evdev` (grabbed so keystrokes do not leak to the
  console) + 4 buttons via `gpiozero` + a Textual/Rich live-log TUI.
- Scan = decrement by default (record outflow). UNDO via re-scan toggle and the
  UNDO button.
- MODE button cycles catalog-build / count / deduct. OK confirms prompts.
  NEW-ITEM starts the catalog-entry flow for an unknown UPC.
- Background Supabase sync thread (id-high-watermark).
- A mock input layer so the same daemon runs on Windows for dev/test without a Pi.

That is the next thing to build. Say the word and I will start it against a mock
input layer so it is testable on Windows before the Pi is even wired.
