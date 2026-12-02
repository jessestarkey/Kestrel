# Opens WinRM over HTTPS on the Windows build VM, so Packer and Ansible can reach it.
# The certificate is self-signed and lives only as long as the build. The image's STIG
# role closes the HTTPS listener and removes the certificate before Sysprep.
$ErrorActionPreference = 'Stop'
$cert = New-SelfSignedCertificate -DnsName $env:COMPUTERNAME -CertStoreLocation Cert:\LocalMachine\My
New-Item -Path WSMan:\localhost\Listener -Transport HTTPS -Address * -CertificateThumbPrint $cert.Thumbprint -Force
New-NetFirewallRule -DisplayName 'Packer build WinRM HTTPS' -Name packer-winrm-https -Direction Inbound -Protocol TCP -LocalPort 5986 -Action Allow
Set-Item -Path WSMan:\localhost\Service\Auth\Basic -Value $false
