import importlib.util, pathlib
spec = importlib.util.spec_from_file_location("soak", pathlib.Path(__file__).parents[1] / "block.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

SHOW = "Id=a.service\nMainPID=10\nNRestarts=0\n\nId=b.service\nMainPID=0\nNRestarts=0\n\nId=c.service\nMainPID=11\nNRestarts=2\n"


def test_show_parsing_skips_units_without_a_process():
    assert m.parse_show(SHOW) == {"a.service": (10, 0), "c.service": (11, 2)}


def test_journal_size_units():
    assert m.journal_bytes("Archived and active journals take 8.0M in the file system.") == 8 * 1024 * 1024
    assert m.journal_bytes("Archived and active journals take up 8M in the file system.") == 8 * 1024 * 1024      # the wording on the BMC image
    assert m.journal_bytes("nothing") is None


def sample(t, pss_a, restarts_c=2, oom=0):
    show = f"Id=a.service\nMainPID=10\nNRestarts=0\n\nId=c.service\nMainPID=11\nNRestarts={restarts_c}\n"
    return m.parse_sample(show, f"PSS 10 {pss_a} 7\nPSS 11 500 3\nMEM 1000 2000\nOOM {oom}\nJOURNAL Archived and active journals take 1.0M in the file system.\nBOOT x", t)


def test_sample_fields():
    s = sample(5, 1000)
    assert s["units"]["a.service"] == {"pid": 10, "restarts": 0, "pss_kb": 1000, "fds": 7} and s["mem_avail_kb"] == 1000 and s["journal_bytes"] == 1024 * 1024


def test_short_run_is_not_judged_for_growth():
    r = m.summarise([sample(i * 60, 1000 + i * 100) for i in range(10)])
    assert r["growth_judged"] is False and r["worst_growth_pct"] == 0.0


def test_long_run_flags_growth_and_restarts():
    ss = [sample(i * 600, 1000 if i < 10 else 1100, restarts_c=2 if i < 20 else 3) for i in range(40)]
    r = m.summarise(ss, 5.0, 4.0)
    assert r["growth_judged"] and r["units"]["a.service"]["growth_pct"] == 10.0 and r["worst_growth_pct"] == 10.0
    assert r["restarts"] == {"c.service": 1}
    assert m.summarise(ss, 5.0, 4.0, {"c.service"})["restarts"] == {}


def test_oom_counted():
    assert m.summarise([sample(i, 1000, oom=1 if i == 3 else 0) for i in range(5)])["oom_lines"] == 1


def boot_sample(t, boot, pss, restarts=0):
    show = f"Id=a.service\nMainPID=10\nNRestarts={restarts}\n\nId=dropbear@1.service\nMainPID=12\nNRestarts=0\n"
    return m.parse_sample(show, f"PSS 10 {pss} 7\nPSS 12 600 3\nMEM 1000 2000\nOOM 0\nBOOT {boot}", t)


def test_restart_counter_reset_by_a_bmc_restart_is_not_a_service_restart_and_growth_across_boots_is_seen():
    ss = []
    for b in range(4):
        ss += [boot_sample(b * 300 + i * 20, f"boot{b}", 1000 + b * 100, restarts=0) for i in range(8)]
    r = m.summarise(ss, 5.0, 4.0)
    assert r["boots"] == 4 and r["restarts"] == {} and "dropbear@1.service" not in r["units"]
    assert r["across_boots_judged"] and r["units"]["a.service"]["across_boots_growth_pct"] == 30.0 and r["worst_across_boots_growth_pct"] == 30.0
    assert r["growth_judged"] is False      # no single boot lasted min_hours


def test_a_long_last_boot_is_judged_inside_that_boot():
    ss = [boot_sample(i * 20, "b0", 1000) for i in range(8)] + [boot_sample(1000 + i * 600, "b1", 1000 if i < 3 else 1200) for i in range(40)]
    r = m.summarise(ss, 5.0, 4.0)
    assert r["growth_judged"] and r["units"]["a.service"]["worst_in_boot_growth_pct"] == 20.0
