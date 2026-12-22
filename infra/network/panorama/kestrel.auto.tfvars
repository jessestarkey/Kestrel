# Panorama and the published lists. Addresses are notional placeholders.
panorama_hostname = "panorama.kestrel.mil"

dynamic_list_urls = {
  m365-dod-endpoints = "https://lists.kestrel.mil/edl/m365-dod.txt"
  cssp-endpoints     = "https://lists.kestrel.mil/edl/cssp.txt"
  cds-endpoints      = "https://lists.kestrel.mil/edl/cds.txt"
  dns-feed-endpoints = "https://lists.kestrel.mil/edl/dns-feed.txt"
  paging-endpoints   = "https://lists.kestrel.mil/edl/paging.txt"
  dod-resolvers      = "https://lists.kestrel.mil/edl/dod-resolvers.txt"
  # DE-1.3.5. Written by the indicator playbook from infra/detection/ioc_feed.py.
  kestrel-indicator-addresses = "https://lists.kestrel.mil/edl/kestrel-indicators.txt"
}
