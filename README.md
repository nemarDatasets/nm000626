[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000626-blue)](https://doi.org/10.82901/nemar.nm000626)

# Dataset: Decoding brain-wide signatures of uninformed choices for BCI assisted decision-making

Source: https://osf.io/pex8r ; paper: https://doi.org/10.1016/j.isci.2026.118544 (iScience; preprint https://doi.org/10.1101/2025.11.12.688013). Maastricht UMC+ / Kempenhaeghe stereo-EEG (Herff lab).
6 participants, 6 continuous runs, total 0.597 h. Arrays were written unchanged (float32
BrainVision); units are not stated in the release (written as uV). Sampling rate 1024 Hz (the value set in the authors' analysis code; see
"Sampling rate" below). Events are the release's per-sample label/marker arrays, run-length encoded (onset, duration, label).
electrodes.tsv has one row per row of the release's `P##contact_coordinates_MNI_and_native_space.csv` (native-space
x/y/z, mm), named by its `contact_name` column, so every channel in channels.tsv has a row (717 of 717; 109 listed
contacts have no channel).
Recorded channels per run: sub-P01 127, sub-P02 122, sub-P03 157, sub-P04 127, sub-P05 57, sub-P06 127.

Participant codes (P##) are the release's. Four of the six people also appear in other NEMAR datasets, see the next section.

## Person overlap with other releases
Four of the six participants very probably took part in other studies of the same group as well:

| Here | nm000628 | nm000516 | nm000371 |
|---|---|---|---|
| sub-P02 | sub-P10 | sub-prep04 | sub-10 |
| sub-P04 | sub-P11 | sub-prep05 | |
| sub-P05 | sub-P12 | | |
| sub-P06 | sub-P14 | | |

This was inferred from the contact names, not stated by the authors: the sets of names are identical in these pairs, while no other
pair shares more than about two thirds of the names. For sub-P01 and sub-P03 no match was found in these three datasets. The tasks and
recordings differ. Do not count these people twice when pooling datasets.

## Source
OSF project "Dataset: Decoding brain-wide signatures of uninformed choices for BCI assisted decision-making": https://osf.io/pex8r (doi:10.17605/OSF.IO/PEX8R). Data of:
- Gimple et al., "Decoding brain-wide signatures of information coding during decision-making", iScience 30(1), 118544, https://doi.org/10.1016/j.isci.2026.118544 (published version).
- Gimple et al. (2025), "Decoding brain-wide signatures of uninformed choices for BCI assisted decision-making", bioRxiv, https://doi.org/10.1101/2025.11.12.688013 (preprint).

Authors' analysis code, linked from the OSF wiki: https://github.com/GimpleSophia/Decoding-brain-wide-signatures-of-uninformed-choices-for-BCI-assisted-decision-making

## License
CC BY 4.0, as stated on the OSF project (see LICENSE). Credit the authors and cite the paper and the OSF project.

## Ethics
Participants volunteered to participate in the research and signed an informed consent form. The study was approved by the
review board of Maastricht University and Epilepsy Center Kempenhaeghe (METC 20180451).

## Sampling rate (Oct 2026)

SamplingFrequency is 1024 Hz, the value the authors set in their analysis code for these data (`eeg_sr=1024`, commented
"sampling rate of the eeg data", in `Load_data_Extract_features.py`: https://github.com/GimpleSophia/Decoding-brain-wide-signatures-of-uninformed-choices-for-BCI-assisted-decision-making).
The published paper and the preprint name the Micromed SD LTM amplifiers but do not state a sampling rate. Up to Oct 2026 this copy gave a
rate derived from the release's LSL timestamps (1023.998-1024.123 Hz; external review by J. Gadonneix, issue 2). Those
timestamps are receive times of the recording computer: they are not monotonic (90-3,964 backward steps per run, down to
-36 ms; 2-46 ms from a straight line), and the rates derived from them scatter around 1024 Hz (4 of 6 runs within 7 ppm, at
most +120 ppm in sub-P01) without a common offset, so they measure the computer clock, not the amplifier. The samples are
contiguous. Changed together: .vhdr SamplingInterval 976.5625 us (plain git files: the deposited headers, verified against their
annex keys, with only this line changed), _ieeg.json SamplingFrequency and RecordingDuration (the timestamp rate is kept in
SubjectArtefactDescription), channels.tsv sampling_frequency, events.tsv onset = sample / 1024 and duration (the `sample`
column is unchanged; onsets move by at most 45 ms, at the end of sub-P01), participants.tsv duration_s. Data unchanged.
Evidence: code/sampling_lsl_timestamps.json (fc_lsl626.py); script code/sampling_nominal_fs.py; per-run report
code/sampling_nominal_fs_report.json.
