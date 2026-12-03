set ::env(RETIME) 1
set ::env(CG) 0
set ::env(FLAT) 0
puts "DRIVER: RETIME=$::env(RETIME) CG=$::env(CG) FLAT=$::env(FLAT)"
source scripts/genus.tcl
