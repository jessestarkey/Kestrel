# Weak cryptography export fixture

`weak-crypto-export.csv` is a Notional week of hits from the Splunk weak-cryptography detections, in the export format `infra/crypto/weak_crypto.py` reads. It exists only for `test_weak_crypto.py`. It is not a record of live traffic, so none of its hits are entered in `noncompliance.yaml`.
