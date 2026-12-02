variable "name" {
  description = "The subscription's short name, such as mt1-prod or hub."
  type        = string
}

variable "location" {
  description = "An Azure Government region inside the IL5 authorization."
  type        = string

  validation {
    condition     = contains(["usgovvirginia", "usgovarizona"], var.location)
    error_message = "KESTREL runs only in US Gov Virginia and US Gov Arizona."
  }
}

variable "groups" {
  description = "Host groups by name. A zonal group sets its zone, and a regional group leaves it null."
  type = map(object({
    zone          = optional(string)
    fault_domains = number
  }))

  validation {
    condition     = alltrue([for g in values(var.groups) : g.fault_domains >= 1 && g.fault_domains <= 3])
    error_message = "A host group has one to three fault domains."
  }

  validation {
    condition     = alltrue([for g in values(var.groups) : g.zone == null || g.fault_domains == 1])
    error_message = "A zonal group takes one fault domain, since the zone is what separates it."
  }

  validation {
    condition     = alltrue([for g in values(var.groups) : g.zone == null || contains(["1", "2", "3"], coalesce(g.zone, "0"))])
    error_message = "A zone is 1, 2, or 3."
  }
}

variable "hosts" {
  description = "Dedicated hosts by name, each in one group and fault domain. The SKU fixes which VM family the host can run."
  type = map(object({
    group        = string
    sku          = string
    fault_domain = number
  }))

  # Host SKUs for the D and E v5 families KESTREL uses, spelled as the provider expects.
  validation {
    condition     = alltrue([for h in values(var.hosts) : contains(["DSv5-Type1", "DDSv5-Type1", "ESv5-Type1", "EDSv5-Type1"], h.sku)])
    error_message = "Use a host SKU KESTREL has approved: DSv5-Type1, DDSv5-Type1, ESv5-Type1, or EDSv5-Type1."
  }
}

variable "tags" {
  description = "The asset inventory's required tags."
  type        = map(string)
}
