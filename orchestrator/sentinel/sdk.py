"""sdk.py — what a block author needs: Block base class, Context, Assertion.
Plain English: a block is one Lego piece. It prepares, acts on the real emulated BMC,
checks itself and cleans up. It may emit only 'orchestrator' events itself; everything
that happens inside the BMC must come from probes. See docs/DEMO_SYSTEM.md section 2."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Assertion:
    name: str
    ok: bool
    detail: str = ""


@dataclass
class Context:
    emitter: Any
    bench: Any
    vars: dict
    run_dir: Path
    capabilities: set = field(default_factory=set)
    block_id: str = ""
    plane: str = "system"
    outputs: dict = field(default_factory=dict)

    def emit(self, *, title_plain: str, result: str, kind: str = "process", status: str = "ok",
             frm: str = "operator", to: str = "operator", ref: str = "block", **extra):
        """Orchestrator-sourced event (the block describing its own action)."""
        return self.emitter.emit(plane=self.plane, block_id=self.block_id, **{"from": frm, "to": to},
                                 kind=kind, title_plain=title_plain, result=result, status=status,
                                 source={"probe": "orchestrator", "ref": ref}, **extra)


class Block:
    """Subclass as `class Impl(Block)` in blocks/<plane>/<name>/block.py."""
    async def setup(self, ctx: Context, params: dict) -> None: ...
    async def run(self, ctx: Context, params: dict) -> dict: return {}
    async def verify(self, ctx: Context, params: dict) -> list[Assertion]: return []
    async def teardown(self, ctx: Context, params: dict) -> None: ...
