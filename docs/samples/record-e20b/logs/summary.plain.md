# e20b-update-one-pass — PASSED

_emulated, not real hardware_

The BMC updates the emulated accelerator's firmware from 1.0.0 to 1.1.0 in one go: the gate asks the Coordinator first, the image goes into the spare bank and is checked by the device, the device restarts on it, the trust plane checks it again with the signed values for 1.1.0, and after a healthy window the update is confirmed. Emulated device, test keys; not real hardware.

**1. Switch the BMC on and wait until it is ready** [ok] Starts the emulated BMC and waits until its web interface answers.
**2. Show what the BMC has been told to trust** [ok] Lists the trust anchors (the only certificate authorities the BMC will accept), the signed known-good firmware values, and the key that signs those values.
**3. Attach an emulated device that can prove (or fake) who it is** [ok] Plugs one or two pretend devices into the BMC. Each one answers the BMC's identity questions in its own way: genuine, a copied certificate without the secret key, tampered firmware, an unknown maker, or a device that never answers.
**4. Read the BMC's verdict on a device, and at which step it was refused** [ok] Waits for the Safety Coordinator's conclusion about an attached device (trusted, rejected or quarantined), shows why in plain words, and works out from the real wire traffic exactly which identity step the device failed at.
**5. (pause)** The device runs firmware 1.0.0 and is trusted. Now the operator sends 1.1.0.
**6. Send new firmware to the accelerator (one step, or staged first)** [ok] The operator hands a firmware package to the BMC. The BMC first asks the Safety Coordinator whether an update may start, then sends the new firmware to the device, which checks it and stores it in its spare bank. A staged package waits there until the device is reset.
**7. Check that the new firmware proved itself after the update** [ok] After the device restarts on the new firmware, the BMC must start a fresh trust session and compare what the device now measures with the signed known-good values for the version we installed. This reads what the BMC concluded.
**8. Watch the health window: confirm the update, or see it rolled back** [ok] After new firmware starts, the BMC watches the device for a set time. If it stays healthy the update is confirmed. If it hangs, fails its trust check or raises a serious error, the BMC puts the previous firmware back by itself, checks that this worked, and sets a hold so a person looks before the next update.
**9. Measure how long something is out of service** [ok] For a firmware update: how long the device had to be taken out of service, and how long it was silent. For the BMC itself: how long its web interface and its shell were unreachable during a full reboot compared with a 'soft' reboot that keeps the kernel.
**10. Check the evidence ledger has not been tampered with** [ok] Copies the BMC's evidence ledger to the laptop and checks it with a separate program: every fingerprint, every link between entries, and the signed checkpoints. If something was changed it names the exact entry.
