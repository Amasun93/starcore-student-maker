/*
  星核板学生规则外壳 v1.0.0（自包含）
  默认打印：Bambu Lab X1C / 0.4 mm / Generic PETG / 0.20 mm
  坐标：盒体中心为 XY 原点，Z 向上，单位 mm。
  星核板代理使用保守包络；四孔位置来自星核板机械资料。
*/

/* [输出] */
part = "assembled"; // [assembled,base,lid,lid_print,fit_check,hole_check,tolerance_coupon]

/* [盒体] */
outer_width = 145;
outer_depth = 130;
base_height = 32;
wall = 2.0;
floor_thickness = 2.0;
corner_radius = 6;

/* [上盖与 PETG 公差] */
lid_thickness = 3.0;
lid_lip_height = 4.0;
lid_lip_wall = 1.2;
fit_clearance_per_side = 0.25;
opening_clearance_per_side = 0.40;

/* [M3 试验尺寸] */
module_mount_hole_mode = "self_tap"; // [self_tap,clearance,custom]
m3_self_tap_pilot_diameter = 2.80;
m3_free_clearance_diameter = 3.60;
custom_mount_hole_diameter = 3.20;
module_lid_through_diameter = 3.60;

/* [星核板安装] */
starcore_mount = true;
starcore_x = 0;
starcore_y = 20;
starcore_rotation = 0;
starcore_board_width = 90.021;
starcore_board_depth = 61.511;
starcore_board_thickness = 1.625;
starcore_board_center_y_from_mount = -4.744834;
starcore_mount_pitch_x = 80;
starcore_mount_pitch_y = 42;
starcore_pcb_hole_diameter = 4.25;
starcore_locator_outer_diameter = 5.56;
starcore_locator_shank_diameter = 4.09;
starcore_locator_bore_diameter = 2.46;
starcore_locator_height = 8.53;
starcore_locator_depth_into_pcb = 1.53;
starcore_standoff_outer_diameter = 8.0;
starcore_standoff_height = 5.0;
starcore_screw_path_diameter = 2.80;
starcore_fastener_status = "UNVERIFIED_WITH_BLUE_LOCATOR";
fit_check_explode_height = 8;

/* [模块安装柱 1] */
module1_type = "long"; // [none,small,long,custom]
module1_mount_surface = "lid"; // [base,lid]
module1_x = -32;
module1_y = -36;
module1_rotation = 0;
module1_pitch_x = 45;
module1_pitch_y = 20;
module1_width = 55;
module1_depth = 30;

/* [模块安装柱 2] */
module2_type = "small"; // [none,small,long,custom]
module2_mount_surface = "lid"; // [base,lid]
module2_x = 30;
module2_y = -36;
module2_rotation = 0;
module2_pitch_x = 20;
module2_pitch_y = 20;
module2_width = 30;
module2_depth = 30;

/* [模块安装柱 3] */
module3_type = "none"; // [none,small,long,custom]
module3_mount_surface = "base"; // [base,lid]
module3_x = 48;
module3_y = -38;
module3_rotation = 0;
module3_pitch_x = 20;
module3_pitch_y = 20;
module3_width = 30;
module3_depth = 30;

/* [模块安装柱 4] */
module4_type = "none"; // [none,small,long,custom]
module4_mount_surface = "base"; // [base,lid]
module4_x = 0;
module4_y = 0;
module4_rotation = 0;
module4_pitch_x = 20;
module4_pitch_y = 20;
module4_width = 30;
module4_depth = 30;

/* [顶盖开孔 1] */
opening1_type = "rect"; // [none,round,rect,slot]
opening1_x = -32;
opening1_y = -36;
opening1_rotation = 0;
opening1_width = 37;
opening1_depth = 25;
opening1_clearance_per_side = -1; // -1 使用全局每侧公差

/* [顶盖开孔 2] */
opening2_type = "round"; // [none,round,rect,slot]
opening2_x = 17.2375; // 超声波左探头：模块中心 30 - 25.525/2
opening2_y = -36;
opening2_rotation = 0;
opening2_width = 15.8;
opening2_depth = 15.8;
opening2_clearance_per_side = -1;

