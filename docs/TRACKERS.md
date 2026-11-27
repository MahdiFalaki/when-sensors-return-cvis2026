# Tracker and dataset identities

This package does not include third-party tracker code, weights, dataset frames or annotations. The frozen assessment recorded one commit and checkpoint SHA-256 per tracker across cohorts. These identities are provenance, not a tested installation recipe for the original inference environment.

| Tracker | Official source and recorded commit | Checkpoint SHA-256 |
|---|---|---|
| SUTrack-T224 | [SUTrack at d65052d](https://github.com/chenxin-dlut/SUTrack/tree/d65052d1ba3fcf55010e1fb3665ee6616c139a2c) | `5815a447480fba64d67cfa6cb011f23bb5b89465685043292464ad283f91210d` |
| SEATrack-RGBT | [SEATrack at 3390555](https://github.com/AutoLab-SAI-SJTU/SEATrack/tree/33905559007284c50f9e8ea268defc45afa0d0b7) | `f599d7bd4fc3e238d9b11263fbcf125264cff46caa50fde53d25265e8a8772d3` |
| XTrack-Base | [XTrack at 8a606f0](https://github.com/supertyd/XTrack/tree/8a606f00c5e98b5393254f6ee1891447b662407f) | `3aeead46ab80de95a226e9ce406a2f8b84bdeab91c4b07be188f8cb0a9902e36` |
| UETrack-B | [UETrack at fd13b0e](https://github.com/kangben258/UETrack/tree/fd13b0eaf16d51536008295f3b27807c69eaad50) | `1d34778a41c553e3a5e17829d33df4a644f7c948b054a64f46e02fa99558b901` |

Use each official repository's model instructions to acquire the corresponding checkpoint, check its SHA-256 locally and consult its terms. The recorded configurations were `sutrack_t224.yaml`, SEATrack `rgbt.yaml`, XTrack `experiments/xtrack/rgbt.yaml` and UETrack `experiments/uetrack/uetrack_base.yaml`; the latter two are tracker-relative paths. Obtain LasHeR through its [official project](https://github.com/BUGPLEASEOUT/LasHeR), subject to its terms. The exact video roster and dataset annotations are not distributed in this code-only package.

The original collection recorded Apple M4, 24 GiB unified memory, Python 3.11.9 and PyTorch 2.14.1/MPS, but not complete per-trajectory hardware or package fingerprints. The verified command in this candidate aggregates existing summaries and requires neither this hardware nor PyTorch. Upstream version installation, checkpoint acquisition and trajectory replay have not been tested in this package.
