// ===========================================================================
//  Desktop-computer style case for the Guition JC4827W543
//  (4.3in 480x272 ESP32-S3 display board, 120 x 70.2 mm)
//
//  A wedge-shaped body that sits on the desk like a small all-in-one PC, with
//  the screen in the sloped front and two push buttons in the "chin".
//  Every part is split in two so it fits a 100 x 105 mm bed (Entina Tina2S).
//
//  Board size is from the seller spec. Hole and connector positions were
//  measured from product photos: CHECK THEM WITH CALIPERS.
//
//  "Local" coordinates (used for the screen and board) are front-view:
//  X = right, Y = up the screen, Z = out of the screen. Origin = inside
//  bottom-left corner of the screen opening.
// ===========================================================================

/* [What to build] */
part = "desktop"; // [body_left, body_right, bezel_left, bezel_right, body:Body unsplit (big printers), bezel:Bezel unsplit (big printers), desktop:Preview]

/* [Board — measure these] */
board      = [120.0, 70.2];  // PCB outline incl. mounting ears
pcb_t      = 1.6;
panel_h    = 4.0;            // PCB front surface -> front of the glass
hole_in    = [3.2, 3.7];     // mounting hole inset from left/right, top/bottom edges
active     = [95.04, 53.86]; // visible screen area (datasheet)
win_margin = 0.8;
win_off    = [0, 0];         // shift the window if the screen isn't centred on the PCB

/* [Body shape] */
tilt       = 15;   // screen leans back by this many degrees
chin       = 16;   // body below the screen (buttons go here)
top_depth  = 30;   // depth of the flat top, behind the screen
foot_depth = 70;   // depth of the base on the desk
wall       = 2.0;
lid_t      = 2.0;
fit        = 0.3;
gap        = 2.0;  // board edge -> inner wall
back_space = 10.4; // PCB rear surface -> back of the bracket screws
lip_h = 2.5;
lip_t = 1.2;

/* [Screws: 4 x M3x16 countersunk, front -> board -> brackets] */
screw_clear = 3.4;
screw_pilot = 2.5;
csk_d       = 6.4;

/* [Chin buttons] */
chin_buttons = true;
button_d     = 7.0;   // mini panel push buttons (PBS-110 style)
button_x     = [101, 114];

$fn = 48;

// ---------------------------------------------------------------------------
inner_w = board[0] + 2*gap;
inner_d = board[1] + 2*gap;
pcb_back_z = back_space;
inner_h    = back_space + pcb_t + panel_h;   // local Z of the front plate's inner face
W          = inner_w + 2*wall;               // body width
seam       = inner_w / 2;

function B(p) = [gap + p[0], gap + p[1]];
holes    = [ for (x = [hole_in[0], board[0] - hole_in[0]],
                  y = [hole_in[1], board[1] - hole_in[1]]) B([x, y]) ];
win_c    = B(board / 2) + win_off;
win_size = active + [2*win_margin, 2*win_margin];

// connectors on the back of the board (front-view board coords, from photo)
usb_y = 40.6;   // USB-C, left edge
pwr_y = 28.2;   // 4P 1.25 power header, left edge
sw_x  = 82.4;   // battery on/off button, top edge

// ---- local -> world transform ------------------------------------------------
// World: desk is z = 0, screen faces -X, Y across the width (centred).
sa = sin(tilt); ca = cos(tilt);
u  = [sa, ca];        // up the screen, in the side profile (x, z)
f  = [-ca, sa];       // out of the screen
Lf = chin + inner_d + 2*wall;              // length of the sloped front
y0 = -wall - chin;                         // local Y of the desk edge
T  = [0, 0] - (y0*u + inner_h*f);          // so local (Y=y0, Z=inner_h) -> (0,0)
module to_world() {
    multmatrix([[0,  sa, -ca, T[0]],
                [-1, 0,   0,  W/2 - wall],
                [0,  ca,  sa, T[1]],
                [0,  0,   0,  1]]) children();
}

