/* StarCore classroom module panel interfaces v1.0.0; units: mm. */
student_interface_hole_diameter = 3.60;       // X1C / 0.4 / PETG start value.
student_interface_clearance_per_side = 0.40; // Calibrate before final print.

module four_mount_holes(pitch_x, pitch_y, hole_diameter=student_interface_hole_diameter, cut_height=10) {
    assert(pitch_x > 0 && pitch_y > 0 && hole_diameter > 0);
    for (x=[-pitch_x/2,pitch_x/2], y=[-pitch_y/2,pitch_y/2])
        translate([x,y,0]) cylinder(d=hole_diameter,h=cut_height,center=true,$fn=48);
}

module mp3_idmd_0002_panel_cutout(speaker_diameter=23,
        clearance_per_side=student_interface_clearance_per_side,
        hole_diameter=student_interface_hole_diameter, cut_height=10) {
    assert(speaker_diameter > 0);
    union() {
        cylinder(d=speaker_diameter+2*clearance_per_side,
                 h=cut_height,center=true,$fn=64);
        four_mount_holes(45,20,hole_diameter,cut_height);
    }
}

module oled_idmd_0021_panel_cutout(window_width=37, window_height=25,
        clearance_per_side=student_interface_clearance_per_side,
        hole_diameter=student_interface_hole_diameter, cut_height=10) {
    assert(window_width > 0 && window_height > 0);
    union() {
        cube([window_width+2*clearance_per_side,
              window_height+2*clearance_per_side,cut_height],center=true);
        four_mount_holes(45,20,hole_diameter,cut_height);
    }
}

module ultrasonic_idms_0009_panel_cutout(probe_diameter=15.8,
        probe_center_spacing=25.525,
        clearance_per_side=student_interface_clearance_per_side,
        hole_diameter=student_interface_hole_diameter, cut_height=10) {
    assert(probe_diameter > 0 && probe_center_spacing > 0);
    union() {
        for (x=[-probe_center_spacing/2,probe_center_spacing/2])
            translate([x,0,0]) cylinder(d=probe_diameter+2*clearance_per_side,
                                       h=cut_height,center=true,$fn=64);
        four_mount_holes(45,20,hole_diameter,cut_height);
    }
}

module dht11_idms_0008_panel_cutout(window_width=17, window_height=14,
        window_center=[0,0.239],
        clearance_per_side=student_interface_clearance_per_side,
        hole_diameter=student_interface_hole_diameter, cut_height=10) {
    union() {
        translate([window_center[0],window_center[1],0])
            cube([window_width+2*clearance_per_side,
                  window_height+2*clearance_per_side,cut_height],center=true);
        four_mount_holes(20,20,hole_diameter,cut_height);
    }
}
