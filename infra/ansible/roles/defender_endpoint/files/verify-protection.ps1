# Reads back the host protection protection_windows.yml applies, and the host firewall's
# default. DI-5.2.2, DI-5.2.3, DI-5.3.1, DI-5.3.3, DI-5.3.4, and DI-5.4.6. Returns the
# names of the settings that differ.
param($Protection, [bool]$CredentialGuard)
$Ansible.Changed = $false
$failed = @()
$p = Get-MpPreference
if ($p.EnableControlledFolderAccess -ne $Protection.controlled_folder_access) { $failed += 'controlled folder access' }
if ($p.EnableNetworkProtection -ne $Protection.network_protection) { $failed += 'network protection' }
foreach ($id in $Protection.asr_rules.Keys) {
  $i = [array]::IndexOf(@($p.AttackSurfaceReductionRules_Ids), $id)
  if ($i -lt 0 -or @($p.AttackSurfaceReductionRules_Actions)[$i] -ne $Protection.asr_rules[$id].action) { $failed += "ASR rule $id" }
}
$sys = Get-ProcessMitigation -System
if ($Protection.exploit_protection.cfg -and $sys.CFG.Enable -eq 'OFF') { $failed += 'control flow guard' }
if ($Protection.exploit_protection.bottom_up_aslr -and $sys.ASLR.BottomUp -eq 'OFF') { $failed += 'bottom-up ASLR' }
if ($Protection.exploit_protection.sehop -and $sys.SEHOP.Enable -eq 'OFF') { $failed += 'SEHOP' }
if ($Protection.exploit_protection.dep -and $sys.DEP.Enable -eq 'OFF') { $failed += 'DEP' }
# Win32_DeviceGuard: VirtualizationBasedSecurityStatus 2 is running, and
# SecurityServicesRunning lists 1 for Credential Guard and 2 for memory integrity.
$dg = Get-CimInstance -Namespace root\Microsoft\Windows\DeviceGuard -ClassName Win32_DeviceGuard
if ($dg.VirtualizationBasedSecurityStatus -ne 2) { $failed += 'virtualization-based security' }
if ($dg.SecurityServicesRunning -notcontains 2) { $failed += 'memory integrity' }
if ($CredentialGuard -and $dg.SecurityServicesRunning -notcontains 1) { $failed += 'Credential Guard' }
# DI-5.3.3. Every profile on, and default deny inbound.
if (Get-NetFirewallProfile | Where-Object { -not $_.Enabled -or $_.DefaultInboundAction -ne 'Block' }) { $failed += 'host firewall default deny' }
@{ failed = $failed }