/* [顶盖开孔 3] */
opening3_type = "round"; // [none,round,rect,slot]
opening3_x = 42.7625; // 超声波右探头：模块中心 30 + 25.525/2
opening3_y = -36;
opening3_rotation = 0;
opening3_width = 15.8;
opening3_depth = 15.8;
opening3_clearance_per_side = -1;

/* [顶盖开孔 4] */
opening4_type = "none"; // [none,round,rect,slot]
opening4_x = 0;
opening4_y = 0;
opening4_rotation = 0;
opening4_width = 12;
opening4_depth = 12;
opening4_clearance_per_side = -1;

/* [侧壁开孔 1] */
side_opening1_face = "back"; // [none,front,back,left,right]
side_opening1_position = -27;
side_opening1_z = 10.3;
side_opening1_width = 12;
side_opening1_height = 7;
side_opening1_clearance_per_side = -1;

/* [侧壁开孔 2] */
side_opening2_face = "none"; // [none,front,back,left,right]
side_opening2_position = 0;
side_opening2_z = 14;
side_opening2_width = 12;
side_opening2_height = 8;
side_opening2_clearance_per_side = -1;

/* [项目名称] */
project_name = "STARCORE"; // 中文显示方框时改用英文或拼音
text_mode = "engrave"; // [none,emboss,engrave]
text_x = 30;
text_y = 40;
text_rotation = 0;
text_size = 8;
text_depth = 0.6;
text_font = "sans"; // 本机有中文字体时可改为 Microsoft YaHei

/* [盒盖螺丝] */
case_fasteners = true;
case_fastener_inset_x = 10;
case_fastener_inset_y = 10;
case_post_outer_diameter = 8;
case_post_pilot_diameter = 2.80;
case_lid_through_diameter = 3.60;
case_screw_head_diameter = 6.50;
case_screw_head_depth = 1.60;

/* [质量] */
$fn = 48;
epsilon = 0.02;

function selected_clearance(v) = v < 0 ? opening_clearance_per_side : v;
function mount_pilot_diameter() =
    module_mount_hole_mode == "self_tap" ? m3_self_tap_pilot_diameter :
    module_mount_hole_mode == "clearance" ? m3_free_clearance_diameter :
    custom_mount_hole_diameter;

// 规则板件的二维包络检查。它用于阻止明显重叠和越界，不能代替
// 接插件高度、线束弯曲半径和舵机运动范围的实物检查。
function proxy_width(kind, custom_width) =
    kind == "small" ? 30 : kind == "long" ? 55 : custom_width;
function proxy_depth(kind, custom_depth) =
    kind == "small" ? 30 : kind == "long" ? 30 : custom_depth;
function aabb_half_x(w, d, rotation) =
    (abs(cos(rotation))*w + abs(sin(rotation))*d) / 2;
function aabb_half_y(w, d, rotation) =
    (abs(sin(rotation))*w + abs(cos(rotation))*d) / 2;
function rects_overlap(ax, ay, aw, ad, ar, bx, by, bw, bd, br) =
    abs(ax-bx) < aabb_half_x(aw,ad,ar) + aabb_half_x(bw,bd,br) &&
    abs(ay-by) < aabb_half_y(aw,ad,ar) + aabb_half_y(bw,bd,br);
function rect_inside(cx, cy, w, d, rotation) =
    abs(cx) + aabb_half_x(w,d,rotation) <= outer_width/2-wall &&
    abs(cy) + aabb_half_y(w,d,rotation) <= outer_depth/2-wall;

starcore_proxy_x = starcore_x
    - starcore_board_center_y_from_mount * sin(starcore_rotation);
starcore_proxy_y = starcore_y
    + starcore_board_center_y_from_mount * cos(starcore_rotation);
m1w = proxy_width(module1_type,module1_width);
m1d = proxy_depth(module1_type,module1_depth);
m2w = proxy_width(module2_type,module2_width);
m2d = proxy_depth(module2_type,module2_depth);
m3w = proxy_width(module3_type,module3_width);
m3d = proxy_depth(module3_type,module3_depth);
m4w = proxy_width(module4_type,module4_width);
m4d = proxy_depth(module4_type,module4_depth);

