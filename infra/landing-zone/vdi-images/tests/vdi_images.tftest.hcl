# Tests for the VDI image gallery, against a mock provider so they need no tenant.
# Run from infra/landing-zone/vdi-images: tofu test

mock_provider "azurerm" {
  mock_resource "azurerm_disk_encryption_set" {
    defaults = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000002/resourceGroups/rg-vdi-images/providers/Microsoft.Compute/diskEncryptionSets/des-vdi-desktops"
      identity = { principal_id = "00000000-0000-0000-0000-000000000304" }
    }
  }
}

variables {
  state_passphrase = "test-only-passphrase"
}

run "the_definition_holds_generalized_windows_images" {
  command = plan

  assert {
    condition     = azurerm_shared_image.desktop.os_type == "Windows" && !azurerm_shared_image.desktop.specialized
    error_message = "Pooled session hosts need a generalized Windows image."
  }
  assert {
    condition     = azurerm_shared_image.desktop.hyper_v_generation == "V2"
    error_message = "The image is generation 2, for UEFI and Secure Boot."
  }
}

run "desktop_disks_use_the_imported_key" {
  command = plan

  assert {
    condition     = endswith(azurerm_disk_encryption_set.desktops.key_vault_key_id, "/keys/desktop-disks") && azurerm_disk_encryption_set.desktops.auto_key_rotation_enabled
    error_message = "VDI disks use the spoke's imported desktop disk key and follow its rotation."
  }
}

run "the_gallery_is_not_shared" {
  command = plan

  assert {
    condition     = length(azurerm_shared_image_gallery.vdi.sharing) == 0
    error_message = "The gallery is not shared outside the VDI subscription."
  }
}
