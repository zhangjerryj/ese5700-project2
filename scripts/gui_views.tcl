# ESE 5700 Project 2 -- views for the Part 2 report screenshots (Innovus GUI).
# From the repo top:  innovus -log out/gui     then at the innovus> prompt:
#   source scripts/gui_views.tcl
#   view_floorplan      whole die after floorplan: pins, ring, stripes
#   view_corner         zoom on the North-West corner: pins + ring
#   view_grid           zoom on one stripe crossing a few rows: rails + vias
#   view_place          whole die after placement
#   view_modules        colour the placed cells by submodule (after view_place)
#   view_fit            zoom back out to the whole die

proc _load {stage} {
  catch {freeDesign}
  restoreDesign out/db/$stage.enc.dat cmac_top
  fit
}
proc view_floorplan {} { _load floorplan }
proc view_place     {} { _load place }
proc view_fit       {} { fit }
proc view_corner    {} { zoomBox 0 150 50 200 }
proc view_grid      {} { zoomBox 24 95 48 107 }

# highlight colours 1..6: mac_0, mac_1, mac_2, mac_3, active, rt_out
proc view_modules {} {
  set i 1
  foreach m {u_core/u_mac_0 u_core/u_mac_1 u_core/u_mac_2 u_core/u_mac_3 u_core/u_active u_core/u_rt_out} {
    set insts [dbGet -p top.insts.name $m/*]
    if {[catch {highlight $insts -index $i} err]} { puts "highlight $m failed: $err" } else {
      puts [format "colour %d = %-16s %5d cells" $i $m [llength $insts]]
    }
    incr i
  }
}
puts "gui_views loaded: view_floorplan view_corner view_grid view_place view_modules view_fit"
