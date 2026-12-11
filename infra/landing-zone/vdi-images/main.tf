# The VDI golden image's gallery and definition, in the VDI subscription. DI-3.2.1.
#
# Windows 11 Enterprise multi-session runs only as an Azure Virtual Desktop session host,
# so its image is built in the cloud. Packer cannot place its build VM on a dedicated
# host, so infra/images/vdi/build-vdi-image.sh builds it instead: a short-lived VM on the
# VDI spoke's dedicated hosts, hardened through Run Command, generalized, and captured
# here as a new version. This root holds only what lasts between builds.

provider "azurerm" {
  features {}
  environment         = "usgovernment"
  subscription_id     = var.subscription_id
  storage_use_azuread = true
}

resource "azurerm_resource_group" "images" {
  name     = "rg-vdi-images"
  location = var.location
  tags     = var.tags
}

resource "azurerm_shared_image_gallery" "vdi" {
  name                = "gal_kestrel_vdi"
  location            = var.location
  resource_group_name = azurerm_resource_group.images.name
  description         = "KESTREL's VDI golden images. No sharing outside the VDI subscription."
  tags                = var.tags
}

resource "azurerm_shared_image" "desktop" {
  name                = "kestrel-vdi-win11"
  gallery_name        = azurerm_shared_image_gallery.vdi.name
  resource_group_name = azurerm_resource_group.images.name
  location            = var.location
  os_type             = "Windows"
  hyper_v_generation  = "V2"
  specialized         = false
  description         = "Windows 11 Enterprise multi-session, hardened to the DISA STIGs. One image serves every host pool."
  tags                = var.tags

  # Every session host boots with Secure Boot and a vTPM. DI-5.4.10. The endpoint
  # coverage baseline records the pilot that confirms Trusted Launch on the VDI spoke's
  # dedicated hosts before the first host pool is built.
  trusted_launch_enabled = true

  identifier {
    publisher = "KESTREL"
    offer     = "vdi"
    sku       = "win11-multisession"
  }
}

# The resource group the build script makes its short-lived VM in. It holds nothing
# between builds.
resource "azurerm_resource_group" "build" {
  name     = "rg-vdi-image-build"
  location = var.location
  tags     = var.tags
}

# The disk encryption set every VDI disk uses: the build VM's now, and the session hosts'
# when they are built. It holds the VDI spoke's imported desktop disk key and follows its
# rotation (KMP, Section 3). DA-2.4.1.
resource "azurerm_disk_encryption_set" "desktops" {
  name                      = "des-vdi-desktops"
  location                  = var.location
  resource_group_name       = azurerm_resource_group.images.name
  key_vault_key_id          = "${trimsuffix(var.key_vault_uri, "/")}/keys/desktop-disks"
  auto_key_rotation_enabled = true
  tags                      = var.tags

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_role_assignment" "desktop_disk_key" {
  scope                = "${var.key_vault_id}/keys/desktop-disks"
  role_definition_name = "Key Vault Crypto Service Encryption User"
  principal_id         = azurerm_disk_encryption_set.desktops.identity[0].principal_id
  principal_type       = "ServicePrincipal"
}

output "disk_encryption_set_id" {
  description = "Passed to build-vdi-image.sh, so the build VM's disk uses the desktop disk key."
  value       = azurerm_disk_encryption_set.desktops.id
}

output "gallery_name" {
  value = azurerm_shared_image_gallery.vdi.name
}

output "image_definition_id" {
  value = azurerm_shared_image.desktop.id
}
