# Removes one persistence item an incident confirmed, from a live response session.
# DI-5.5.3, under infra/endpoint/response.yaml and CMP Section 7.
#
# Live response runs it as: run kestrel-remove-persistence.ps1 -parameters "-Kind Task -Name <name> -Incident <key>"
# It removes exactly the named item and nothing else, so a responder can never sweep a
# host with it. It prints what it removed, which the session's command log keeps.
param(
    [Parameter(Mandatory)][ValidateSet('Task', 'Service', 'RunKey')][string]$Kind,
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9 ._\\-]{1,128}$')][string]$Name,
    [Parameter(Mandatory)][ValidatePattern('^SEC-[0-9]+$')][string]$Incident
)
$ErrorActionPreference = 'Stop'

switch ($Kind) {
    'Task' {
        $task = Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue
        if (-not $task) { throw "No scheduled task named $Name" }
        $task | Export-ScheduledTask | Out-String | Write-Output
        Unregister-ScheduledTask -TaskName $Name -Confirm:$false
    }
    'Service' {
        $svc = Get-CimInstance Win32_Service -Filter "Name='$Name'"
        if (-not $svc) { throw "No service named $Name" }
        Write-Output "$($svc.Name) $($svc.PathName) $($svc.StartName)"
        Stop-Service -Name $Name -Force -ErrorAction SilentlyContinue
        & sc.exe delete $Name | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "sc.exe could not delete $Name" }
    }
    'RunKey' {
        $removed = $false
        foreach ($key in 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run', 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run') {
            $value = Get-ItemProperty -Path $key -Name $Name -ErrorAction SilentlyContinue
            if ($value) {
                Write-Output "$key $Name = $($value.$Name)"
                Remove-ItemProperty -Path $key -Name $Name
                $removed = $true
            }
        }
        if (-not $removed) { throw "No Run key value named $Name" }
    }
}
Write-Output "KESTREL-REMOVED $Kind $Name for $Incident"
