set root [file dirname [file normalize [info script]]]
set project_dir [file join $root gtwizard-project-v3]
if {[file exists $project_dir]} { error "Refusing to overwrite existing feasibility project" }
create_project mcpu_gtx_prbs_feasibility $project_dir -part xc7k325tffg676-2
set_property target_language Verilog [current_project]
create_ip -name gtwizard -vendor xilinx.com -library ip -version 3.6 -module_name mcpu_gtx_prbs
set obj [get_ips mcpu_gtx_prbs]
# create_ip selects physical GT0 by default. Select GT3 first, then clear GT0.
set_property CONFIG.gt3_val true $obj
set_property CONFIG.gt0_val false $obj
set_property -dict [list \
 CONFIG.gt3_val true \
 CONFIG.gt_val_tx_pll CPLL CONFIG.gt_val_rx_pll CPLL \
 CONFIG.gt3_val_tx_refclk REFCLK0_Q1 CONFIG.gt3_val_rx_refclk REFCLK0_Q1 \
 CONFIG.gt0_val_protocol_file Start_from_scratch \
 CONFIG.identical_val_tx_line_rate 2.500 CONFIG.identical_val_rx_line_rate 2.500 \
 CONFIG.gt0_val_tx_reference_clock 156.250 CONFIG.gt0_val_rx_reference_clock 156.250 \
 CONFIG.gt0_val_tx_data_width 20 CONFIG.gt0_val_rx_data_width 20 \
 CONFIG.gt0_val_tx_int_datawidth 20 CONFIG.gt0_val_rx_int_datawidth 20 \
 CONFIG.gt0_val_encoding None CONFIG.gt0_val_decoding None \
 CONFIG.gt0_val_txbuf_en true CONFIG.gt0_val_rxbuf_en true \
 CONFIG.gt0_val_txusrclk TXOUTCLK CONFIG.gt0_val_rxusrclk TXOUTCLK \
 CONFIG.gt0_val_pcs_pcie_en false \
 CONFIG.gt_val_drp true CONFIG.gt0_val_drp true \
 CONFIG.gt_val_drp_clock 50 CONFIG.gt0_val_drp_clock 50 \
 CONFIG.gt0_val_prbs_detector true \
 CONFIG.gt0_val_port_txprbssel true CONFIG.gt0_val_port_txprbsforceerr true \
 CONFIG.gt0_val_port_loopback true \
 CONFIG.gt0_val_port_txinhibit true CONFIG.gt0_val_port_txelecidle true \
 CONFIG.gt0_val_port_rxvalid true CONFIG.gt0_val_port_rxelecidle true \
 CONFIG.gt0_val_port_txoutclk true CONFIG.gt0_val_port_rxoutclk true \
 CONFIG.gt0_usesharedlogic 1] $obj
report_property -all $obj -file [file join $root effective-properties-before-generation-v3.txt]
puts "FEASIBILITY_VIVADO_VERSION [version -short]"
puts "FEASIBILITY_IP_VERSION [get_property IPDEF $obj]"
foreach key {identical_val_tx_line_rate identical_val_rx_line_rate gt3_val gt3_val_tx_refclk gt3_val_rx_refclk gt0_val_tx_line_rate gt0_val_rx_line_rate gt0_val_tx_reference_clock gt0_val_rx_reference_clock gt0_val_tx_data_width gt0_val_rx_data_width gt0_val_encoding gt0_val_decoding gt_val_tx_pll gt_val_rx_pll} {
 puts "FEASIBILITY_CONFIG $key [get_property CONFIG.$key $obj]"
}
foreach rate_key {gt0_val_tx_line_rate gt0_val_rx_line_rate} {
 if {abs(double([get_property CONFIG.$rate_key $obj]) - 2.5) > 0.000001} { error "Effective $rate_key is not 2.5; refusing generation" }
}
foreach reference_key {gt0_val_tx_reference_clock gt0_val_rx_reference_clock} {
 if {abs(double([get_property CONFIG.$reference_key $obj]) - 156.25) > 0.000001} { error "Effective $reference_key is not 156.25; refusing generation" }
}
if {[get_property CONFIG.gt3_val_tx_refclk $obj] ne "REFCLK0_Q1" || [get_property CONFIG.gt3_val_rx_refclk $obj] ne "REFCLK0_Q1"} { error "Unexpected reference source" }
set enabled_channels {}
for {set channel 0} {$channel < 48} {incr channel} {
 if {[get_property CONFIG.gt${channel}_val $obj] eq "true"} { lappend enabled_channels $channel }
}
puts "FEASIBILITY_ENABLED_CHANNELS $enabled_channels"
if {$enabled_channels ne "3"} { error "Unexpected active physical channels; refusing generation" }
foreach required_port {gt0_val_prbs_detector gt0_val_port_txprbssel gt0_val_port_txprbsforceerr gt0_val_port_loopback gt0_val_port_txinhibit gt0_val_port_txelecidle} {
 if {[get_property CONFIG.$required_port $obj] ne "true"} { error "Missing required control port $required_port" }
}
generate_target all $obj
report_property -all $obj -file [file join $root effective-properties-after-generation-v3.txt]
puts "Provenance retained in generated XCI and effective property reports"
report_ip_status -file [file join $root ip-status-v3.txt]
puts "PRBS_FEASIBILITY_IP_GENERATION_COMPLETE"
close_project
