# Block · observe/metrics-check
Status: prototype · Features: F5 · Since: P08 · **EMULATED BMC**

## In plain words
The BMC serves a page of numbers in the format monitoring tools read (OpenMetrics, used by Prometheus): decisions made, safety holds open, ledger size, witness state, the cooling unit, rack power and energy. This block reads that page, has the official reader parse it, compares a few numbers with the BMC's own answers, and checks that the page can only be read on the BMC itself.

## What happens inside
Opens a TCP connection on the BMC with bash's `/dev/tcp` (the image has no wget or curl) and sends a plain HTTP GET to `127.0.0.1:9101/metrics`, parses the text with `prometheus_client.openmetrics.parser` (the reference parser; needed on the bench only: `pip install prometheus-client`), checks `# EOF`, the content type, a list of expected families, that `sentinel_holds_open` equals the Coordinator's `Holds` and that `sentinel_ledger_entries` is within 20 lines of the ledger file, and reads `/proc/net/tcp` to see whether port 9101 listens on 127.0.0.1 only.

## Honest limits
Prometheus itself (and `promtool`) is not run: only the reference parser. The ledger lines are counted as written, not verified by the exporter. The power and cooling numbers come from models, so they carry the same "emulated" label. A LAN bind is a setting (`bind=` in `/etc/sentinel/exporter.conf`); it is not tested in this block, and if switched on it becomes a documented network door.

## Requires / provides
Requires `bmc.running`; provides `metrics.checked`.

## How it is verified
Story E40; unit tests in `tests/`; the C++ tests of `sentinel-exporter`.
