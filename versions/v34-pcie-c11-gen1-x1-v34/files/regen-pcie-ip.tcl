# Regenerates the pcie_s7 IP exactly as the original Gen1 x1 build (generate only, no synthesis).
create_project mcpu_gen1 C:/Users/<user>/MCPU-build/endpoint-ipgen -part xc7k325tffg676-2 -force
source <NAS>/MCPU_Project/pcie-mcpu-gen1-x1-v1/endpoint-generated/pcie-s7-generate-only.tcl
close_project
