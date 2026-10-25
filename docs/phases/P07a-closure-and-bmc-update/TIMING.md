# P07a task 10 · One-step against staged: how long is the device out of service (E36)

**How to read the two columns.** *One-step: out of service* is the time from the first byte of the update to the device answering again on the new firmware (update start to ready; it is not a probe of the device being unreachable). *Staged: out of service* is the reset only; its 3.0 s is the silence that the emulated device is configured to have while it restarts (`dark_s = 3.0`), so the 3 s is a setting; what the measurement shows is that the staged window does **not include the transfer**, which grows with the image.

Emulated device and an emulated slow management link; every number below is read from the device's own events in the run bundles (`evidence/P07a/final/e36a-*` to `e36d-*`). **Not real hardware timings.** The last section is a straight-line MODEL, not a measurement.

## Link set to 8000 bytes per second (e36a-timing-slow-link)

| image size | one-step: transfer | one-step: out of service | staged: copy while running | staged: out of service | device silent after reset |
|---|---|---|---|---|---|
| 16 KiB | 11.03 s | **14.35 s** | 10.27 s | **3.0 s** | 3.002 s |
| 64 KiB | 38.76 s | **42.09 s** | 42.74 s | **3.0 s** | 3.0 s |
| 256 KiB | 124.52 s | **128.01 s** | 120.68 s | **3.0 s** | 3.003 s |

**The link is NOT the bottleneck in this run: the protocol round trips are (the fastest run reached about 2.5 KB/s), so this run says nothing about link rate and gives no model.**

Fit of the one-step window to a straight line in the image size: **9.2 s + 477.3 s per MiB** (about 2.15 KB/s of effective transfer, against 8 KB/s set on the link: the rest is protocol and framing overhead). Staged window: mean **3.0 s**, independent of the size. Fit error: the largest distance of a measured point from the line is **3.1 s (the 64 KiB point, 7.4 %)**; the largest relative error is about 16 % at the 16 KiB point (2.3 s off), with 3 sizes. (Corrected after the review: the earlier text mixed the two points.)

## Link set to 32000 bytes per second (e36b-timing-faster-link)

| image size | one-step: transfer | one-step: out of service | staged: copy while running | staged: out of service | device silent after reset |
|---|---|---|---|---|---|
| 64 KiB | 38.73 s | **42.22 s** | 31.99 s | **3.0 s** | 3.002 s |
| 256 KiB | 116.14 s | **119.62 s** | 88.56 s | **3.0 s** | 3.002 s |

**The link is NOT the bottleneck in this run: the protocol round trips are (the fastest run reached about 2.5 KB/s), so this run says nothing about link rate and gives no model.**

Fit of the one-step window to a straight line in the image size: **16.3 s + 412.8 s per MiB** (about 2.48 KB/s of effective transfer, against 32 KB/s set on the link: the rest is protocol and framing overhead). Staged window: mean **3.0 s**, independent of the size. Fit error: a line through only 2 sizes fits exactly, so **no fit error can be stated** from this run.

## Link set to 1000 bytes per second (e36c-timing-binding-1000)

| image size | one-step: transfer | one-step: out of service | staged: copy while running | staged: out of service | device silent after reset |
|---|---|---|---|---|---|
| 16 KiB | 31.45 s | **34.97 s** | 28.07 s | **3.0 s** | 3.002 s |
| 64 KiB | 104.9 s | **108.41 s** | 106.14 s | **3.0 s** | 3.001 s |
| 128 KiB | 198.54 s | **201.9 s** | 203.5 s | **3.0 s** | 3.003 s |

**The link is the bottleneck in this run (it is clearly slower than the fastest speed the protocol reached in any run, about 2.5 KB/s).**

Fit of the one-step window to a straight line in the image size: **11.6 s + 1524.6 s per MiB** (about 0.67 KB/s of effective transfer, against 1 KB/s set on the link: the rest is protocol and framing overhead). Staged window: mean **3.0 s**, independent of the size. Fit error: the largest distance of a measured point from the line is **1.3 s (2.1 % of that point)** with 3 sizes.

## Link set to 2000 bytes per second (e36d-timing-binding-2000)

| image size | one-step: transfer | one-step: out of service | staged: copy while running | staged: out of service | device silent after reset |
|---|---|---|---|---|---|
| 16 KiB | 21.04 s | **24.37 s** | 17.18 s | **3.0 s** | 3.002 s |
| 64 KiB | 70.79 s | **74.13 s** | 70.1 s | **3.0 s** | 3.003 s |
| 128 KiB | 127.24 s | **130.57 s** | 124.49 s | **3.0 s** | 3.003 s |

**The link is the bottleneck in this run (it is clearly slower than the fastest speed the protocol reached in any run, about 2.5 KB/s).**

Fit of the one-step window to a straight line in the image size: **10.7 s + 967.3 s per MiB** (about 1.06 KB/s of effective transfer, against 2 KB/s set on the link: the rest is protocol and framing overhead). Staged window: mean **3.0 s**, independent of the size. Fit error: the largest distance of a measured point from the line is **2.8 s (6.6 % of that point)** with 3 sizes.

## MODEL (extrapolation, not a measurement)

Built only from the runs where the link really was the bottleneck. Assumes the same protocol and overhead at larger sizes and a link as slow as the emulated one; a real link, device and image will differ. Shown only to illustrate the shape: one-step grows with the image, staged does not.

| link set to | image size | one-step window (model) | staged window (model) |
|---|---|---|---|
| 1 KB/s | 1 MiB | 1536 s (25.6 min) | 3.0 s |
| 1 KB/s | 16 MiB | 24405 s (406.7 min) | 3.0 s |
| 1 KB/s | 64 MiB | 97584 s (1626.4 min) | 3.0 s |
| 2 KB/s | 1 MiB | 978 s (16.3 min) | 3.0 s |
| 2 KB/s | 16 MiB | 15487 s (258.1 min) | 3.0 s |
| 2 KB/s | 64 MiB | 61918 s (1032.0 min) | 3.0 s |

Check of the model's premise: doubling the link from 1 to 2 KB/s cut the fitted time per MiB from 1525 s to 967 s, a factor of 1.58, not 2: a fixed protocol cost per chunk remains on top of the link time. So the shape (one-step grows with the image, staged does not) is solid; the absolute numbers are specific to this emulator.

What is NOT shown: real link rates, real image sizes, real device activation times, hardware power and thermal effects, or a device that stays serving during staging (the emulated device we wrote does).
