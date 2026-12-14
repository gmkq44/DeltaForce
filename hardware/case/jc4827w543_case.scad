// ===========================================================================
//  Minimal desktop case for the Guition JC4827W543 (4.3in ESP32-S3 display)
//
//  A soft wedge that sits on the desk by itself. The flush black front shows
//  only the screen; the screws are hidden behind it.
//
//  Parts (all fit a 100 x 105 mm bed, e.g. Entina Tina2S):
//    front_left / front_right : the front panel, printed face-down
//    body_left  / body_right  : the shell, printed on its side
//
//  Board size 120 x 70.2 mm is from the seller spec. The hole, USB and panel
//  positions were measured from photos: check them with calipers.
//
//  "Local" coords (screen plane): X right, Y up the screen, Z out of the screen,
//  origin at the centre of the front face, front surface at Z = 0.
// ===========================================================================

/* [Part] */
part = "preview"; // [front_left, front_right, body_left, body_right, pegs:Printed pegs and dowels, preview, body_world, front_world, glass_world]

/* [Board: check these] */
board   = [120.0, 70.2];
pcb_t   = 1.6;
panel_h = 4.0;            // the body was printed for this (do not change)
// Extra thickness of the touch screen. Measured "PCB front -> touch glass front" minus 4.0.
// Only the front panel changes; the printed body stays the same.
touch_extra = 1.5;
panel   = [105.5, 67.2];  // glass outline
active  = [95.04, 53.86]; // visible area
hole_in = [3.2, 3.7];     // hole centres from the left/right and top/bottom edges
usb_y   = 40.6;           // USB-C centre, from the board's bottom edge (left side)
board_off = [0, 0];       // move the board/window if needed

/* [Shape] */
W      = 126;   // width
H      = 78;    // front face height
tilt   = 15;    // screen leans back
t      = 10;    // depth of the straight front section
top_d  = 20;    // flat top behind the front
foot_d = 62;    // depth on the desk
R      = 10;    // back edge radius
wall   = 2;
front_depth = 6;   // the front panel is the first 6 mm (face + rim)
chamfer = 1;

/* [Printed pegs: replace the M3 screws, fit the holes already in the case] */
// tip that presses into the 2.5 mm pilot holes. The plate has 3 sizes to test
peg_tips  = [2.5, 2.6, 2.7];
single_tip = 2.6;   // tip size for the single-peg files

$fn = 64;

// ---------------------------------------------------------------------------
sa = sin(tilt); ca = cos(tilt);
Tx = H/2*sa;  Tz = H/2*ca + t*sa;               // local origin in world
module to_world() multmatrix([[0, sa, -ca, Tx], [-1, 0, 0, 0], [0, ca, sa, Tz], [0, 0, 0, 1]]) children();
module to_local() multmatrix([[0, -1, 0, 0], [sa, 0, ca, -(sa*Tx + ca*Tz)], [-ca, 0, sa, ca*Tx - sa*Tz], [0, 0, 0, 1]]) children();

c3 = [H*sa + t*ca + top_d, H*ca - R];   // top-back radius centre (world x, z)
c4 = [foot_d, R];                       // bottom-back radius centre

pcb_front = -wall - panel_h;
pcb_back  = pcb_front - pcb_t;
bc    = board_off;                       // board centre (local X, Y)
holes = [ for (sx = [-1, 1], sy = [-1, 1])
          [bc[0] + sx*(board[0]/2 - hole_in[0]), bc[1] + sy*(board[1]/2 - hole_in[1])] ];

// ---- solids ----------------------------------------------------------------
module back_cyl(c, r, len) translate([c[0], 0, c[1]]) rotate([90, 0, 0]) cylinder(r = r, h = len, center = true);

module outer() {
    hull() {
        to_world() hull() {
            translate([-W/2, -H/2, -t]) cube([W, H, t - chamfer]);
            translate([-W/2 + chamfer, -H/2 + chamfer, -chamfer - 0.01]) cube([W - 2*chamfer, H - 2*chamfer, chamfer + 0.01]);
        }
        for (c = [c3, c4]) {
            back_cyl(c, R, W - 2*chamfer);
            back_cyl(c, R - chamfer, W);
        }
    }
}
module inner() {
    hull() {
        to_world() translate([-W/2 + wall, -H/2 + wall, -t]) cube([W - 2*wall, H - 2*wall, t - wall]);
        for (c = [c3, c4]) back_cyl(c, R - wall, W - 2*wall);
    }
}
module front_zone() to_world() translate([-200, -200, -front_depth]) cube([400, 400, 400]);

