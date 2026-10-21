"""bad-package builder: each form is damaged in exactly the advertised way, and the good form verifies."""
import io, sys, tarfile
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sentinel.shield import packages as pk

need_keys = pytest.mark.skipif(not (pk.OUR_PRIV.exists() and pk.UPSTREAM_PRIV.exists()), reason="bench keys not generated (bench/.cache/p06)")


def members(data):
    with tarfile.open(fileobj=io.BytesIO(data)) as tf:
        return {m.name: tf.extractfile(m).read() for m in tf if m.isfile()}


@need_keys
def test_good_package_has_all_files_and_verifies_with_our_key():
    g = pk.build("good")
    assert set(members(g)) == {"image-bmc", "MANIFEST", "publickey", "image-bmc.sig", "MANIFEST.sig", "publickey.sig", "image-full.sig"}
    assert pk.verify_ours(g) and b"KeyType=p06-signing" in members(g)["MANIFEST"]


@need_keys
def test_each_bad_form_is_bad_in_its_own_way():
    good = pk.build("good")
    assert len(pk.build("truncated")) == len(good) // 2
    assert not pk.verify_ours(pk.build("bitflip")) and set(members(pk.build("bitflip"))) == set(members(good))
    assert not any(n.endswith(".sig") for n in members(pk.build("unsigned")))
    w = members(pk.build("wrongkey"))
    assert w["publickey"] == pk.UPSTREAM_PUB.read_bytes() and not pk.verify_ours(pk.build("wrongkey"))
    assert b"purpose=" not in members(pk.build("garbage-manifest"))["MANIFEST"]


def test_unknown_form_is_an_error():
    with pytest.raises(ValueError):
        pk.build("explode")
