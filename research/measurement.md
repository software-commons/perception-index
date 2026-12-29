# Measurement boundary

Read governance and README at software-commons/measurement-index 79f05df1eb3cf8440e07d179dd9fdad98fdba62d. The development snapshot is a scope reference only. No explicitly stable contract identified. No external bindings. Source definitions below are local proposals for capture. Preserve reported strings and conditions verbatim, including denominators and units where available. Null means unknown. No official semantics or computations are implemented.

All eight tests are **deferred**. Each requires a separately qualified capability and pinned source definitions. Until then inspect original values only. Exact context equality cannot establish comparability.

| Test | Field and use | Definition to retain | Required capability and future assertion |
|---|---|---|---|
| M1 | outcome, baseline / detection | Reported hits divided by eligible signal trials, with false alarms separate | Eligible count and proportion. Check 3/4 versus 3/0, refusing zero denominator. |
| M2 | threshold, definition / discrimination | Source rule for first qualifying step or fitted crossing | Threshold estimator and scale direction. Distinguish first step at 3/4 from interpolated crossing. Reject pooling. |
| M3 | geometry, site / localization | Reported separation in source reference frame | Spatial units and frame transforms. Refuse pixels to visual angle without pitch and distance. |
| M4 | timing, exposure / integration | Signed onset difference using source clock and event definitions | Duration and clock anchors. Reverse order and check sign. Refuse unsynchronized clocks. |
| M5 | signal, alternative, background / transfer | Source intensity, reference and calibration | Stimulus units and scale mappings. Reject sound level conversion without reference. |
| M6 | response, criterion / distinguish | Task alternatives and success rule | Criterion vocabulary and chance model. Keep yes/no and forced choice separate. |
| M7 | outcome, limitations / find | Source interval, coverage level and sampling unit | Uncertainty model. Keep SD distinct from SE and reject missing sample size for conversion. |
| M8 | device, population, feedback, channels / transfer | Source comparison protocol and configuration | Instrument equivalence and protocol compatibility. Deny different headset certification without calibration, even with identical labels. |

## Resumption in a future assignment

First run `python -B -m unittest discover -s tests -p test_index.py -k measurement_boundary` in the documented environment. Verify independent qualification, current authorization and withdrawals of the completed Measurement edition. Pin immutable release, digest and exact targets. Recheck any provisional mappings from scratch. Run M1 through M8 for available capabilities, with absent, incompatible and unqualified controls for each. Keep unavailable capabilities deferred. Recheck every affected claim and operation under fresh review before acceptance.
