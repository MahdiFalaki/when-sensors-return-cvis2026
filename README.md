# When Sensors Return: Diagnosing Localization Limits in RGB–Thermal Tracking - CVIS2026 UWaterloo

**[Mahdi Falaki](https://github.com/MahdiFalaki)**

Accepted at CVIS 2026

This study diagnoses localization failures after a temporary RGB or thermal sensor outage. It compares native tracker predictions with offline decoded response-grid candidates, search-crop support and subsequent recovery. It does not propose or validate an online recovery algorithm.

## Key findings

- The evaluation covers four pretrained trackers on 80 LasHeR video IDs: 24 primary, 16 challenge-selected and a separate 40-video exploratory extension. The groups have different selection procedures and are not a random confirmatory sample.
- Among 23,944 native-failed outage-frame observations, 20,430 had no adequate decoded candidate: **85.3% of frames**, versus **73.3% when each of the 75 contributing videos is weighted equally**. Frames and repeated tracker runs are not independent videos.
- Among 114 eligible primary failure events, 85 first recovered and 37 of those later relapsed; 29 were right-censored. Uninterrupted controls also failed, limiting attribution to the outage.

### Example: recovery followed by failure

<p align="center">
  <img src="figures/figure2c-recovery.png" alt="SEATrack matched control and RGB-blackout recovery timeline" width="470">
</p>

*Figure 2(c) from the paper.* The RGB-blackout run confirms recovery at R+5, but both runs later confirm failure at R+24. The shaded region marks the interruption; the state strips also account for center error. A later failure alone does not establish an outage effect.

## Experimental design

Each video/tracker pair has three separately initialized trajectories with identical frame-zero ground truth. The same uninterrupted trajectory is reused as the matched control for both outage comparisons.

![Figure 1: Matched sensor interruption and native versus offline diagnostic analysis](figures/figure1-protocol.png)

*Figure 1 from the paper. Each condition runs separately from frame-zero initialization. Native predictions determine subsequent search crops; the all-cell audit is offline.*

The blackout starts at `floor(N/3)` for a sequence of N frames. Both sensors return without a tracker reset, and the next 100 frames are evaluated. Offline ground-truth-assisted selection never feeds back into tracking. See [protocol](docs/PROTOCOL.md) for localization thresholds, case definitions and recovery eligibility.

## Installation

Python 3.11 is tested. The core scalar helpers and synthetic tests use the standard library; the original blackout helper and local saved-record checker additionally require NumPy.

```sh
python3 -m venv --without-pip .venv
. .venv/bin/activate
python -m unittest discover -s tests -v
python src/reproduce.py --help
```

The optional NumPy intervention test is skipped if NumPy is not installed. This release includes the diagnostic code and two manuscript figures, but no result-summary files. The Table 1 aggregation command accepts separately obtained compatible summaries via `--data-dir`; it cannot reproduce the table without them. See [reproducibility](docs/REPRODUCIBILITY.md).

## Dataset and trackers

The original study used [LasHeR](https://github.com/BUGPLEASEOUT/LasHeR), [SUTrack-T224](https://github.com/chenxin-dlut/SUTrack), [SEATrack-RGBT](https://github.com/AutoLab-SAI-SJTU/SEATrack), [XTrack-Base](https://github.com/supertyd/XTrack) and [UETrack-B](https://github.com/kangben258/UETrack). Their code, datasets and checkpoints are not included. [Tracker identities](docs/TRACKERS.md) records the source commits and checkpoint hashes; consult each provider's acquisition instructions and terms. The original tracking pipeline is not supplied as a verified portable inference workflow.

## What is verified

The scalar decoder and diagnostic helpers were checked against 12 original recorded captures across all trackers and conditions (2,712 decoded cells), 36,000 retained frame-state records and two manuscript timelines. A separate local analysis reproduced all eight Table 1 rows from derived summaries, which are **not included** here. These checks do not reproduce full tracker inference, all response captures or full-history recovery eligibility. See [capabilities](docs/CAPABILITIES.md) and [reproducibility](docs/REPRODUCIBILITY.md).

```text
src/       scalar decoder, protocol, blackout helper and summary aggregation
figures/   original paper methodology diagram and recovery timeline
tests/     synthetic tests and optional external-summary comparison
tools/     optional local-record and release verification
docs/      protocol, provenance, tracker identities and scope
```

## Citation and licensing

Mahdi Falaki, *When Sensors Return: Diagnosing Localization Limits in RGB–Thermal Tracking*, accepted at CVIS 2026. Final publication URL, DOI and proceedings details are not yet confirmed; see [citation status](docs/CITATION_STATUS.md) and [CITATION.cff](CITATION.cff).

Independently authored code is released under the [MIT License](LICENSE). The decoder adapts MIT-licensed upstream code; see [source attribution and notices](NOTICE.md). Tracker repositories, datasets, checkpoints and dependencies are separate and remain subject to their own terms. The paper figures are included with the author’s authorization; the software license does not extend to the figures. See [figure attribution](NOTICE.md#paper-figures).
