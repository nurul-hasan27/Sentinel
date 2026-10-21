"""routetable.py — read bmcweb's source and list every web route with the privileges it declares.
Plain English: bmcweb says, next to each page, who may open it (".privileges(...)"). This reads those statements
straight from the source code of the exact bmcweb version in the image, so the prober can check the running BMC
against what the code itself promises. Static parsing only; nothing is run. Docs: docs/adr/0024-route-prober.md"""
from __future__ import annotations
import json, re, sys
from pathlib import Path

ROLE_PRIVS = {   # redfish-core/include/privileges.hpp (userRole -> privileges), read once by hand and kept in sync by a unit test
    "Administrator": {"Login", "ConfigureManager", "ConfigureSelf", "ConfigureUsers", "ConfigureComponents"},
    "Operator": {"Login", "ConfigureSelf", "ConfigureComponents"},
    "ReadOnly": {"Login", "ConfigureSelf"},
    "Anonymous": set(),
}


def _balanced(text: str, i: int) -> tuple[str, int]:
    """text[i] must be '('; returns (inside, index after the matching ')'). Strings and comments are skipped."""
    assert text[i] == "("
    depth, j, n = 0, i, len(text)
    while j < n:
        c = text[j]
        if c == '"':
            j += 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
        elif text.startswith("//", j):
            j = text.find("\n", j)
            if j < 0: break
            continue
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[i + 1:j], j + 1
        j += 1
    raise ValueError("unbalanced parentheses")


def parse_registry(path: Path) -> dict[str, list[list[str]]]:
    """privilege_registry.hpp -> {symbol: [[priv, ...], ...]}; e.g. getAccountService -> [["Login"]] ({} = no authentication)."""
    s = path.read_text()
    sets: dict[str, list[list[str]]] = {}
    for m in re.finditer(r"const std::array<Privileges,\s*\d+>\s+(privilegeSet\w+)\s*=\s*\{\{(.*?)\}\};", s, re.S):
        body = m.group(2)
        items = re.findall(r"\{([^{}]*)\}", body)
        sets[m.group(1)] = [re.findall(r'"([A-Za-z]+)"', it) for it in items]
    out: dict[str, list[list[str]]] = {}
    for m in re.finditer(r"const static auto&\s+(\w+)\s*=\s*(privilegeSet\w+);", s):
        out[m.group(1)] = sets[m.group(2)]
    return out


def _unquote_route(expr: str) -> str:
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', expr)
    return "".join(parts)


def parse_routes(root: Path, registry: dict[str, list[list[str]]]) -> list[dict]:
    rows = []
    files = [p for p in sorted(root.rglob("*")) if p.suffix in (".hpp", ".cpp") and not any(x in p.parts for x in ("test", ".pc", "subprojects", "build"))]
    for f in files:
        text = f.read_text(errors="replace")
        for m in re.finditer(r"BMCWEB_ROUTE\s*\(", text):
            line = text.count("\n", 0, m.start()) + 1
            try:
                args, end = _balanced(text, m.end() - 1)
            except ValueError:
                continue
            route = _unquote_route(args.split(",", 1)[1]) if "," in args else ""
            if not route.startswith("/"):
                continue
            # the chain that follows: .privileges(...) .methods(...)
            chain_end = text.find(")(", end)
            chain = text[end:chain_end + 1] if chain_end > 0 else text[end:end + 600]
            privs, how = None, "none"
            pm = re.search(r"\.privileges\s*\(", chain)
            if pm:
                inner, _ = _balanced(chain, pm.end() - 1)
                inner = " ".join(inner.split())
                sym = re.fullmatch(r"redfish::privileges::\s*(\w+)", inner)
                if sym:
                    privs, how = registry.get(sym.group(1)), f"registry:{sym.group(1)}"
                    if privs is None: how = f"registry-unknown:{sym.group(1)}"
                else:
                    items = re.findall(r"\{([^{}]*)\}", inner)
                    privs, how = [re.findall(r'"([A-Za-z]+)"', it) for it in items] if inner.replace(" ", "") != "{}" else [[]], "override"
            mm = re.search(r"\.methods\s*\(", chain)
            methods = sorted({v.upper().rstrip("_") for v in re.findall(r"verb::(\w+)", _balanced(chain, mm.end() - 1)[0])}) if mm else []
            ws = not methods or ".websocket" in chain or "websocket" in f.name or "kvm" in f.name or "console" in f.name
            rows.append({"route": route, "methods": methods, "privilege_sets": privs, "how": how, "source": f"{f.relative_to(root)}:{line}", "websocket": bool(ws)})
    return rows


ANON_GET = {"/redfish", "/redfish/v1", "/redfish/v1/odata", "/redfish/v1/$metadata"}      # include/authentication.hpp isOnAllowlist
ANON_POST = {"/redfish/v1/SessionService/Sessions", "/redfish/v1/SessionService/Sessions/Members", "/login"}


def allowed(privilege_sets: list[list[str]] | None, role_privs: set[str]) -> bool:
    """An authenticated user may call the route when the code declares no privileges, or when one declared set is contained in the user's privileges
    (an empty declared set needs no privilege, only a login) - baserule.hpp checkPrivileges."""
    if not privilege_sets:
        return True
    return any(set(s) <= role_privs for s in privilege_sets)


def anonymous_ok(route: str, method: str) -> bool:
    url = route.rstrip("/") or "/"
    return (method == "GET" and url in ANON_GET) or (method == "POST" and url in ANON_POST)


def expected(row: dict, method: str, identity: str) -> str:
    """'allow' or 'deny' for (route row, method, identity in ROLE_PRIVS)."""
    if identity == "Anonymous":
        return "allow" if anonymous_ok(row["route"], method) else "deny"
    return "allow" if allowed(row["privilege_sets"], ROLE_PRIVS[identity]) else "deny"


def build(src: Path) -> dict:
    reg = parse_registry(src / "redfish-core/include/registries/privilege_registry.hpp")
    rows = parse_routes(src, reg)
    return {"format": "sentinel.routetable/v1", "source_root": str(src), "registry_symbols": len(reg), "routes": rows}


if __name__ == "__main__":
    src = Path(sys.argv[1]); out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    t = build(src); print(f"{len(t['routes'])} route declarations, {sum(len(r['methods']) for r in t['routes'])} route/method pairs")
    unknown = [r for r in t["routes"] if r["privilege_sets"] is None]
    print(f"{len(unknown)} without a readable privilege statement")
    if out: out.write_text(json.dumps(t, indent=1))
