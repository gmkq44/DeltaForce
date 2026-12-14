# ESP32-S3 second-screen cases (3D printable)

## Guition JC4827W543 (4.3" ESP32-S3): minimal desktop case ⭐
`jc4827w543_case.scad`: a soft wedge that stands on the desk by itself.
The black front shows only the screen. The screws are hidden behind it, and the only opening is USB-C on the left side.

![front](img/jc4827w543_preview.png)
![rear](img/jc4827w543_rear.png)

**Size:** about 126 W × 72 D × 78 H mm, with the screen tilted back 15°.

### Print (4 pieces, each fits the Tina2S 100 × 105 mm bed)
| STL | Colour idea | Orientation |
|---|---|---|
| `stl/jc4827w543_body_left.stl` / `_body_right.stl` | white | Already on its side. No supports needed. Use a brim. |
| `stl/jc4827w543_front_left.stl` / `_front_right.stl` | black | Already face-down. No supports needed. |

Use PLA, 0.2 mm layers, 3 walls and 15 % infill.

### Parts
- 4 × M3×8 screws: board → brackets inside the body. Their heads end up hidden behind the front.
- 2 × M3×10 screws to join the body halves
- Double-sided foam tape for the front, plus superglue for the seams
- 4 × 10 mm rubber feet (optional). There are recesses for them underneath.

### No metal screws? Print the pegs instead
`stl/jc4827w543_pegs.stl` replaces all 6 M3 screws. The pegs fit the holes already in the printed case.
- **Board pegs (4):** push one through each corner hole of the board and into a bracket. The head sits hidden under the front panel.
- **Seam pegs (2):** push one into each seam pad from the left half, with the head going into the recess.
- The plate has 3 tip sizes (2.5, 2.6 and 2.7 mm). Test which one fits your holes snugly, then use that size.
- Print them in PLA or PETG at 100 % infill, lying flat as in the file. A dab of superglue makes them permanent.

### Assembly
1. Glue the two body halves together and add the 2 screws (or seam pegs) inside.
2. Glue the two front halves together (the dovetails line them up).
3. Put the board in from the front and screw it to the 4 brackets.
4. Put tape on the two pads behind the front panel and press it on.

### Measure first
The 120 × 70.2 mm board size is from the seller spec. The other positions were measured from photos.
Check `hole_in`, `panel` and `usb_y`, and adjust them if needed.

**Touch screen thickness:** the body was printed for a 4.0 mm screen (PCB front to glass front). The touch version is thicker, so set `touch_extra` to *(measured − 4.0)*. Only the front pieces need reprinting. The default is 1.5, for a 5.5 mm screen.

---

## Other boards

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
