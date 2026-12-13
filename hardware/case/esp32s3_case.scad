// ===========================================================================
//  ESP32-S3 "second screen" case — parametric, two-part (base + lid)
//  OpenSCAD 2021+.  Open in OpenSCAD, pick a preset/part in the Customizer,
//  press F6, then File > Export > STL.
//
//  All board/display dimensions below are TYPICAL values. Measure your own
//  parts with calipers and adjust before printing (see README.md).
// ===========================================================================

/* [What to build] */
// Hardware combination
preset = "devkit_ili9341"; // [devkit_ili9341:ESP32-S3-DevKitC-1 + 2.8in ILI9341 SPI module, tdisplay_s3:LilyGO T-Display-S3 (built-in 1.9in screen)]
// Part to render
part = "assembly"; // [base, lid, both:Both laid out for printing, assembly:Assembled preview]

/* [Shell] */
wall      = 2.0;   // side wall thickness
floor_t   = 2.0;   // base floor thickness
lid_t     = 2.0;   // lid plate thickness
corner_r  = 4.0;   // outside corner radius
fit       = 0.3;   // clearance between mating printed parts

/* [Screws (4 x M3 self-tapping, or M3 + heat-set inserts)] */
post_d       = 7.0;  // corner post diameter
screw_pilot  = 2.5;  // pilot hole for M3 self-tapping (use 4.0 for M3 heat-set insert)
screw_clear  = 3.4;  // lid clearance hole
csk_d        = 6.5;  // countersink diameter (set 0 for none)

/* [Lid locating lip] */
lip_h = 2.5;
lip_t = 1.2;

/* [Buttons] */
// Hole for panel-mount momentary buttons (12 mm is common; 16 mm metal ones need 16.2)
button_hole_d = 12.2;

/* [Extras] */
floor_vents = true;
// Shift the display window if your screen's glass is off-centre on its PCB (mm)
win_off_x = 0;
win_off_y = 0;

$fn = 48;

// ---------------------------------------------------------------------------
//  Preset values:  sel(DevKitC + ILI9341 , T-Display-S3)
// ---------------------------------------------------------------------------
function sel(a, b) = preset == "tdisplay_s3" ? b : a;

inner_w  = sel(130, 96);   // inside length (X)
inner_d  = sel(54, 44);    // inside depth  (Y)
inner_h  = sel(32, 18);    // inside height of base (lid sits on top)

// Microcontroller board (sits in the base, USB end against the X=0 wall)
board_l  = sel(63.0, 62.0);
board_w  = sel(25.5, 26.0);
board_t  = 1.6;
board_x0 = 0.5;
board_y0 = (inner_d - board_w) / 2;
// Height of the support pads under the board (clearance for pins/dupont plugs underneath)
ledge_h  = sel(18, 4);
pad_inset = 3.0;           // pads stay this far in from the long edges (clear of header pins)

// USB opening in the X=0 wall (DevKitC has two USB-C ports side by side)
usb_w  = sel(22, 12);
usb_h  = sel(8, 7);
usb_zc = ledge_h + board_t + 1.6;   // centre height of the USB-C plug

// Display
display_kind = sel("module", "glass");
// --- "module": separate SPI display PCB screwed to lid standoffs
disp_pcb       = [86, 50];           // 2.8in ILI9341 red PCB
disp_hole_in   = 3.0;                // hole centre inset from PCB edges
disp_hole_d    = 2.5;                // pilot for M3 self-tapper into standoff
disp_x0        = 9;                  // PCB left edge position inside the case
disp_y0        = (inner_d - disp_pcb[1]) / 2;
disp_glass_h   = 4.3;                // PCB top surface -> glass top (standoff length)
// --- "glass": display is on the dev board itself (T-Display-S3)
glass_top_z    = ledge_h + board_t + 2.6;   // top of glass above inner floor

// Viewing window (active area + ~0.5 mm each side)
win_size = sel([58.5, 44.0], [43.5, 23.5]);
win_c    = sel([disp_x0 + disp_pcb[0]/2, inner_d/2],
               [board_x0 + 34,          inner_d/2]) + [win_off_x, win_off_y];

// Buttons on the lid [x, y]
btn_x    = sel((disp_x0 + disp_pcb[0] + inner_w - post_d) / 2,
               (board_x0 + board_l + inner_w - post_d) / 2);
btn_dy   = sel(13, 11);
buttons  = [[btn_x, inner_d/2 - btn_dy], [btn_x, inner_d/2 + btn_dy]];

post_c   = 3.0;   // post centre distance from inner corner
posts    = [[post_c, post_c], [inner_w - post_c, post_c],
            [post_c, inner_d - post_c], [inner_w - post_c, inner_d - post_c]];

// ---------------------------------------------------------------------------
//  Helpers
// ---------------------------------------------------------------------------
module rbox(size, r) {               // rounded-corner box, corner at origin
    r2 = max(r, 0.01);
    hull() for (x = [r2, size[0]-r2], y = [r2, size[1]-r2])
        translate([x, y, 0]) cylinder(r = r2, h = size[2]);
}

module slot_x(len, w, h) {           // rounded slot running along X, centred
    rr = min(w, h) / 2;
    hull() for (y = [-(w/2 - rr), w/2 - rr], z = [-(h/2 - rr), h/2 - rr])
        translate([0, y, z]) rotate([0, 90, 0]) cylinder(r = rr, h = len, center = true);
}

