# P07a task 10 · One-step against staged: how long is the device out of service (E36)

Emulated device and an emulated slow management link; every number below is read from the device's own events in the run bundles (`evidence/P07a/final/e36a-*`, `e36b-*`). **Not real hardware timings.** The last section is a straight-line MODEL, not a measurement.

## Link set to 8000 bytes per second (e36a-timing-slow-link)

| image size | one-step: transfer | one-step: out of service | staged: copy while running | staged: out of service | device silent after reset |
|---|---|---|---|---|---|
| 16 KiB | 11.03 s | **14.35 s** | 10.27 s | **3.0 s** | 3.002 s |
| 64 KiB | 38.76 s | **42.09 s** | 42.74 s | **3.0 s** | 3.0 s |
| 256 KiB | 124.52 s | **128.01 s** | 120.68 s | **3.0 s** | 3.003 s |

Fit of the one-step window to a straight line in the image size: **9.2 s + 477.3 s per MiB** (about 2.15 KB/s of effective transfer, against 8 KB/s set on the link: the rest is protocol and framing overhead). Staged window: mean **3.0 s**, independent of the size.

## Link set to 32000 bytes per second (e36b-timing-faster-link)

| image size | one-step: transfer | one-step: out of service | staged: copy while running | staged: out of service | device silent after reset |
|---|---|---|---|---|---|
| 64 KiB | 38.73 s | **42.22 s** | 31.99 s | **3.0 s** | 3.002 s |
| 256 KiB | 116.14 s | **119.62 s** | 88.56 s | **3.0 s** | 3.002 s |

Fit of the one-step window to a straight line in the image size: **16.3 s + 412.8 s per MiB** (about 2.48 KB/s of effective transfer, against 32 KB/s set on the link: the rest is protocol and framing overhead). Staged window: mean **3.0 s**, independent of the size.

## MODEL (extrapolation, not a measurement)

Assumes the same protocol and overhead at larger sizes and a link as slow as the emulated one; a real link, device and image will differ. Shown only to illustrate the shape: one-step grows with the image, staged does not.

| link set to | image size | one-step window (model) | staged window (model) |
|---|---|---|---|
| 8 KB/s | 1 MiB | 487 s (8.1 min) | 3.0 s |
| 8 KB/s | 16 MiB | 7646 s (127.4 min) | 3.0 s |
| 8 KB/s | 64 MiB | 30558 s (509.3 min) | 3.0 s |
| 32 KB/s | 1 MiB | 429 s (7.2 min) | 3.0 s |
| 32 KB/s | 16 MiB | 6621 s (110.4 min) | 3.0 s |
| 32 KB/s | 64 MiB | 26436 s (440.6 min) | 3.0 s |

What is NOT shown: real link rates, real image sizes, real device activation times, hardware power and thermal effects, or a device that stays serving during staging (the emulated device we wrote does).
