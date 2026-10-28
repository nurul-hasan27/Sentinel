# Block · core/hold-release-redfish
Status: prototype · Features: C2, C3 · Since: P09 · **emulated BMC, not real hardware**

## In plain words
Until now a hold could be released with two **signed approvals** (E32). This block adds the second way an operator expects: log in to the BMC's web interface. The BMC takes the name and role from the login. Two different people with an Operator or Administrator role release the hold; a read-only account cannot; the same person twice counts once; and a call made straight to the Coordinator by someone with a root shell is refused because it does not come from the web service.

## What happens inside
`create-users` makes the accounts through the account service. `approve` posts to `/redfish/v1/Managers/bmc/Actions/Oem/Sentinel.ReleaseHold/` (bmcweb patch 0008) as one user; the patch passes `req.session->username` and `req.userRole` to the Coordinator method `ApproveHoldRelease`. The Coordinator finds the caller's systemd unit from its process id (cgroup file) and accepts only `bmcweb.service`. `direct` calls the method over SSH as root and expects `caller-not-bmcweb`.

## Honest limits
bmcweb runs as root on OpenBMC, so a root attacker can start a process that looks like it, or alter bmcweb: the unit check is a label against mistakes and non-root callers, **not a defence against a hostile root**. The count of first approvals is kept in memory (a Coordinator restart forgets it); the ledger keeps every approval. Roles are bmcweb's Administrator/Operator/ReadOnly; "a role different from the one that caused the hold" in the P07 exit criterion is **not** implemented (holds have no causing role): see DEVIATIONS.

## Requires / provides
Requires `bmc.running` and an open hold; provides `hold.release.tried`.

## How it is verified
Unit tests here; Coordinator C++ tests (6); story E32b.
