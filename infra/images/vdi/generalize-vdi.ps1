# Generalizes the VDI build VM for capture. DI-3.2.1.
#
# Run Command runs this as SYSTEM, so it can remove the build account first and leave
# no account behind in the image. Sysprep then generalizes the VM and quits without
# shutting down, and the script waits until Windows reports the generalization done.
param(
    [Parameter(Mandatory)][string]$BuildAccount
)
$ErrorActionPreference = 'Stop'
Remove-LocalUser -Name $BuildAccount

& "$env:SystemRoot\System32\Sysprep\sysprep.exe" /generalize /oobe /quit /mode:vm
$deadline = (Get-Date).AddMinutes(30)
do {
    Start-Sleep -Seconds 15
    $state = (Get-ItemProperty -Path 'HKLM:\SYSTEM\Setup\Status\SysprepStatus').GeneralizationState
} until ($state -eq 7 -or (Get-Date) -gt $deadline)
if ($state -ne 7) { throw "Sysprep did not finish generalizing, state $state" }
Write-Output 'KESTREL-GENERALIZE-OK'
