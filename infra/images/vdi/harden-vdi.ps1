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
    [Parameter(Mandatory)][string]$ImageVersion
)
$ErrorActionPreference = 'Stop'
$dir = 'C:\kestrel\stig'
New-Item -ItemType Directory -Path $dir -Force | Out-Null

foreach ($item in @(
        @{ Name = 'gpo-package'; Url = $GpoPackageUrl; Sha256 = $GpoPackageSha256 },
        @{ Name = 'lgpo'; Url = $LgpoUrl; Sha256 = $LgpoSha256 })) {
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

New-Item -Path 'HKLM:\SOFTWARE\KESTREL' -Force | Out-Null
Set-ItemProperty -Path 'HKLM:\SOFTWARE\KESTREL' -Name ImageVersion -Value "vdi-win11 $ImageVersion"
Remove-Item -Path $dir -Recurse -Force
Write-Output 'KESTREL-HARDEN-OK'
