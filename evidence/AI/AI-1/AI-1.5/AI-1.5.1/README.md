# AI-1.5.1: Model Source/Provenance Validation

> **Notional system.** KESTREL is fictional. Artifacts marked Real exist in this repository and pass its checks. Those marked Notional are what a live system would hold.

| Field | Value |
|---|---|
| Status | Done |
| As of | 2028-09-29, on the demo clock |
| Story | [AI-1.5](https://github.com/jessestarkey/Kestrel/issues/709) |
| Issue | [#710](https://github.com/jessestarkey/Kestrel/issues/710) |
| Performed by | Ingrid Solberg, ML Team lead |
| Approved by | Configuration Control Board, [CCB-2027-139](https://github.com/jessestarkey/Kestrel/wiki/Configuration-Control-Board-Decision-Log) |
| Controls supported | SR-4 (partial) |

## What Was Done

The model integrity register now records each pretrained checkpoint's publisher and its one approved distribution path. The torchvision detection checkpoint may come only from its download.pytorch.org URL, the one torchvision's weights enum names. The register also records the evidence the publisher gives, which is the first eight digits of the SHA-256 in the file name, with no signature.

The model intake checks the download URL's host and path before anything else runs, so a mirror or a same-named re-upload is refused. Eight digits prove little against a deliberate substitution, so the first intake records the full digest, and every later intake compares against it. Each Azure OpenAI deployment's approved model and version are recorded beside the checkpoint, as their selection records approved them.

Items to confirm on a live system:
- The first intake of the torchvision checkpoint records its full digest in the register, owned by the ML Team lead, at the first intake run.

## Artifacts

| Artifact | Kind |
|---|---|
| [The model integrity register](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/model-integrity.yaml) | Real, in this repository |
| [The provenance script](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/model_provenance.py) | Real, in this repository |
| [The intake job](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/templates/training.gitlab-ci.yml) | Real, in this repository |
| The first intake record with the full digest | Notional, would exist in a live system |

## How It Was Verified

- The [model integrity check](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/check_model_integrity.py) fails a catalog model with no integrity entry or a URL off the approved host or path. It also fails a prefix the URL does not carry, and a full digest the prefix does not begin. [Its test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/test_check_model_integrity.py) proves each.
- [The provenance test](https://github.com/jessestarkey/Kestrel/blob/main/infra/pipeline/scripts/test_model_provenance.py) refuses a mirror, another path, plain HTTP, and a file without the publisher's prefix.
- The URL comes from torchvision's own source (faster_rcnn.py, FasterRCNN_ResNet50_FPN_V2_Weights.COCO_V1). The prefix convention comes from the torch.hub documentation, which says the file name carries the first eight or more digits of the file's SHA-256.