// ---- front panel ------------------------------------------------------------
module front_base() {
    difference() {
        union() {
            intersection() { difference() { outer(); inner(); } front_zone(); }
            // pads that rest on the PCB ears (put double-sided tape on them)
            to_world() for (sx = [-1, 1])
                translate([bc[0] + sx*(panel[0]/2 + (board[0] - panel[0])/4) - 2.5, bc[1] - 10, pcb_front + 0.2])
                    cube([5, 20, -pcb_front - wall + 0.01]);
        }
        // screen window, 0.6 mm chamfer
        to_world() translate([bc[0], bc[1], 0]) hull() {
            translate([-active[0]/2 - 0.5, -active[1]/2 - 0.5, -wall - 1]) cube([active[0] + 1, active[1] + 1, wall + 0.4]);
            translate([-active[0]/2 - 1.1, -active[1]/2 - 1.1, -0.01]) cube([active[0] + 2.2, active[1] + 2.2, 0.02]);
        }
    }
}

// front panel moved forward by touch_extra, with the rim and pads made longer to match
module front() {
    d = touch_extra;
    to_world() translate([0, 0, d]) to_local() front_base();
    if (d > 0) to_world() {
        translate([-W/2, -H/2, -front_depth]) difference() {
            cube([W, H, d + 0.01]);
            translate([wall, wall, -1]) cube([W - 2*wall, H - 2*wall, d + 2]);
        }
        for (sx = [-1, 1])
            translate([bc[0] + sx*(panel[0]/2 + (board[0] - panel[0])/4) - 2.5, bc[1] - 10, pcb_front + 0.2])
                cube([5, 20, d + 0.02]);
    }
}

// ---- body -------------------------------------------------------------------
seam_pads = [[40, wall], [c3[0] - 6, H*ca - wall - 10]];   // [x, z bottom]
module body() {
    difference() {
        union() {
            difference() { outer(); inner(); front_zone(); }
            // brackets for the board's 4 corner holes
            intersection() {
                outer();
                to_world() for (h = holes)
                    translate([h[0] < 0 ? -W/2 : h[0] - 3.5, h[1] - 3.5, pcb_back - 10])
                        cube([W/2 - abs(h[0]) + 3.5, 7, 10]);
            }
            // pads for joining the two halves
            for (p = seam_pads) translate([p[0] - 5, -8, p[1] - 1]) cube([10, 16, 12]);
        }
        to_world() {
            for (h = holes) translate([h[0], h[1], pcb_back - 9]) cylinder(d = 2.5, h = 10);
            // USB-C on the left side
            translate([-W/2, bc[1] - board[1]/2 + usb_y, pcb_back - 1.7]) rotate([0, 90, 0])
                hull() for (d = [-3, 3]) translate([0, d, 0]) cylinder(d = 7.5, h = 4*wall, center = true);
        }
        // seam screw holes: clearance + head recess on the left half, pilot on the right
        for (p = seam_pads) translate([p[0], 0, p[1] + 5]) rotate([90, 0, 0]) {
            translate([0, 0, -10]) cylinder(d = 3.4, h = 10.01);
            translate([0, 0, -10]) cylinder(d = 6.2, h = 5);
            cylinder(d = 2.5, h = 9);
        }
        // hidden vents and rubber-foot recesses underneath
        for (i = [-4 : 4]) translate([22, i*10 - 1, -1]) cube([28, 2.2, wall + 2]);
        for (x = [14, foot_d - 2], y = [-W/2 + 12, W/2 - 12]) translate([x, y, -0.01]) cylinder(d = 10.5, h = 0.8);
    }
}

