# ESP32-S3 second-screen case (3D printable)

A two-part case (a base and a lid held by 4 screws) for an ESP32-S3 phone second screen with two push buttons.
It's built in OpenSCAD and every size is a setting, so you can fit it to your own parts.

| Preset | Hardware | Outside size |
|---|---|---|
| `devkit_ili9341` | ESP32-S3-DevKitC-1 + 2.8" ILI9341 SPI display (86×50 mm red PCB) | ~134 × 58 × 36 mm |
| `tdisplay_s3` | LilyGO T-Display-S3 (screen built in) | ~100 × 48 × 22 mm |

![DevKitC + ILI9341](img/devkit_ili9341_assembly.png)
![T-Display-S3](img/tdisplay_s3_assembly.png)

## Files
- `esp32s3_case.scad`: the parametric source
- `stl/<preset>_base.stl`, `stl/<preset>_lid.stl`: ready to print with the default sizes

## Measure first
Board and display sizes vary between sellers. Before you print, check these with calipers and change them at the top of the `.scad` file, in the `sel(devkit, tdisplay)` lines:

1. **Board length and width** (`board_l`, `board_w`)
2. **USB port position and height** (`usb_w`, `usb_h`, `usb_zc`)
3. **Display:** the PCB size and hole positions (`disp_pcb`, `disp_hole_in`), and the visible area (`win_size`).
   If the glass sits off-centre on its PCB, move the window with `win_off_x` / `win_off_y`.
4. **Height under the board** (`ledge_h`): 18 mm leaves room for dupont jumpers on the DevKitC's downward pins.
   If you solder the wires, you can lower it, and `inner_h` with it, to make the case slimmer.

A quick check: export only the lid at 0.2 mm layers (about 20 minutes) and hold it against the screen before printing the base.

## Printing
- PLA or PETG, 0.2 mm layers, 3 walls, 15–20 % infill
- **Base:** print open side up. No supports needed (the USB slot has rounded ends).
- **Lid:** the STL is already flipped so the outside face is on the bed, which gives a clean front. No supports needed.

## Parts list
- 4 × M3×8 countersunk self-tapping screws for the lid. For heat-set inserts instead, set `screw_pilot = 4.0`.
- DevKitC preset: 4 × M3×6 self-tapping screws to hold the display PCB on the lid standoffs
- 2 × 12 mm panel-mount momentary push buttons. For 16 mm metal buttons, set `button_hole_d = 16.2`.
- Double-sided foam tape or a dab of hot glue to keep the board from sliding

## Wiring the buttons
Wire each button between a free GPIO and GND, and use `INPUT_PULLUP` in the firmware.
Avoid the strapping pins (GPIO0, 3, 45, 46).
