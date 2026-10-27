import pytest
from sentinel import carbon


def test_one_kwh_times_the_intensity():
    r = carbon.estimate(3_600_000, "GB-2024")
    assert r["energy_kwh"] == 1.0 and r["g_co2e"] == 125 and "estimate" in r["label"]


def test_zero_energy_is_zero_carbon_and_negative_is_refused():
    assert carbon.estimate(0, "US-2023")["g_co2e"] == 0
    with pytest.raises(ValueError): carbon.estimate(-1, "US-2023")


def test_unknown_region_is_an_error_naming_the_known_ones():
    with pytest.raises(KeyError, match="GB-2024"): carbon.estimate(1, "XX")


def test_projection_is_labelled_and_scales_linearly():
    p = carbon.project(1000, 24, "GB-2024")
    assert abs(p["energy_kwh"] - 24) < 1e-9 and abs(p["g_co2e"] - 3000) < 1e-6 and p["label"].startswith("projection")


def test_every_region_in_the_shipped_table_has_a_source_and_a_date():
    for r in carbon.load_regions().values():
        assert r["url"].startswith("https://") and r["retrieved"] and r["g_co2_per_kwh"] > 0


def test_a_region_entry_without_a_source_is_rejected(tmp_path):
    f = tmp_path / "g.json"; f.write_text('{"regions":[{"id":"A","g_co2_per_kwh":1,"year":2024}]}')
    with pytest.raises(ValueError): carbon.load_regions(f)