assert(wall >= 1.2, "wall must be at least 1.2 mm");
assert(lid_thickness - case_screw_head_depth >= 1.0,
       "lid needs at least 1.0 mm below the screw head recess");
assert(fit_clearance_per_side >= 0, "fit clearance cannot be negative");
assert(opening_clearance_per_side >= 0, "opening clearance cannot be negative");
assert(lid_lip_wall > 0 && lid_lip_height > 0, "lid lip dimensions must be positive");
assert(!starcore_mount || rect_inside(
           starcore_proxy_x,starcore_proxy_y,
           starcore_board_width,starcore_board_depth,starcore_rotation),
       "starcore exceeds inner shell");
assert(module1_type == "none" || rect_inside(module1_x,module1_y,m1w,m1d,module1_rotation),
       "module1 exceeds inner shell");
assert(module2_type == "none" || rect_inside(module2_x,module2_y,m2w,m2d,module2_rotation),
       "module2 exceeds inner shell");
assert(module3_type == "none" || rect_inside(module3_x,module3_y,m3w,m3d,module3_rotation),
       "module3 exceeds inner shell");
assert(module4_type == "none" || rect_inside(module4_x,module4_y,m4w,m4d,module4_rotation),
       "module4 exceeds inner shell");

assert(!starcore_mount || module1_type == "none" || !rects_overlap(
           starcore_proxy_x,starcore_proxy_y,starcore_board_width,starcore_board_depth,starcore_rotation,
           module1_x,module1_y,m1w,m1d,module1_rotation),
       "starcore overlaps module1");
assert(!starcore_mount || module2_type == "none" || !rects_overlap(
           starcore_proxy_x,starcore_proxy_y,starcore_board_width,starcore_board_depth,starcore_rotation,
           module2_x,module2_y,m2w,m2d,module2_rotation),
       "starcore overlaps module2");
assert(!starcore_mount || module3_type == "none" || !rects_overlap(
           starcore_proxy_x,starcore_proxy_y,starcore_board_width,starcore_board_depth,starcore_rotation,
           module3_x,module3_y,m3w,m3d,module3_rotation),
       "starcore overlaps module3");
assert(!starcore_mount || module4_type == "none" || !rects_overlap(
           starcore_proxy_x,starcore_proxy_y,starcore_board_width,starcore_board_depth,starcore_rotation,
           module4_x,module4_y,m4w,m4d,module4_rotation),
       "starcore overlaps module4");
assert(module1_type == "none" || module2_type == "none" || !rects_overlap(
           module1_x,module1_y,m1w,m1d,module1_rotation,
           module2_x,module2_y,m2w,m2d,module2_rotation),
       "module1 overlaps module2");
assert(module1_type == "none" || module3_type == "none" || !rects_overlap(
           module1_x,module1_y,m1w,m1d,module1_rotation,
           module3_x,module3_y,m3w,m3d,module3_rotation),
       "module1 overlaps module3");
assert(module1_type == "none" || module4_type == "none" || !rects_overlap(
           module1_x,module1_y,m1w,m1d,module1_rotation,
           module4_x,module4_y,m4w,m4d,module4_rotation),
       "module1 overlaps module4");
assert(module2_type == "none" || module3_type == "none" || !rects_overlap(
           module2_x,module2_y,m2w,m2d,module2_rotation,
           module3_x,module3_y,m3w,m3d,module3_rotation),
       "module2 overlaps module3");
assert(module2_type == "none" || module4_type == "none" || !rects_overlap(
           module2_x,module2_y,m2w,m2d,module2_rotation,
           module4_x,module4_y,m4w,m4d,module4_rotation),
       "module2 overlaps module4");
assert(module3_type == "none" || module4_type == "none" || !rects_overlap(
           module3_x,module3_y,m3w,m3d,module3_rotation,
           module4_x,module4_y,m4w,m4d,module4_rotation),
       "module3 overlaps module4");

