# Hardens the VDI build VM to the DISA STIGs. DI-3.2.1.
#
# Run Command runs this as SYSTEM through the Azure control plane, so the build VM needs
# no inbound access. It fetches DISA's STIG GPO package and Microsoft's LGPO tool from
# Artifactory over flow F41, refuses either if its checksum differs, and applies each
# GPO backup to local policy. The build script looks for the last line's marker.
param(
    [Parameter(Mandatory)][string]$GpoPackageUrl,
    [Parameter(Mandatory)][string]$GpoPackageSha256,
    [Parameter(Mandatory)][string]$LgpoUrl,
    [Parameter(Mandatory)][string]$LgpoSha256,
    [Parameter(Mandatory)][string]$Gpos,
    [Parameter(Mandatory)][string]$EndpointPackageUrl,
    [Parameter(Mandatory)][string]$EndpointPackageSha256,
    [Parameter(Mandatory)][string]$ImageVersion
)
$ErrorActionPreference = 'Stop'
$dir = 'C:\kestrel\stig'
New-Item -ItemType Directory -Path $dir -Force | Out-Null

foreach ($item in @(
        @{ Name = 'gpo-package'; Url = $GpoPackageUrl; Sha256 = $GpoPackageSha256 },
        @{ Name = 'lgpo'; Url = $LgpoUrl; Sha256 = $LgpoSha256 },
        @{ Name = 'endpoint'; Url = $EndpointPackageUrl; Sha256 = $EndpointPackageSha256 })) {
    $zip = Join-Path $dir "$($item.Name).zip"
    Invoke-WebRequest -UseBasicParsing -Uri $item.Url -OutFile $zip
    $hash = (Get-FileHash -Path $zip -Algorithm SHA256).Hash
    if ($hash -ne $item.Sha256.ToUpperInvariant()) {
        throw "$($item.Name): checksum $hash does not match the approved $($item.Sha256)"
    }
    Expand-Archive -Path $zip -DestinationPath (Join-Path $dir $item.Name) -Force
}

$lgpo = Join-Path $dir 'lgpo\LGPO_30\LGPO.exe'
foreach ($gpo in $Gpos.Split(';')) {
    & $lgpo /g (Join-Path $dir "gpo-package\$gpo")
    if ($LASTEXITCODE -ne 0) { throw "LGPO failed on $gpo" }
}

# Features no KESTREL desktop uses.
foreach ($feature in 'SMB1Protocol', 'MicrosoftWindowsPowerShellV2Root', 'TelnetClient', 'TFTP') {
    if ((Get-WindowsOptionalFeature -Online -FeatureName $feature -ErrorAction SilentlyContinue).State -eq 'Enabled') {
        Disable-WindowsOptionalFeature -Online -FeatureName $feature -NoRestart | Out-Null
    }
}

# Remote Desktop session limits, in milliseconds, from infra/identity/sessions.yaml.
# ID-2.6.5. A session idle for 15 minutes is disconnected, and a disconnected session or
# one past eight hours is ended, so a VDI session never outlives AMP Section 7's limits.
$rds = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\Terminal Services'
New-Item -Path $rds -Force | Out-Null
foreach ($limit in @(
        @{ Name = 'MaxIdleTime'; Minutes = 15 },
        @{ Name = 'MaxConnectionTime'; Minutes = 480 },
        @{ Name = 'MaxDisconnectionTime'; Minutes = 15 })) {
    Set-ItemProperty -Path $rds -Name $limit.Name -Value ($limit.Minutes * 60000) -Type DWord
}
Set-ItemProperty -Path $rds -Name fResetBroken -Value 1 -Type DWord

