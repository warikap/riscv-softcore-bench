# Utilization and timing reports of a routed design (read only).
#
#   vivado -mode batch -source tools/util_report.tcl -tclargs <routed.dcp> <tag>
#
# Writes <tag>_util.rpt, <tag>_util_hier.rpt (hierarchy depth 4, e.g. the
# CPU cell), <tag>_timing.rpt and <tag>_clocks.rpt to the current directory.
set dcp [lindex $argv 0]
set tag [lindex $argv 1]
open_checkpoint $dcp
report_utilization -file ${tag}_util.rpt
report_utilization -hierarchical -hierarchical_depth 4 -file ${tag}_util_hier.rpt
report_timing_summary -no_detailed_paths -file ${tag}_timing.rpt
report_clocks -file ${tag}_clocks.rpt
exit
