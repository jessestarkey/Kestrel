# Restores one quarantined threat after a false positive decision, from a live response
# session. DI-5.5.5, under infra/endpoint/response.yaml and CMP Section 7.
#
# Live response runs it as: run kestrel-restore-quarantined-file.ps1 -parameters "-Name <threat> -Incident <key>"
# The incident lead records the false positive decision first, and the Security Team adds
# an allow indicator for the hash, so the file is not quarantined again on restore.
param(
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9:/._!\-]{1,128}$')][string]$Name,
    [Parameter(Mandatory)][ValidatePattern('^SEC-[0-9]+$')][string]$Incident
)
$ErrorActionPreference = 'Stop'

# MpCmdRun.exe lives in the newest platform folder.
$platform = Get-ChildItem 'C:\ProgramData\Microsoft\Windows Defender\Platform' -Directory |
    Sort-Object Name -Descending | Select-Object -First 1
if (-not $platform) { throw 'No Defender platform folder' }
$mpcmd = Join-Path $platform.FullName 'MpCmdRun.exe'

& $mpcmd -Restore -ListAll | Write-Output
& $mpcmd -Restore -Name $Name
if ($LASTEXITCODE -ne 0) { throw "MpCmdRun.exe could not restore $Name" }
Write-Output "KESTREL-RESTORED $Name for $Incident"
