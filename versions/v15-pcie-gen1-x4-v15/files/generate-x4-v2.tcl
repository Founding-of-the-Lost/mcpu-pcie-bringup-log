set root [file dirname [file normalize [info script]]]
create_project mcpu_x4 [file join $root endpoint-ipgen-v2] -part xc7k325tffg676-2
create_ip -vendor xilinx.com -name pcie_7x -module_name pcie_s7
set obj [get_ips pcie_s7]
set_property -dict [list CONFIG.Device_ID 7024 CONFIG.PCIe_Blk_Locn X0Y0 CONFIG.Link_Speed 2.5_GT/s CONFIG.Maximum_Link_Width X4 CONFIG.Enable_Lane_Reversal true CONFIG.Trgt_Link_Speed 4'h1 CONFIG.Ref_Clk_Freq 100_MHz CONFIG.User_Clk_Freq 125 CONFIG.Interface_Width 64_bit CONFIG.Max_Payload_Size 512_bytes CONFIG.Buf_Opt_BMA True CONFIG.Trans_Buf_Pipeline None CONFIG.Bar0_Enabled True CONFIG.Bar0_Type Memory CONFIG.Bar0_64bit False CONFIG.Bar0_Prefetchable False CONFIG.Bar0_Scale Kilobytes CONFIG.Bar0_Size 4 CONFIG.Legacy_Interrupt None CONFIG.IntX_Generation False CONFIG.MSI_64b False CONFIG.Multiple_Message_Capable 1_vector] $obj
foreach {key expected} {Maximum_Link_Width X4 Link_Speed 2.5_GT/s Ref_Clk_Freq 100_MHz User_Clk_Freq 125 Interface_Width 64_bit} {
 set actual [get_property CONFIG.$key $obj]
 if {$actual ne $expected} {error "Effective configuration mismatch: $key=$actual expected=$expected"}
}
report_property $obj -file [file join $root ip-properties-before-v2.txt]
generate_target all $obj
report_property $obj -file [file join $root ip-properties-after-v2.txt]
report_ip_status -file [file join $root ip-status-v2.txt]
puts "GEN1_X4_GENERATION_COMPLETE"
close_project