# Device control, cameras and microphones, and extensions, the same values the
# execution_control role sets on servers. DI-5.1.2, DI-5.1.4, and DI-5.1.5, under
# infra/endpoint/execution-control.yaml. Edge's extension allowlist starts empty, and VS
# Code allows only the extensions infra/endpoint/ide/vscode-settings.json approves.
foreach ($p in @(
        @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\RemovableStorageDevices'; Name = 'Deny_All'; Value = 1 },
        @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Camera'; Name = 'AllowCamera'; Value = 0 },
        @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\AppPrivacy'; Name = 'LetAppsAccessCamera'; Value = 2 },
        @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\AppPrivacy'; Name = 'LetAppsAccessMicrophone'; Value = 2 },
        @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Edge'; Name = 'VideoCaptureAllowed'; Value = 0 },
        @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Edge'; Name = 'AudioCaptureAllowed'; Value = 0 })) {
    New-Item -Path $p.Path -Force | Out-Null
    Set-ItemProperty -Path $p.Path -Name $p.Name -Value $p.Value -Type DWord
}
New-Item -Path 'HKLM:\SOFTWARE\Policies\Microsoft\Edge\ExtensionInstallBlocklist' -Force | Out-Null
Set-ItemProperty -Path 'HKLM:\SOFTWARE\Policies\Microsoft\Edge\ExtensionInstallBlocklist' -Name '1' -Value '*' -Type String
New-Item -Path 'HKLM:\SOFTWARE\Policies\Microsoft\VSCode' -Force | Out-Null
Set-ItemProperty -Path 'HKLM:\SOFTWARE\Policies\Microsoft\VSCode' -Name 'AllowedExtensions' -Value '{"SonarSource.sonarlint-vscode":true,"redhat.java":true,"golang.go":true,"ms-python.python":true,"rust-lang.rust-analyzer":true,"ms-vscode.cpptools":true,"dbaeumer.vscode-eslint":true,"kestrel.security-assist":true}' -Type String
Set-Service -Name bthserv -StartupType Disabled -ErrorAction SilentlyContinue

# Endpoint protection, PT-2030-01-F02. DI-5.2.1, DI-5.1.3, and DI-5.4.6. Defender
# Antivirus runs in real time with cloud protection and blocks unwanted applications.
# App Control for Business takes the same audit-mode base policy as the servers, under
# infra/endpoint/execution-control.yaml. Each session host is non-persistent, so the
# Defender for Endpoint VDI onboarding script runs at every boot from a SYSTEM task,
# and the Splunk universal forwarder installs in FIPS mode for the deployment server to
# enroll.
Set-MpPreference -DisableRealtimeMonitoring $false -MAPSReporting Advanced -SubmitSamplesConsent SendSafeSamples -PUAProtection Enabled
$ci = 'C:\kestrel\appcontrol'
New-Item -ItemType Directory -Path $ci -Force | Out-Null
Copy-Item -Path 'C:\Windows\schemas\CodeIntegrity\ExamplePolicies\DefaultWindows_Audit.xml' -Destination "$ci\base.xml"
Set-CIPolicyIdInfo -FilePath "$ci\base.xml" -PolicyId '{A8C5E1F2-4B3D-4E6A-9C7B-2D1F0E3A5B6C}' -PolicyName 'KESTREL App Control base'
ConvertFrom-CIPolicy -XmlFilePath "$ci\base.xml" -BinaryFilePath 'C:\Windows\System32\CodeIntegrity\CiPolicies\Active\{A8C5E1F2-4B3D-4E6A-9C7B-2D1F0E3A5B6C}.cip' | Out-Null
$mde = 'C:\kestrel\mde'
New-Item -ItemType Directory -Path $mde -Force | Out-Null
Copy-Item -Path (Join-Path $dir 'endpoint\Onboard-NonPersistentMachine.ps1'), (Join-Path $dir 'endpoint\WindowsDefenderATPOnboardingScript.cmd') -Destination $mde
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File $mde\Onboard-NonPersistentMachine.ps1"
Register-ScheduledTask -TaskName 'KESTREL MDE onboarding' -Action $action -Trigger (New-ScheduledTaskTrigger -AtStartup) -User 'SYSTEM' -RunLevel Highest -Force | Out-Null
Start-Process msiexec -Wait -ArgumentList '/i', (Join-Path $dir 'endpoint\splunkforwarder.msi'), '/quiet', 'AGREETOLICENSE=Yes', 'SPLUNKFIPS=1', 'DEPLOYMENT_SERVER=dc-splunk-ds-01.kestrel.mil:8089'

New-Item -Path 'HKLM:\SOFTWARE\KESTREL' -Force | Out-Null
Set-ItemProperty -Path 'HKLM:\SOFTWARE\KESTREL' -Name ImageVersion -Value "vdi-win11 $ImageVersion"
Remove-Item -Path $dir -Recurse -Force
Write-Output 'KESTREL-HARDEN-OK'