// ---------------------------------------------------------------------------
//  Base
// ---------------------------------------------------------------------------
module base() {
    difference() {
        union() {
            difference() {
                translate([-wall, -wall, -floor_t])
                    rbox([inner_w + 2*wall, inner_d + 2*wall, inner_h + floor_t], corner_r);
                rbox([inner_w, inner_d, inner_h + 1], corner_r - wall);
            }
            // corner screw posts
            for (p = posts) translate([p[0], p[1], 0]) cylinder(d = post_d, h = inner_h);
            // board support pads + side guides at both ends of the board
            for (x = [board_x0, board_x0 + board_l - 5]) {
                translate([x, board_y0 + pad_inset, 0])
                    cube([5, board_w - 2*pad_inset, ledge_h]);
                for (y = [board_y0 - fit - 1.5, board_y0 + board_w + fit])
                    translate([x, y, 0]) cube([5, 1.5, ledge_h + board_t + 1.5]);
            }
        }
        // screw pilot holes
        for (p = posts) translate([p[0], p[1], 1]) cylinder(d = screw_pilot, h = inner_h);
        // USB opening
        translate([-wall/2, board_y0 + board_w/2, usb_zc]) slot_x(wall * 3, usb_w, usb_h);
        // floor vents (kept away from pads, posts and walls)
        if (floor_vents) {
            vx0 = board_x0 + 10; vx1 = inner_w - 12;
            n = floor((vx1 - vx0) / 5);
            for (i = [0 : n - 1])
                translate([vx0 + i*5, inner_d*0.25, -floor_t - 1])
                    rbox([2, inner_d*0.5, floor_t + 2], 0.9);
        }
    }
}

// ---------------------------------------------------------------------------
//  Lid  (modelled in assembled position: underside at z = inner_h)
// ---------------------------------------------------------------------------
module lid() {
    z0 = inner_h;
    difference() {
        union() {
            translate([-wall, -wall, z0])
                rbox([inner_w + 2*wall, inner_d + 2*wall, lid_t], corner_r);
            // locating lip that drops inside the base walls
            difference() {
                translate([fit, fit, z0 - lip_h])
                    rbox([inner_w - 2*fit, inner_d - 2*fit, lip_h], corner_r - wall);
                translate([fit + lip_t, fit + lip_t, z0 - lip_h - 1])
                    rbox([inner_w - 2*(fit + lip_t), inner_d - 2*(fit + lip_t), lip_h + 2], 1);
                for (p = posts) translate([p[0], p[1], z0 - lip_h - 1])
                    cylinder(d = post_d + 2*fit, h = lip_h + 1);
            }
            if (display_kind == "module") {
                // standoffs for the display PCB mounting holes
                for (x = [disp_hole_in, disp_pcb[0] - disp_hole_in],
                     y = [disp_hole_in, disp_pcb[1] - disp_hole_in])
                    translate([disp_x0 + x, disp_y0 + y, z0 - disp_glass_h])
                        cylinder(d = 5.5, h = disp_glass_h);
            } else {
                // frame that presses gently on the glass border
                fd = z0 - glass_top_z - 0.2;
                fo = [win_size[0] + 5, min(win_size[1] + 5, board_w)];
                translate([win_c[0] - fo[0]/2, win_c[1] - fo[1]/2, z0 - fd])
                    cube([fo[0], fo[1], fd]);
            }
        }
        // viewing window with 45° chamfer on the outside
        hull() {
            translate([win_c[0] - win_size[0]/2, win_c[1] - win_size[1]/2, z0 - 20])
                cube([win_size[0], win_size[1], 20 + 0.01]);
            translate([win_c[0] - win_size[0]/2 - lid_t, win_c[1] - win_size[1]/2 - lid_t, z0 + lid_t])
                cube([win_size[0] + 2*lid_t, win_size[1] + 2*lid_t, 0.01]);
        }
        // button holes
        for (b = buttons) translate([b[0], b[1], z0 - 1]) cylinder(d = button_hole_d, h = lid_t + 2);
        // screw holes + countersinks
        for (p = posts) translate([p[0], p[1], z0 - 1]) {
            cylinder(d = screw_clear, h = lid_t + 2);
            if (csk_d > 0)
                translate([0, 0, 1 + lid_t - (csk_d - screw_clear)/2])
                    cylinder(d1 = screw_clear, d2 = csk_d, h = (csk_d - screw_clear)/2 + 0.01);
        }
        // display standoff pilot holes
        if (display_kind == "module")
            for (x = [disp_hole_in, disp_pcb[0] - disp_hole_in],
                 y = [disp_hole_in, disp_pcb[1] - disp_hole_in])
                translate([disp_x0 + x, disp_y0 + y, z0 - disp_glass_h - 1])
                    cylinder(d = disp_hole_d, h = disp_glass_h + 0.5);
    }
}

// Lid flipped so its outside face is on the print bed
module lid_print() {
    translate([0, 0, inner_h + lid_t]) mirror([0, 0, 1]) lid();
}

// ---------------------------------------------------------------------------
if (part == "base") base();
else if (part == "lid") translate([0, 0, 0]) lid_print();
else if (part == "both") {
    translate([0, 0, floor_t]) base();
    translate([0, inner_d + 2*wall + 10, 0]) lid_print();
}
else {  // assembly preview
    color("SlateGray") base();
    color("Orange", 0.9) translate([0, 0, 15]) lid();
}