// side profile of the body (world x, z)
pA = [0, 0];
pB = pA + Lf*u;
pC = pB + [top_depth, 0];
pD = [foot_depth, 0];
height = pB[1];

module rbox(size, r) {
    hull() for (x = [r, size[0]-r], y = [r, size[1]-r])
        translate([x, y, 0]) cylinder(r = r, h = size[2]);
}

// ---- body ---------------------------------------------------------------------
module body_shell() {
    difference() {
        rotate([90, 0, 0]) linear_extrude(W, center = true)
            offset(r = 3) offset(delta = -3) polygon([pA, pB, pC, pD]);
        rotate([90, 0, 0]) linear_extrude(W - 2*wall, center = true)
            offset(delta = -wall) polygon([pA, pB, pC, pD]);
    }
}
module body() {
    difference() {
        union() {
            body_shell();
            to_world() {
                // brackets the board is screwed to (grow out of the side walls)
                for (h = holes) {
                    x0 = h[0] < seam ? -0.5 : h[0] - 3.5;
                    x1 = h[0] < seam ? h[0] + 3.5 : inner_w + 0.5;
                    translate([x0, h[1] - 3.5, pcb_back_z - 10]) cube([x1 - x0, 7, 10]);
                }
            }
            // seam pads (screw the two halves together)
            for (p = seam_pads) translate([p[0] - 5, -8, p[1] - 5]) cube([10, 16, 10]);
        }
        to_world() {
            // screen opening in the front plate
            translate([0, 0, inner_h - wall - 1]) cube([inner_w, inner_d, wall + 2]);
            // bracket pilot holes
            for (h = holes) translate([h[0], h[1], pcb_back_z - 10.5]) cylinder(d = screw_pilot, h = 11);
            // left side: USB-C and power-wire slot
            translate([-wall/2, gap + usb_y, pcb_back_z - 1.7]) rotate([0, 90, 0])
                hull() for (d = [-3.75, 3.75]) translate([0, d, 0]) cylinder(d = 7, h = 4*wall, center = true);
            translate([-wall/2, gap + pwr_y, pcb_back_z - 1.7]) rotate([0, 90, 0])
                hull() for (d = [-1.5, 1.5]) translate([0, d, 0]) cylinder(d = 4.5, h = 4*wall, center = true);
            // chin buttons
            if (chin_buttons) for (x = button_x)
                translate([x, -wall - chin/2, inner_h - wall - 1]) cylinder(d = button_d, h = wall + 2);
        }
        // battery-button access from the top (vertical hole above it)
        translate(sw_world) cylinder(d = 6, h = 50);
        // top vents
        for (i = [0 : 13]) translate([pB[0] + 10, -W/2 + 16 + i*7, height - wall - 1])
            rbox([top_depth - 16, 2.2, wall + 2], 1);
        // seam pad holes: clearance on +Y half, pilot on -Y half
        for (p = seam_pads) translate([p[0], 0, p[1]]) rotate([90, 0, 0]) {
            translate([0, 0, -9]) cylinder(d = screw_clear, h = 9);
            translate([0, 0, -9]) cylinder(d = 6, h = 4);              // head counterbore
            cylinder(d = screw_pilot, h = 9);
        }
    }
}

// world position of the battery button: local (sw, top edge, PCB back)
sw_local = [gap + sw_x, inner_d - 1, pcb_back_z - 2];
sw_world = [T[0] + sw_local[1]*sa - sw_local[2]*ca, W/2 - wall - sw_local[0],
            T[1] + sw_local[1]*ca + sw_local[2]*sa];

// pads for joining the halves: [x, z] in the world profile
seam_pads = [[foot_depth * 0.55, wall + 5], [pB[0] + top_depth - 9, height - wall - 5]];

