# Source attribution and third-party terms

The offline `src/candidate_decode.py` adapts the selected-cell bounding-box decoding, search-crop map-back, and image-bound clipping operations from the following MIT-licensed SUTrack files at commit `d65052d1ba3fcf55010e1fb3665ee6616c139a2c`:

- [`lib/models/sutrack/decoder.py`, `cal_bbox`](https://github.com/chenxin-dlut/SUTrack/blob/d65052d1ba3fcf55010e1fb3665ee6616c139a2c/lib/models/sutrack/decoder.py)
- [`lib/test/tracker/sutrack.py`, `map_box_back`](https://github.com/chenxin-dlut/SUTrack/blob/d65052d1ba3fcf55010e1fb3665ee6616c139a2c/lib/test/tracker/sutrack.py)
- [`lib/utils/box_ops.py`, `clip_box`](https://github.com/chenxin-dlut/SUTrack/blob/d65052d1ba3fcf55010e1fb3665ee6616c139a2c/lib/utils/box_ops.py)

The scalar implementation replaces tensor argmax and gather with a caller-selected cell, preserves float32 decoding behavior and applies the study's margin. Its IoU and center-error helper is part of the study. SUTrack's complete copyright and permission notice is in [SUTrack-MIT.txt](third_party_licenses/SUTrack-MIT.txt). No UETrack-specific source was used to implement this decoder. Numerical agreement with recorded UETrack responses is a behavioral validation, not a transfer of UETrack code or permission.

Related MIT-licensed implementations examined for the study include SEATrack [`head.py`](https://github.com/AutoLab-SAI-SJTU/SEATrack/blob/33905559007284c50f9e8ea268defc45afa0d0b7/lib/models/layers/head.py) and XTrack [`head.py`](https://github.com/supertyd/XTrack/blob/8a606f00c5e98b5393254f6ee1891447b662407f/lib/models/layers/head.py), each at the frozen commit. Their full notices are included as [SEATrack-MIT.txt](third_party_licenses/SEATrack-MIT.txt) and [XTrack-MIT.txt](third_party_licenses/XTrack-MIT.txt). The root [LICENSE](LICENSE) applies to independently authored project code; these notices also apply to any included material derived from their respective projects.

No tracker source trees, dataset images or annotations, checkpoints, third-party packages, or derived experimental records are distributed here. Dataset and tracker names and links do not grant rights to their separately obtained code, assets or dependencies. Consult each provider's terms.

## Paper figures

The two illustrations under `figures/` reproduce Figure 1 and Figure 2(c) from the author’s V5.9 CVIS 2026 manuscript. They are raster crops of the original figure artwork, not newly generated experimental results. Copyright 2026 Mahdi Falaki; included with the author’s authorization. The root MIT software license does not extend to these figure images. No LasHeR frame imagery, annotations, or underlying per-frame result files are included.
