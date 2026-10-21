"""shield/first-login — is the factory password forced to change? Plain English: does the new key card only open the lobby?
README: blocks/shield/first-login/README.md"""
import httpx
from sentinel.sdk import Assertion, Block

PAGE = "/redfish/v1/Systems"
ACCOUNT = "/redfish/v1/AccountService/Accounts/root"


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        acc = await b.redfish.get(ACCOUNT)
        required = bool(acc["body"].get("PasswordChangeRequired"))
        before = await b.redfish.get(PAGE)
        msg = ""
        for ext in before["body"].get("error", {}).get("@Message.ExtendedInfo", []):
            msg = ext.get("MessageId", "") or msg
        out = {"password_change_required": required, "page_status_before": before["status"], "message_id": msg, "page_status_after": None, "ssh_ok": None}
        ctx.emit(title_plain=("Factory password must be changed first" if required else "Factory password works as it is: never forced to change"),
                 result=f"PasswordChangeRequired={required}; GET {PAGE} -> HTTP {before['status']}" + (f" ({msg})" if msg else ""),
                 frm="operator", to="bmcweb", kind="decision", status="ok" if required else "fail", ref="first-login:state",
                 plain=("With the factory password only the password-change page opens; every other page answers 403 until a new password is set." if required else
                        "Anyone who knows the public factory password gets full administrator access, and nothing ever asks them to change it."),
                 detail_eng="bmcweb: PAM_NEW_AUTHTOK_REQD / D-Bus UserPasswordExpired -> session limited to ConfigureSelf (include/dbus_privileges.hpp); shadow last-change field decides.")
        if p["change"] and required:
            r = await b.redfish.client.patch(ACCOUNT, json={"Password": p["new_password"]})
            b.sink({"probe": "redfish", "ref": "first-login:patch", "text": f"PATCH {ACCOUNT} Password -> {r.status_code}", "raw": {"status": r.status_code},
                    "event": {"plane": "shield", "block_id": "shield/first-login", "from": "operator", "to": "bmcweb", "kind": "send", "status": "ok" if r.status_code in (200, 204) else "fail",
                              "title_plain": "A new password was set for root", "result": f"HTTP {r.status_code}", "plain": "The administrator chose their own password through the only page that was open.",
                              "source": {"probe": "redfish", "ref": "first-login:patch"}}})
            if r.status_code in (200, 204):
                b.use_password(p["new_password"])
                after = await b.redfish.get(PAGE)
                out["page_status_after"] = after["status"]
                if getattr(b, "conn", None) is None and hasattr(b, "open_ssh_probes"):
                    try: await b.open_ssh_probes(); out["ssh_ok"] = True
                    except Exception: out["ssh_ok"] = False
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("password change requirement matches", o["password_change_required"] == p["expect_forced"], f"PasswordChangeRequired={o['password_change_required']}, expected {p['expect_forced']}")]
        if p["expect_forced"]:
            a.append(Assertion("normal pages refused before the change (403)", o["page_status_before"] == 403, f"HTTP {o['page_status_before']}"))
            if p["change"]:
                a.append(Assertion("normal pages work after the change", o["page_status_after"] == 200, f"HTTP {o['page_status_after']}"))
        else:
            a.append(Assertion("normal pages work with the factory password (this is the finding)", o["page_status_before"] == 200, f"HTTP {o['page_status_before']}"))
        return a
