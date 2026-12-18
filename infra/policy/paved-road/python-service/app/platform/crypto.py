"""Cryptography default: verified TLS 1.3, and SHA-384 for hashing. Paved road, AP-2.2.2, under APR-020 and APR-022.

Every outbound call uses client_tls(), which always checks the certificate and host name
against the system trust store, where the image carries the KESTREL root. The OpenSSL in
the base image runs in FIPS mode on a FIPS-enabled node, so these calls use its
validated module. TLS 1.2 is allowed only where KMP Section 1 allows it, by a reviewed
change here. digest() is the only hash a service needs for a security purpose.
"""
import hashlib
import ssl


def client_tls():
    ctx = ssl.create_default_context()
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED
    return ctx


def digest(data: bytes) -> str:
    return hashlib.sha384(data).hexdigest()
