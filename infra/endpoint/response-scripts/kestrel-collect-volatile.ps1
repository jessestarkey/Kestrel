# Records a host's volatile state for an incident, from a live response session.
# RS-2.3.1, under infra/response/collection.yaml and IRP Section 4.
#
# Live response runs it as: run kestrel-collect-volatile.ps1 -parameters "-Incident <incident>"
# It reads state and changes nothing on the host. It writes one file, prints the file's
# path and SHA-384, and the playbook then takes the file with getfile.
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^INC-[0-9]{4}-[0-9]{4}$')]
    [string]$Incident
)
$ErrorActionPreference = 'Stop'

$dir = 'C:\ProgramData\Kestrel\Evidence'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$out = Join-Path $dir "$Incident-$env:COMPUTERNAME-volatile.json"

$state = [ordered]@{
    host        = $env:COMPUTERNAME
    incident    = $Incident
    collected   = (Get-Date).ToUniversalTime().ToString('o')
    processes   = Get-CimInstance Win32_Process | Select-Object ProcessId, ParentProcessId, Name, CommandLine, ExecutablePath, CreationDate
    tcp         = Get-NetTCPConnection | Select-Object LocalAddress, LocalPort, RemoteAddress, RemotePort, State, OwningProcess
    udp         = Get-NetUDPEndpoint | Select-Object LocalAddress, LocalPort, OwningProcess
    neighbors   = Get-NetNeighbor | Select-Object IPAddress, LinkLayerAddress, State
    dns_cache   = Get-DnsClientCache | Select-Object Entry, Data
    logons      = Get-CimInstance Win32_LogonSession | Select-Object LogonId, LogonType, StartTime, AuthenticationPackage
    services    = Get-CimInstance Win32_Service | Select-Object Name, State, StartMode, PathName
    tasks       = Get-ScheduledTask | Select-Object TaskPath, TaskName, State
}
$state | ConvertTo-Json -Depth 4 | Set-Content -Path $out -Encoding utf8

$hash = (Get-FileHash -Algorithm SHA384 -Path $out).Hash.ToLower()
Write-Output "$out $hash"
