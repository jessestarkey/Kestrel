# Tests for the VDI image gallery, against a mock provider so they need no tenant.
# Run from infra/landing-zone/vdi-images: tofu test

mock_provider "azurerm" {}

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

run "the_gallery_is_not_shared" {
  command = plan

  assert {
    condition     = length(azurerm_shared_image_gallery.vdi.sharing) == 0
    error_message = "The gallery is not shared outside the VDI subscription."
  }
}
