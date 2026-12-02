# Values for the server image build. Ansible Automation Platform supplies the build key
# pair, the build password, and the extracted drivers for each run. The URLs and
# checksums are notional placeholders for the mirrored vendor media.
image_version        = "2027.08.1"
rhel_image_url       = "https://artifactory.kestrel.mil/artifactory/redhat/rhel-9.6-x86_64-kvm.qcow2"
rhel_image_checksum  = "sha256:0000000000000000000000000000000000000000000000000000000000000000"
windows_iso_url      = "https://artifactory.kestrel.mil/artifactory/microsoft/SW_DVD9_Win_Server_STD_CORE_2022.iso"
windows_iso_checksum = "sha256:0000000000000000000000000000000000000000000000000000000000000000"
