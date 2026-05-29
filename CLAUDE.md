# justin-briones

PAR-level inventory tool for a bar. Andre is building it with Justin (collaborator). End users are the bartenders, not Justin and not Andre. See memory `project_overview.md` for the why and the data architecture.

## Deployment target

Dedicated machine, lives in the **inventory section** of the bar (not front-of-house). Sturdy build matters; full IP65 sealing does not.

## Hardware BOM (ordered 2026-05-25)

Total on Amazon: **$339.81**. All ASINs verified during ordering.

| Item | Product | Price | ASIN |
|---|---|---|---|
| Pi 4 kit | CanaKit Raspberry Pi 4 4GB Starter PRO Kit (includes PSU, fan-cooled case, preloaded microSD, 2x micro-HDMI to HDMI cables, heatsinks) | $149.98 | B07V5JTMV9 |
| Boot drive | SSK 500GB Portable SSD, USB-C, 1050MB/s | $89.99 | B0BGKXX9TK |
| Display | GeeekPi 7" 1024x600 IPS LCD HDMI, non-touch | $44.99 | B0CHRD7CQ3 |
| Enclosure | Gratury IP67 hinged junction box, 11.4" x 7.5" x 5.5" (will be vented, not kept sealed) | $24.99 | B08282SQPT |
| Buttons | EG Starts 5x 30mm Arcade LED Push Buttons, 5V built-in switch (4 needed + 1 spare) | $11.88 | B01N11BDX9 |
| GPIO breakout | KEYESTUDIO GPIO Breakout Kit (assembled breakout + 400-pt breadboard + ribbon cable) | $9.99 | B072XBX3XX |
| Button wires | Twidec 20pc 2.8mm/4.8mm female spade crimp terminals with attached wire | $7.99 | B08F7BGMV2 |

### Already on hand (not ordered)
- **Barcode scanner**: Andre owns a Tera 9700 (keyboard-wedge USB scanner).
- **Step drill bit**: Justin has one. Needed for the 28mm button holes in the enclosure lid.

## Functional behavior (target end-user experience)

- **Scan a bottle = "I'm taking this out."** Default scan action is decrement, not increment. The bartender is recording outflow.
- **Undo** is available two ways: re-scan the same item (toggles last action), or press the dedicated UNDO arcade button. Either should reverse the last scan.
- **Live UI on the 7" display**: simple scrolling log showing recent scans with timestamps. Bartender sees confirmation immediately as they scan.
- **Wifi connectivity**: Pi 4 has built-in dual-band 802.11ac wifi + Bluetooth 5.0. No USB dongle needed.
- **Local SQLite database**, scans work offline. Background sync pushes to Supabase when wifi is reachable.
- **Reporting system**: not yet built. Will need a query layer (probably a web view served off the Pi or pulled from Supabase) showing what was consumed over a period, what is under par, what needs reordering. Scope TBD.

The four arcade buttons map to: **UNDO**, **MODE** (toggle catalog-build vs count vs deduct mode), **OK** (confirm prompts), **NEW-ITEM** (start the catalog-entry flow for an unrecognized UPC).

## Build decisions

- **All-in-one enclosure**: Pi, GPIO wiring, scanner USB plug, and buttons all live inside the Gratury hinged box. Only the 7" display sits outside on its own USB power. Scanner cable exits through a cable gland; scanner body sits in a holder on the inventory bench (the scanner is handheld, not mounted).
- **Ventilation, not sealing**: Inventory room is not splash-prone, so the IP67 box gets drilled with vent slots. Pi 4 dissipates ~3-5W average (scan-burst workload, not sustained), but a sealed plastic box would still trap heat. Vent low and high for passive convection, keep the CanaKit case fan running.
- **Hinged lid was the deciding feature**, not the IP rating. Service access in a working environment matters more than waterproofing.

## Wiring topology

Each arcade button has a microswitch with three 2.8mm flat spade terminals: COM, NO, NC. For press detection use COM + NO only (NC unused). LED illumination uses two separate spade tabs for +5V and GND.

```
Pi GPIO pin <-- [ribbon cable from KEYESTUDIO kit] <-- Breadboard rail
                                                        |
                                                        v
                                          [Twidec spade wire, bare end into breadboard]
                                                        |
                                                        v
                                          2.8mm female spade --> Button COM tab

Pi GND <-- [ribbon cable] <-- Breadboard GND rail <-- [Twidec wire] --> Button NO tab
```

4 buttons x 2 signal wires = 8 spade connections for input. Optional: 4 buttons x 2 LED wires = 8 more if buttons are illuminated. Twidec 20-pc kit covers both plus spares.

**Do NOT buy the Arcity "daisy chain" arcade harness for the switch lines**: it is wired for shared LED power distribution, not for independent switch signals where each button needs its own GPIO pin.

## Software status

`scan.py` is a CLI prototype proving the SQLite schema (items + scan_log + WAL mode). Real work resumes when the hardware arrives and the daemon refactor begins:

- Event-loop daemon with three inputs: scanner via `evdev`, GPIO buttons via `gpiozero`, plus a Textual/Rich TUI for the live scan log.
- Background sync thread pushing new rows to Supabase (free tier, id-high-watermark pattern).
- Mock input layer so the daemon runs on Windows for dev/test without a Pi.
- systemd service for autostart on boot.

Treat current `scan.py` as schema validation only. Do not over-build the Windows-side CLI.

## Pre-deployment checklist

1. Verify the Tera 9700 enumerates as a keyboard-wedge HID on the Pi (most Tera scanners do by default; manual has config barcodes to switch modes if needed).
2. Verify power outlet and wifi signal at the inventory-section install spot before the build is final.
3. Drill 4x 28mm holes in the enclosure lid using Justin's step drill bit. Test-fit a button before drilling all four.
4. Drill vent slots, low on one side and high on the opposite side.
5. Drill cable-exit hole(s) for HDMI to display, scanner USB cable, and power-in.

## Phase split (from project_overview memory)

- **Phase 1**: catalog building. Scan UPC, capture name/brand/size/category/par.
- **Phase 2**: counting/ordering against par. `prior + received - current = consumed`.

Realistic outflow visibility ceiling is ~80%; the remaining ~20% (sold vs over-pour vs theft) needs POS reconciliation or pour-weight tracking, both out of scope.
