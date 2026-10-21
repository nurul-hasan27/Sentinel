"""The BMC's own clock is carried into the trace from journal and D-Bus records (real record shapes from the P03 runs)."""
from sentinel.bench import bmc_time_us


def test_journal_record():
    assert bmc_time_us({"raw": {"__REALTIME_TIMESTAMP": "1792516288287777", "MESSAGE": "x"}}) == 1792516288287777


def test_dbus_record():
    assert bmc_time_us({"raw": {"type": "signal", "timestamp-realtime": 1792516275745131}}) == 1792516275745131


def test_records_without_a_bmc_clock():
    assert bmc_time_us({"raw": {"dir": "tx"}}) is None and bmc_time_us({}) is None and bmc_time_us({"raw": {"__REALTIME_TIMESTAMP": "n/a"}}) is None