module rounded_prism(w, d, h, r) {
    rr = min(r, min(w, d)/2 - 0.01);
    linear_extrude(height=h)
        offset(r=rr) square([w-2*rr, d-2*rr], center=true);
}

module post(outer_d, inner_d, h) {
    difference() {
        cylinder(d=outer_d, h=h);
        translate([0,0,-epsilon]) cylinder(d=inner_d, h=h+2*epsilon);
    }
}

module starcore_hole_positions(z=0) {
    translate([starcore_x, starcore_y, z])
        rotate([0,0,starcore_rotation])
            for (x=[-starcore_mount_pitch_x/2, starcore_mount_pitch_x/2],
                 y=[-starcore_mount_pitch_y/2, starcore_mount_pitch_y/2])
                translate([x,y,0]) children();
}

module starcore_posts() {
    if (starcore_mount)
        starcore_hole_positions(floor_thickness)
            post(starcore_standoff_outer_diameter,
                 starcore_screw_path_diameter,
                 starcore_standoff_height);
}

module module_pattern(surface, kind, cx, cy, rotation, custom_px, custom_py) {
    if (surface == "base" && kind != "none") {
        px = custom_px;
        py = custom_py;
        translate([cx,cy,floor_thickness]) rotate([0,0,rotation])
            for (x=[-px/2,px/2], y=[-py/2,py/2])
                translate([x,y,0]) post(7, mount_pilot_diameter(), 5);
    }
}

module module_lid_mount_holes(surface, kind, cx, cy, rotation, pitch_x, pitch_y) {
    if (surface == "lid" && kind != "none")
        translate([cx,cy,(lid_thickness-lid_lip_height)/2]) rotate([0,0,rotation])
            for (x=[-pitch_x/2,pitch_x/2], y=[-pitch_y/2,pitch_y/2])
                translate([x,y,0])
                    cylinder(d=module_lid_through_diameter,
                             h=lid_thickness+lid_lip_height+2*epsilon,
                             center=true);
}

module case_fastener_positions(z=0) {
    for (x=[-(outer_width/2-case_fastener_inset_x), outer_width/2-case_fastener_inset_x],
         y=[-(outer_depth/2-case_fastener_inset_y), outer_depth/2-case_fastener_inset_y])
        translate([x,y,z]) children();
}

module case_posts() {
    if (case_fasteners)
        case_fastener_positions(floor_thickness)
            post(case_post_outer_diameter, case_post_pilot_diameter,
                 base_height-floor_thickness);
}

module side_opening(face, position, z, width, height, clearance) {
    c = selected_clearance(clearance);
    cw = width + 2*c;
    ch = height + 2*c;
    if (face == "front")
        translate([position,-outer_depth/2+wall/2,z])
            cube([cw,wall+2*epsilon,ch], center=true);
    else if (face == "back")
        translate([position,outer_depth/2-wall/2,z])
            cube([cw,wall+2*epsilon,ch], center=true);
    else if (face == "left")
        translate([-outer_width/2+wall/2,position,z])
            cube([wall+2*epsilon,cw,ch], center=true);
    else if (face == "right")
        translate([outer_width/2-wall/2,position,z])
            cube([wall+2*epsilon,cw,ch], center=true);
}

module base_raw() {
    union() {
        difference() {
            rounded_prism(outer_width, outer_depth, base_height, corner_radius);
            translate([0,0,floor_thickness])
                rounded_prism(outer_width-2*wall, outer_depth-2*wall,
                              base_height-floor_thickness+epsilon,
                              max(corner_radius-wall,0.5));
        }
        starcore_posts();
        module_pattern(module1_mount_surface,module1_type,module1_x,module1_y,module1_rotation,module1_pitch_x,module1_pitch_y);
        module_pattern(module2_mount_surface,module2_type,module2_x,module2_y,module2_rotation,module2_pitch_x,module2_pitch_y);
        module_pattern(module3_mount_surface,module3_type,module3_x,module3_y,module3_rotation,module3_pitch_x,module3_pitch_y);
        module_pattern(module4_mount_surface,module4_type,module4_x,module4_y,module4_rotation,module4_pitch_x,module4_pitch_y);
        case_posts();
    }
}

