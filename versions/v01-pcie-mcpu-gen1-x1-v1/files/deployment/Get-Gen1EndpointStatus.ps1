param([string]$OutFile)
$ErrorActionPreference='Stop'
function Read-Property($InstanceId,$Key) {
 $value=Get-PnpDeviceProperty -InstanceId $InstanceId -KeyName $Key -ErrorAction SilentlyContinue
 if($null -eq $value){return $null}
 return $value.Data
}
$devices=@(Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -match '^PCI\\VEN_10EE&DEV_7021(?:&|\\)'})
$rows=@(foreach($device in $devices){
 $speed=Read-Property $device.InstanceId 'DEVPKEY_PciDevice_CurrentLinkSpeed'
 $width=Read-Property $device.InstanceId 'DEVPKEY_PciDevice_CurrentLinkWidth'
 $problem=Read-Property $device.InstanceId 'DEVPKEY_Device_ProblemCode'
 [ordered]@{
  instance_id=$device.InstanceId
  name=$device.FriendlyName
  pnp_status=$device.Status
  problem_code=$problem
  current_link_speed_code=$speed
  current_link_width=$width
  expected_gen1_x1=($(if($null -eq $speed -or $null -eq $width){$null}else{[bool]($speed -eq 1 -and $width -eq 1)}))
  bus_number=(Read-Property $device.InstanceId 'DEVPKEY_Device_BusNumber')
  address=(Read-Property $device.InstanceId 'DEVPKEY_Device_Address')
 }
})
$result=[ordered]@{
 scope='Read-only Windows PnP enumeration/link metadata; does not test BAR access, DMA or MCPU execution'
 observed_utc=[DateTime]::UtcNow.ToString('o')
 endpoint_count=$devices.Count
 endpoints=$rows
 note='Missing properties remain null. Driver problem code28 can occur before a driver is installed. No driver installation or device reset is performed.'
}
$json=$result | ConvertTo-Json -Depth 6
if($OutFile){[IO.File]::WriteAllText($OutFile,$json,(New-Object Text.UTF8Encoding($false)))}
$json
