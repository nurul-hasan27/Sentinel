# Block · shield/first-login
Status: built · Features: H3 · Since: P06

## In plain words
Checks what a first-time administrator can do with the factory password. On a good image only the "set your own password" page opens until they do; on the default image everything opens and nothing ever asks. Like a hotel key card that only opens the lobby until you set your PIN. Emulated, not real hardware.

## What happens inside (step by step)
1. operator → bmcweb: read the root account (`PasswordChangeRequired`) and try a normal page with the factory password.
2. If a change is required and `change` is on: set a new password through the account page, then adopt it for the rest of the run.
3. Try the normal page again and open the SSH probes (SSH refuses the expired factory password).
```mermaid
sequenceDiagram
  participant O as Operator
  participant B as bmcweb
  O->>B: GET Accounts/root (factory password)
  B-->>O: PasswordChangeRequired true
  O->>B: GET Systems
  B-->>O: 403 PasswordChangeRequired
  O->>B: PATCH Accounts/root Password
  O->>B: GET Systems (new password)
  B-->>O: 200
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect_forced | boolean | true | true on the hardened image, false on the default image (the difference is the finding) |
| change | boolean | true | perform the password change when required |
| new_password | string | Sentinel-P06-ok-2026 | emulated test value |

## Requires / provides
Requires `bmc.running` (boot with `ssh: false` on the hardened image). Provides `password.checked`.

## Engineering detail
bmcweb limits a session whose PAM result is `PAM_NEW_AUTHTOK_REQD` to ConfigureSelf (`include/dbus_privileges.hpp`); user-manager treats shadow last-change 0 as expired. The hardened image sets it in a ROOTFS_POSTPROCESS step (`passwd --expire root` equivalent). `LocalBench.use_password` switches Redfish and SSH credentials.

## Reused vs new code
Reuse: bmcweb and user-manager behaviour (upstream design doc expired-password.md). New: the check and the one-line image step.

## How it is verified
`blocks/shield/first-login/tests`; story E17a on both images.

## Known limits
Only the root account is examined. In-flight upstream work (90598 and others) may change the wording of the messages.

## History
LOG.md (P06).
