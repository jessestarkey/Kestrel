#!/usr/bin/env bash
# Builds one version of the VDI golden image. DI-3.2.1.
#
# Packer cannot place its build VM on a dedicated host, and IL5 requires one for every
# virtual machine in the US Gov regions, so this script builds the image itself:
#
#   1. Create a short-lived VM from the Windows 11 multi-session image, on the VDI spoke's
#      dedicated hosts, in the image build subnet, with no public address.
#   2. Harden it through Run Command, which needs no inbound access to the VM.
#   3. Remove the build account and generalize it, again through Run Command.
#   4. Deallocate it, mark it generalized, and capture it as a gallery version.
#   5. Delete the VM, its disk, and its interface, whatever happened before.
#
# The protected release runner runs it after az login with its workload identity.
# Usage: build-vdi-image.sh IMAGE_VERSION HOST_GROUP_ID BUILD_SUBNET_ID DISK_ENCRYPTION_SET_ID
set -euo pipefail

version="${1:?image version, as YYYY.MM.N}"
host_group="${2:?the desktops host group ID of the VDI spoke}"
subnet="${3:?the image-build subnet ID of the VDI spoke}"
disk_set="${4:?the disk encryption set ID from the vdi-images root}"
[[ "$version" =~ ^20[0-9]{2}\.(0[1-9]|1[0-2])\.[0-9]+$ ]] || { echo "Use YYYY.MM.N" >&2; exit 2; }

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
manifest="$here/vdi-image.json"
get() { jq -r "$1" "$manifest"; }

rg="$(get .build_resource_group)"
vm="vm-vdi-build-${version//./-}"
account="$(get .build_account)"
# A one-time password the VM never keeps, since the build account is removed before capture.
password="$(openssl rand -base64 30)"

cleanup() {
  az vm delete --resource-group "$rg" --name "$vm" --yes --only-show-errors || true
}
trap cleanup EXIT

az cloud set --name AzureUSGovernment

az vm create --resource-group "$rg" --name "$vm" \
  --image "$(get .marketplace_image)" --size "$(get .vm_size)" \
  --host-group "$host_group" --subnet "$subnet" \
  --public-ip-address "" --nsg "" \
  --encryption-at-host true --os-disk-encryption-set "$disk_set" --license-type Windows_Client \
  --security-type TrustedLaunch --enable-secure-boot true --enable-vtpm true \
  --os-disk-delete-option Delete --nic-delete-option Delete \
  --admin-username "$account" --admin-password "$password" \
  --tags owner-team=Platform segment=VDI environment=prod classification=CUI criticality=tier1 end-of-support=service-managed \
  --only-show-errors --output none

run() {
  local script="$1" marker="$2"
  shift 2
  local out
  out="$(az vm run-command invoke --resource-group "$rg" --name "$vm" \
    --command-id RunPowerShellScript --scripts "@$here/$script" --parameters "$@" \
    --query 'value[].message' --output tsv)"
  echo "$out"
  grep -q "$marker" <<<"$out" || { echo "$script did not finish" >&2; exit 1; }
}

run harden-vdi.ps1 KESTREL-HARDEN-OK \
  "GpoPackageUrl=$(get .gpo_package.url)" "GpoPackageSha256=$(get .gpo_package.sha256)" \
  "LgpoUrl=$(get .lgpo.url)" "LgpoSha256=$(get .lgpo.sha256)" \
  "Gpos=$(get '.gpos | join(";")')" \
  "EndpointPackageUrl=$(get .endpoint_package.url)" "EndpointPackageSha256=$(get .endpoint_package.sha256)" \
  "ImageVersion=$version"

run generalize-vdi.ps1 KESTREL-GENERALIZE-OK "BuildAccount=$account"

az vm deallocate --resource-group "$rg" --name "$vm" --only-show-errors
az vm generalize --resource-group "$rg" --name "$vm" --only-show-errors

mapfile -t regions < <(get '.gallery.regions[]')
az sig image-version create \
  --resource-group "$(get .gallery.resource_group)" --gallery-name "$(get .gallery.name)" \
  --gallery-image-definition "$(get .gallery.definition)" --gallery-image-version "$version" \
  --virtual-machine "$(az vm show --resource-group "$rg" --name "$vm" --query id --output tsv)" \
  --target-regions "${regions[@]}" --replica-count 1 \
  --only-show-errors --output none

echo "kestrel-vdi-win11 $version captured to $(get .gallery.name)"
