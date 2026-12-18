$ErrorActionPreference='Stop'
$evidenceProjectRoot=Split-Path -Parent $MyInvocation.MyCommand.Path
$root=Join-Path $evidenceProjectRoot ('capture-'+[DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffffffZ'))
New-Item -ItemType Directory -Path $root -ErrorAction Stop | Out-Null
$boot=(Get-CimInstance Win32_OperatingSystem).LastBootUpTime
function Save-Json($value,$name){ ConvertTo-Json -InputObject $value -Depth 12 | Set-Content -LiteralPath (Join-Path $root $name) -Encoding UTF8 }
$all=@(Get-PnpDevice -PresentOnly)
$pci=@($all | Where-Object {$_.InstanceId -like 'PCI\*'})
$records=@()
foreach($d in $pci){
 $properties=@(Get-PnpDeviceProperty -InstanceId $d.InstanceId | Where-Object { $_.KeyName -match '^DEVPKEY_PciDevice_' -or $_.KeyName -in @('DEVPKEY_Device_LocationInfo','DEVPKEY_Device_LocationPaths','DEVPKEY_Device_BusNumber','DEVPKEY_Device_Address','DEVPKEY_Device_Parent','DEVPKEY_Device_Children','DEVPKEY_Device_BusRelations','DEVPKEY_Device_EjectionRelations','DEVPKEY_Device_ProblemCode') } | Select-Object KeyName,Type,Data)
 $records += [pscustomobject]@{FriendlyName=$d.FriendlyName;Class=$d.Class;Status=$d.Status;InstanceId=$d.InstanceId;Properties=$properties}
}
Save-Json $records 'present-pci-devices.json'
$roots=@($records | Where-Object { $q=@{}; foreach($v in $_.Properties){$q[$v.KeyName]=$v.Data}; $q['DEVPKEY_PciDevice_BaseClass'] -eq 6 -and $q['DEVPKEY_PciDevice_SubClass'] -eq 4 -and $q['DEVPKEY_Device_Parent'] -like 'ACPI\PNP0A08*' })
Save-Json $roots 'root-port-properties.json'
Save-Json @(Get-CimInstance Win32_SystemSlot | Select-Object SlotDesignation,CurrentUsage,Status,BusNumber,DeviceNumber,FunctionNumber,MaxDataWidth) 'smbios-slots-cim.json'
$logResults=@()
foreach($log in @('System','Microsoft-Windows-Kernel-PnP/Configuration','Microsoft-Windows-Kernel-PnP/Device Management','Microsoft-Windows-Kernel-PnP/Driver Watchdog')){
 try{
  $events=@(Get-WinEvent -FilterHashtable @{LogName=$log;StartTime=$boot} -MaxEvents 5000 -ErrorAction Stop)
  $matching=if($log -eq 'System'){@($events | Where-Object {$_.ProviderName -match 'WHEA|Kernel-PnP|PCI|ACPI'})}else{$events}
  $selected=@($matching | ForEach-Object { [pscustomobject]@{TimeCreatedUtc=$_.TimeCreated.ToUniversalTime().ToString('o');Provider=$_.ProviderName;Id=$_.Id;Level=$_.LevelDisplayName;Message=$_.Message;Xml=$_.ToXml()} })
  $name=($log -replace '[^A-Za-z0-9-]','_')+'.json'
  Save-Json $selected $name
  $logResults += [pscustomobject]@{Log=$log;QuerySucceeded=$true;Examined=$events.Count;Matched=$selected.Count;Limit=5000;MayBeTruncated=($events.Count -eq 5000);File=$name}
 }catch{
  $noMatches=$_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*'
  $logResults += [pscustomobject]@{Log=$log;QuerySucceeded=$noMatches;Examined=0;Matched=0;NoMatchingEvents=$noMatches;Error=$_.Exception.Message}
 }
}
$receipt=[pscustomobject]@{RecordedUtc=[DateTime]::UtcNow.ToString('o');BootUtc=$boot.ToUniversalTime().ToString('o');PciDeviceCount=$pci.Count;RootPortCount=$roots.Count;PresentXilinxCount=@($pci | Where-Object {$_.InstanceId -match '^PCI\\VEN_10EE'}).Count;EventLogs=$logResults;Scope='Read-only OS properties and event records; not raw PCI configuration or live physical link traces';HardwareProgrammed=$false;DevicesReset=$false;HostRestarted=$false;SettingsChanged=$false}
Save-Json $receipt 'COLLECTION-RECEIPT.json'
$receipt | ConvertTo-Json -Depth 6

