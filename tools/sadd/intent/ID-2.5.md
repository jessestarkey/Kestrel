## Design Intent
Evaluate each request against identity, device posture, network origin, and risk before granting access. A device KESTREL does not manage is admitted only through its owner's managed egress, which passes a device only while the owner's posture check does. Today that covers performer laptops reaching the identity-aware proxy and their VDI pools, and program office devices connecting over F38. Partner system calls from outside their nation's expected networks are denied. Identity threat detection feeds the policy engine.

## External Dependencies
The Boundary Cloud Access Point, which supplies the network-origin signal for inbound sessions. The performer's and the parent organization's device management and managed egress, which carry each device's posture check. The IL5 cloud provider's identity service, inherited under its provisional authorization.