module base() {
    difference() {
        base_raw();
        side_opening(side_opening1_face,side_opening1_position,side_opening1_z,
                     side_opening1_width,side_opening1_height,side_opening1_clearance_per_side);
        side_opening(side_opening2_face,side_opening2_position,side_opening2_z,
                     side_opening2_width,side_opening2_height,side_opening2_clearance_per_side);
    }
}

module opening_shape(kind,w,d,h) {
    if (kind == "round") cylinder(d=w,h=h,center=true);
    else if (kind == "rect") cube([w,d,h],center=true);
    else if (kind == "slot") {
        run = max(w-d,0);
        hull() for (x=[-run/2,run/2]) translate([x,0,0]) cylinder(d=d,h=h,center=true);
    }
}

module lid_opening(kind,x,y,rotation,w,d,clearance) {
    if (kind != "none") {
        c = selected_clearance(clearance);
        translate([x,y,(lid_thickness-lid_lip_height)/2]) rotate([0,0,rotation])
            opening_shape(kind,w+2*c,d+2*c,lid_thickness+lid_lip_height+2*epsilon);
    }
}

module project_text(h) {
    translate([text_x,text_y,0]) rotate([0,0,text_rotation])
        linear_extrude(height=h)
            text(project_name,size=text_size,font=text_font,halign="center",valign="center");
}

module lid_raw() {
    lip_w = outer_width - 2*(wall+fit_clearance_per_side);
    lip_d = outer_depth - 2*(wall+fit_clearance_per_side);
    union() {
        rounded_prism(outer_width,outer_depth,lid_thickness,corner_radius);
        translate([0,0,-lid_lip_height])
            difference() {
                rounded_prism(lip_w,lip_d,lid_lip_height,
                              max(corner_radius-wall-fit_clearance_per_side,0.5));
                translate([0,0,-epsilon])
                    rounded_prism(lip_w-2*lid_lip_wall,lip_d-2*lid_lip_wall,
                                  lid_lip_height+2*epsilon,
                                  max(corner_radius-wall-fit_clearance_per_side-lid_lip_wall,0.5));
            }
    }
}

module lid_fastener_cuts() {
    if (case_fasteners)
        case_fastener_positions(-lid_lip_height-epsilon) {
            cylinder(d=case_lid_through_diameter,
                     h=lid_lip_height+lid_thickness+2*epsilon);
            translate([0,0,lid_lip_height+lid_thickness-case_screw_head_depth])
                cylinder(d=case_screw_head_diameter,h=case_screw_head_depth+2*epsilon);
        }
}

module lid() {
    difference() {
        lid_raw();
        lid_opening(opening1_type,opening1_x,opening1_y,opening1_rotation,opening1_width,opening1_depth,opening1_clearance_per_side);
        lid_opening(opening2_type,opening2_x,opening2_y,opening2_rotation,opening2_width,opening2_depth,opening2_clearance_per_side);
        lid_opening(opening3_type,opening3_x,opening3_y,opening3_rotation,opening3_width,opening3_depth,opening3_clearance_per_side);
        lid_opening(opening4_type,opening4_x,opening4_y,opening4_rotation,opening4_width,opening4_depth,opening4_clearance_per_side);
        module_lid_mount_holes(module1_mount_surface,module1_type,module1_x,module1_y,module1_rotation,module1_pitch_x,module1_pitch_y);
        module_lid_mount_holes(module2_mount_surface,module2_type,module2_x,module2_y,module2_rotation,module2_pitch_x,module2_pitch_y);
        module_lid_mount_holes(module3_mount_surface,module3_type,module3_x,module3_y,module3_rotation,module3_pitch_x,module3_pitch_y);
        module_lid_mount_holes(module4_mount_surface,module4_type,module4_x,module4_y,module4_rotation,module4_pitch_x,module4_pitch_y);
        lid_fastener_cuts();
        if (text_mode == "engrave" && project_name != "")
            translate([0,0,lid_thickness-text_depth]) project_text(text_depth+epsilon);
    }
    if (text_mode == "emboss" && project_name != "")
        translate([0,0,lid_thickness-epsilon]) project_text(text_depth+epsilon);
}