// ---- bezel (front plate with screen window), local coords ---------------------
module bezel() {
    z0 = inner_h;
    difference() {
        union() {
            translate([-wall, -wall, z0]) rbox([inner_w + 2*wall, inner_d + 2*wall, lid_t], 3);
            difference() {     // locating lip
                translate([fit, fit, z0 - lip_h]) rbox([inner_w - 2*fit, inner_d - 2*fit, lip_h], 1);
                translate([fit + lip_t, fit + lip_t, z0 - lip_h - 1])
                    rbox([inner_w - 2*(fit + lip_t), inner_d - 2*(fit + lip_t), lip_h + 2], 0.5);
            }
            for (h = holes) translate([h[0], h[1], z0 - panel_h]) cylinder(d = 6, h = panel_h);
        }
        hull() {   // window, chamfered on the outside
            translate([win_c[0] - win_size[0]/2, win_c[1] - win_size[1]/2, z0 - 1]) cube([win_size[0], win_size[1], 1.01]);
            translate([win_c[0] - win_size[0]/2 - lid_t, win_c[1] - win_size[1]/2 - lid_t, z0 + lid_t])
                cube([win_size[0] + 2*lid_t, win_size[1] + 2*lid_t, 0.01]);
        }
        for (h = holes) translate([h[0], h[1], z0 - panel_h - 1]) {
            cylinder(d = screw_clear, h = panel_h + lid_t + 2);
            translate([0, 0, 1 + panel_h + lid_t - (csk_d - screw_clear)/2])
                cylinder(d1 = screw_clear, d2 = csk_d, h = (csk_d - screw_clear)/2 + 0.01);
        }
    }
}

// ---- splitting ------------------------------------------------------------------
dt_len = 5; dt_neck = 3.5; dt_end = 6; dt_clr = 0.15;
bez_keys = [ (fit + lip_t + (win_c[1] - win_size[1]/2)) / 2,
             (inner_d - fit - lip_t + (win_c[1] + win_size[1]/2)) / 2 ];
module bez_keys(c, z0, h) {
    for (y = bez_keys) translate([seam, y, z0]) linear_extrude(h)
        polygon([[-0.01, -dt_neck/2 - c], [dt_len + c, -dt_end/2 - c], [dt_len + c, dt_end/2 + c], [-0.01, dt_neck/2 + c]]);
}
module bezel_half(left) {
    if (left) union() {
        intersection() { bezel(); translate([-50, -50, -50]) cube([seam + 50, 300, 300]); }
        bez_keys(0, inner_h, lid_t);
    } else difference() {
        intersection() { bezel(); translate([seam, -50, -50]) cube([300, 300, 300]); }
        bez_keys(dt_clr, inner_h - 1, lid_t + 2);
    }
}
// body halves: left of the screen = world +Y
module body_half(left) {
    intersection() {
        body();
        translate([-50, left ? 0 : -300, -50]) cube([300, 300, 300]);
    }
}

// ---- outputs (print orientation) -----------------------------------------------
if (part == "body_left")        translate([0, 0, W/2]) rotate([-90, 0, 0]) body_half(true);    // outer side face on the bed
else if (part == "body_right")  translate([0, 0, W/2]) rotate([90, 0, 0]) body_half(false);
else if (part == "bezel_left")  translate([0, 0, inner_h + lid_t]) mirror([0, 0, 1]) bezel_half(true);
else if (part == "bezel_right") translate([-seam, 0, inner_h + lid_t]) mirror([0, 0, 1]) bezel_half(false);
else if (part == "body")        body();
else if (part == "bezel")       translate([0, 0, inner_h + lid_t]) mirror([0, 0, 1]) bezel();
else {
    color("WhiteSmoke") body();
    to_world() {
        color("DimGray") translate([gap, gap, pcb_back_z]) cube([board[0], board[1], pcb_t]);
        color("Black") translate([win_c[0] - 52.75, win_c[1] - 33.6, pcb_back_z + pcb_t]) cube([105.5, 67.2, panel_h - 0.05]);
        color("DarkOrange") bezel();
        if (chin_buttons) for (x = button_x)
            color("Red") translate([x, -wall - chin/2, inner_h]) cylinder(d = button_d - 0.5, h = 2);
    }
}