// ---- splitting & print orientation -----------------------------------------
dt = [5, 3.5, 6];   // dovetail length, neck, end
module dovetails(c) to_world() for (y = [1, -1])
    translate([0, bc[1] + y*(active[1]/2 + 0.5 + (H/2 - active[1]/2 - 0.5)/2), -wall - 0.01 + touch_extra])
        linear_extrude(wall + 0.02) polygon([[-0.01, -dt[1]/2 - c], [dt[0] + c, -dt[2]/2 - c], [dt[0] + c, dt[2]/2 + c], [-0.01, dt[1]/2 + c]]);
module left_zone()  to_world() translate([-300, -300, -300]) cube([300, 600, 600]);
module right_zone() to_world() translate([0, -300, -300]) cube([300, 600, 600]);

module front_half(left) {
    if (left) union() { intersection() { front(); left_zone(); } dovetails(0); }
    else difference() { intersection() { front(); right_zone(); } dovetails(0.15); }
}
module print_front(left) translate([0, 0, touch_extra]) mirror([0, 0, 1]) to_local() front_half(left);   // face on the bed

// ---- printed pegs (replace the M3 screws) -------------------------------------
// stepped pin lying on its side with a small flat, for strength and bed grip
// segs: list of [diameter, length] from the head end
module pin(segs, flat = 0.3) {
    a = min_d(segs)/2 - flat;          // flat cut this far below the axis
    translate([0, 0, a]) intersection() {
        rotate([0, 90, 0]) for (i = [0 : len(segs) - 1]) {   // pin axis along +X
            z = sum_len(segs, i);
            last = i == len(segs) - 1;
            translate([0, 0, z]) cylinder(d = segs[i][0], h = segs[i][1] - (last ? 0.5 : 0) + 0.01);
            if (last) translate([0, 0, z + segs[i][1] - 0.5]) cylinder(d1 = segs[i][0], d2 = segs[i][0] - 0.8, h = 0.5);
        }
        translate([-1, -20, -a]) cube([60, 40, 40]);   // keep everything above the flat
    }
}
function sum_len(s, n) = n == 0 ? 0 : s[n-1][1] + sum_len(s, n - 1);
function min_d(s) = min([ for (x = s) x[0] ]);

// board peg: head (under the front panel) | 3.0 through the 3.2 board hole | tip into bracket
module board_peg(tip) pin([[6, 1.5], [3.0, 1.6], [tip, 7]]);
// seam peg: head sits in the 6.2 recess | 3.2 through the left pad | tip into the right pad
module seam_peg(tip)  pin([[5.8, 4.5], [3.2, 5], [tip, 8]]);

module pegs_plate() {
    for (k = [0 : len(peg_tips) - 1]) translate([k*24, 0, 0]) {
        for (i = [0 : 3]) translate([0, i*8, 0]) board_peg(peg_tips[k]);   // 4 per size
        for (i = [0 : 1]) translate([0, 34 + i*8, 0]) seam_peg(peg_tips[k]); // 2 per size
    }
}

if      (part == "none") {}
else if (part == "pegs") pegs_plate();
else if (part == "board_peg") board_peg(single_tip);
else if (part == "seam_peg")  seam_peg(single_tip);
else if (part == "front_left")  print_front(true);
else if (part == "front_right") print_front(false);
else if (part == "body_left")   translate([0, 0, W/2]) rotate([-90, 0, 0]) intersection() { body(); translate([-50, 0, -50]) cube([300, 300, 300]); }
else if (part == "body_right")  translate([0, 0, W/2]) rotate([90, 0, 0])  intersection() { body(); translate([-50, -300, -50]) cube([300, 300, 300]); }
else if (part == "body_world")  body();
else if (part == "front_world") front();
else if (part == "glass_world") to_world() translate([bc[0] - panel[0]/2, bc[1] - panel[1]/2, pcb_front]) cube([panel[0], panel[1], panel_h + touch_extra - 0.02]);
else {
    color("WhiteSmoke") body();
    color([0.12, 0.12, 0.13]) front();
    to_world() color([0.03, 0.05, 0.09]) translate([bc[0] - panel[0]/2, bc[1] - panel[1]/2, pcb_front]) cube([panel[0], panel[1], panel_h + touch_extra - 0.02]);
}
