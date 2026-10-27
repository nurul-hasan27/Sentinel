"""peer.py — bench-side helpers for the two-BMC pair (P08, A2): read a BMC's pair state over the forwarded port, write its pair configuration.
Plain English: the pair service on each emulated BMC answers "what is your role?" on a port the bench can reach. These helpers ask that question and set the pair up.
EMULATED: the link between the BMCs is the bench host's network, not a dedicated link. Docs: docs/adr/0041-peer-failover-prototype.md."""
import httpx

from .satellite import ports_for

PEER_GUEST_PORT = 8090
HOST_ADDR = "10.0.2.2"          # the emulated BMC's name for this Mac (QEMU user-mode networking)


async def peer_state(n: int, timeout_s: float = 2.0) -> dict | None:
    """The pair service's own view of instance n, or None if it does not answer (frozen, killed, not started)."""
    try:
        async with httpx.AsyncClient(timeout=timeout_s) as c:
            r = await c.get(f"http://127.0.0.1:{ports_for(n)['peer']}/peer/state")
            return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def conf_text(n: int, partner: int, role: str, missed_ms: int = 5000, imminent_ms: int = 10000, startup_wait_ms: int = 300000) -> str:
    """Contents of /etc/sentinel/peer.conf for instance n (its partner is reached through the host's forwarded port)."""
    return (f"id=bmc{n}\nrole={role}\npeer={HOST_ADDR}:{ports_for(partner)['peer']}\nport={PEER_GUEST_PORT}\n"
            f"missed_ms={missed_ms}\nimminent_ms={imminent_ms}\nstartup_wait_ms={startup_wait_ms}\n")