module starcore_board_preview(explode=0) {
    z0 = floor_thickness + starcore_standoff_height + explode;
    translate([starcore_x,starcore_y,z0]) rotate([0,0,starcore_rotation])
        translate([0,starcore_board_center_y_from_mount,0])
            color([0.05,0.20,0.10,0.82])
                difference() {
                    translate([0,0,starcore_board_thickness/2])
                        rounded_prism(starcore_board_width,starcore_board_depth,
                                      starcore_board_thickness,3);
                    for (x=[-starcore_mount_pitch_x/2,starcore_mount_pitch_x/2],
                         y=[-starcore_mount_pitch_y/2-starcore_board_center_y_from_mount,
                            starcore_mount_pitch_y/2-starcore_board_center_y_from_mount])
                        translate([x,y,-epsilon])
                            cylinder(d=starcore_pcb_hole_diameter,
                                     h=starcore_board_thickness+2*epsilon);
                }
}

module starcore_locator_preview(explode=0) {
    z0 = floor_thickness + starcore_standoff_height + explode
         + starcore_board_thickness - starcore_locator_depth_into_pcb;
    color("DodgerBlue") starcore_hole_positions(z0)
        difference() {
            union() {
                cylinder(d=starcore_locator_shank_diameter,
                         h=starcore_locator_depth_into_pcb);
                translate([0,0,starcore_locator_depth_into_pcb])
                    cylinder(d=starcore_locator_outer_diameter,
                             h=starcore_locator_height-starcore_locator_depth_into_pcb);
            }
            translate([0,0,-epsilon])
                cylinder(d=starcore_locator_bore_diameter,h=starcore_locator_height+2*epsilon);
        }
}

module screw_axes(explode=0) {
    color("Silver") starcore_hole_positions(floor_thickness)
        cylinder(d=1.8,h=starcore_standoff_height+explode+starcore_board_thickness+6);
}

module module_preview(kind,cx,cy,rotation,w,d,explode=0) {
    if (kind != "none") {
        pw = kind == "small" ? 30 : kind == "long" ? 55 : w;
        pd = kind == "small" ? 30 : kind == "long" ? 30 : d;
        color([0.10,0.35,0.60,0.65])
            translate([cx,cy,floor_thickness+5+explode]) rotate([0,0,rotation])
                translate([0,0,0.8]) cube([pw,pd,1.6],center=true);
    }
}

module fit_preview(show_locators=true) {
    color("LightSteelBlue") base();
    screw_axes(fit_check_explode_height);
    starcore_board_preview(fit_check_explode_height);
    if (show_locators) starcore_locator_preview(fit_check_explode_height);
    module_preview(module1_type,module1_x,module1_y,module1_rotation,module1_width,module1_depth,fit_check_explode_height);
    module_preview(module2_type,module2_x,module2_y,module2_rotation,module2_width,module2_depth,fit_check_explode_height);
    module_preview(module3_type,module3_x,module3_y,module3_rotation,module3_width,module3_depth,fit_check_explode_height);
    module_preview(module4_type,module4_x,module4_y,module4_rotation,module4_width,module4_depth,fit_check_explode_height);
}

module tolerance_coupon() {
    hole_sizes = [2.6,2.8,3.0,3.2,3.4,3.6,4.0,4.25];
    difference() {
        rounded_prism(86,22,3,2);
        for (i=[0:len(hole_sizes)-1])
            translate([-35+i*10,0,-epsilon])
                cylinder(d=hole_sizes[i],h=3+2*epsilon);
    }
}

if (part == "base") base();
else if (part == "lid") lid();
else if (part == "lid_print")
    translate([0,0,lid_thickness]) rotate([180,0,0]) lid();
else if (part == "fit_check") fit_preview(true);
else if (part == "hole_check") fit_preview(false);
else if (part == "tolerance_coupon") tolerance_coupon();
else {
    color("LightSteelBlue") base();
    translate([0,0,base_height]) color("Orange") lid();
}
