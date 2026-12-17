# Delivery: Trusted Launch on Azure Dedicated Host

> **Notional.** KESTREL is fictional. This record stands in for a provider's answer and a pilot's result that a live program would file. No support case number or document number is real.

| Field | Value |
|---|---|
| Party | The IL5 cloud provider, Azure Government support |
| Delivered | A written confirmation, and the result of KESTREL's pilot session host |
| Date | DATE-PENDING |
| Received by | Platform Team, with ISSO Kendra Voss |
| Closes | The condition CCB-2027-075 set on DI-5.4.10, and the provider register's item `trusted-launch-dedicated-hosts` |

## What Was Delivered

Two things answered the condition. First, Azure Government support confirmed in writing that Trusted Launch is supported on virtual machines placed on Azure Dedicated Host in US Gov Virginia and US Gov Arizona. This matches Microsoft's Trusted Launch documentation, which lists every Azure Government region and names only managed images and Linux hibernation as unsupported features. KESTREL uses neither, since the VDI image lives in a compute gallery.

Second, the Platform Team built one pilot session host from the gallery's VDI image on the VDI spoke's dedicated hosts. The pilot did not join a host pool, so it does not depend on the open question of Azure Virtual Desktop on dedicated hosts. Its security type read Trusted Launch, with Secure Boot and the vTPM both on. Inside the guest, Confirm-SecureBootUEFI returned true and Win32_Tpm reported a ready TPM 2.0. The pilot was then deleted.

## What It Allows

The VDI session hosts' boot setting moves from pilot to in-place in the endpoint coverage baseline, and the first host pool may be built with Trusted Launch once the Azure Virtual Desktop question is answered.

## Limits and Open Terms

- Trusted Launch's remote attestation and its boot integrity alerts are raised by Defender for Cloud, which CCB-2027-075 holds. Until the hold lifts, the session hosts enforce Secure Boot and carry a vTPM, but no service attests their boot remotely.
- The confirmation does not cover Azure Virtual Desktop on dedicated hosts, which stays the provider register's open item `avd-dedicated-hosts`.
- AKS node pools still need an azurerm provider version that supports Trusted Launch on node pools.
