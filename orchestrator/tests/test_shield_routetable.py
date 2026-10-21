"""route table parser: unit tests on small made-up sources (the real source is exercised by the live sweep)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sentinel.shield import routetable as rt

REG = """
const std::array<Privileges, 1> privilegeSetLogin = {{
    {"Login"}
}};
const std::array<Privileges, 1> privilegeSetConfigureUsers = {{
    {"ConfigureUsers"}
}};
const std::array<Privileges, 2> privilegeSetLoginOrNoAuth = {{
    {"Login"},
    {}
}};
const static auto& getThing = privilegeSetLogin;
const static auto& patchThing = privilegeSetConfigureUsers;
const static auto& getOpen = privilegeSetLoginOrNoAuth;
"""

SRC = """
void f(App& app) {
    BMCWEB_ROUTE(app, "/redfish/v1/Thing/<str>/")
        .privileges(redfish::privileges::getThing)
        .methods(boost::beast::http::verb::get)(handler);
    BMCWEB_ROUTE(
        app,
        "/redfish/v1/Thing/")
        .privileges(
            redfish::privileges::
                patchThing)
        .methods(boost::beast::http::verb::patch, boost::beast::http::verb::delete_)(handler);
    BMCWEB_ROUTE(app, "/x/") .privileges({{"ConfigureManager"}, {"ConfigureSelf"}}) .methods(boost::beast::http::verb::post)(h);
    BMCWEB_ROUTE(app, "/y/") .privileges({}) .methods(boost::beast::http::verb::get)(h);
    BMCWEB_ROUTE(app, "/z/") .methods(boost::beast::http::verb::get)(h);
}
"""


def table(tmp_path):
    (tmp_path / "reg.hpp").write_text(REG); (tmp_path / "src.hpp").write_text(SRC)
    reg = rt.parse_registry(tmp_path / "reg.hpp")
    return reg, {r["route"]: r for r in rt.parse_routes(tmp_path, reg)}


def test_registry_symbols_and_empty_set_are_read(tmp_path):
    reg, _ = table(tmp_path)
    assert reg["getThing"] == [["Login"]] and reg["patchThing"] == [["ConfigureUsers"]] and reg["getOpen"] == [["Login"], []]


def test_routes_methods_and_privileges_including_multiline_and_overrides(tmp_path):
    _, t = table(tmp_path)
    assert t["/redfish/v1/Thing/<str>/"]["privilege_sets"] == [["Login"]]
    assert t["/redfish/v1/Thing/"]["methods"] == ["DELETE", "PATCH"] and t["/redfish/v1/Thing/"]["privilege_sets"] == [["ConfigureUsers"]]
    assert t["/x/"]["privilege_sets"] == [["ConfigureManager"], ["ConfigureSelf"]] and t["/x/"]["how"] == "override"
    assert t["/y/"]["privilege_sets"] == [[]]
    assert t["/z/"]["privilege_sets"] is None


def test_expectations_by_role(tmp_path):
    _, t = table(tmp_path)
    thing, patch, x, y, z = (t[k] for k in ("/redfish/v1/Thing/<str>/", "/redfish/v1/Thing/", "/x/", "/y/", "/z/"))
    assert [rt.expected(thing, "GET", i) for i in ("Anonymous", "ReadOnly", "Administrator")] == ["deny", "allow", "allow"]
    assert [rt.expected(patch, "PATCH", i) for i in ("ReadOnly", "Operator", "Administrator")] == ["deny", "deny", "allow"]
    assert rt.expected(x, "POST", "ReadOnly") == "allow"          # ConfigureSelf is enough for one declared set
    assert rt.expected(y, "GET", "ReadOnly") == "allow" and rt.expected(y, "GET", "Anonymous") == "deny"   # an empty set needs a login, not a privilege
    assert rt.expected(z, "GET", "ReadOnly") == "allow"


def test_anonymous_allowlist():
    assert rt.anonymous_ok("/redfish/v1/", "GET") and rt.anonymous_ok("/redfish/v1/$metadata/", "GET")
    assert rt.anonymous_ok("/redfish/v1/SessionService/Sessions/", "POST") and not rt.anonymous_ok("/redfish/v1/Systems/", "GET")
    assert not rt.anonymous_ok("/redfish/v1/", "POST")


def test_balanced_skips_strings_and_comments():
    s = 'f(a, "x)y", // )\n b)'
    inner, end = rt._balanced(s, 1)
    assert inner.startswith("a,") and s[end:] == ""
