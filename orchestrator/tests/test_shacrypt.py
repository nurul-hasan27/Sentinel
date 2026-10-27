"""shacrypt against the test vectors of Drepper's specification ("Unix crypt using SHA-256 and SHA-512")."""
from sentinel.shield.shacrypt import shacrypt
import pytest

VECTORS = [
    ("$5$saltstring", "Hello world!", "$5$saltstring$5B8vYYiY.CVt1RlTTf8KbXBH3hsxY/GNooZaBBGWEc5"),
    ("$5$rounds=10000$saltstringsaltstring", "Hello world!", "$5$rounds=10000$saltstringsaltst$3xv.VbSHBb41AL9AvLeujZkZRBAwqFMz2.opqey6IcA"),
    ("$6$saltstring", "Hello world!", "$6$saltstring$svn8UoSVapNtMuq1ukKS4tPQd8iKwSMHWjl/O817G3uBnIFNjnQJuesI68u4OTLiBFdcbYEdFCoEOfaS35inz1"),
    ("$6$rounds=10000$saltstringsaltstring", "Hello world!", "$6$rounds=10000$saltstringsaltst$OW1/O6BYHV6BcXZu8QVeXbDWra3Oeqh0sbHbbMCVNSnCM/UrjmM0Dp8vOuZeHBy/YTBmSK6H9qs/y3RnOaw5v."),
]


@pytest.mark.parametrize("setting,pw,expected", VECTORS)
def test_specification_vectors(setting, pw, expected):
    assert shacrypt(pw, setting) == expected


def test_a_full_hash_works_as_its_own_setting_and_a_wrong_password_differs():
    h = shacrypt("0penBmc", "$6$abcdefgh")
    assert shacrypt("0penBmc", h) == h and shacrypt("other", h) != h


def test_other_schemes_are_refused():
    with pytest.raises(ValueError):
        shacrypt("x", "$1$salt")
