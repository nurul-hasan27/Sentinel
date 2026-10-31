# Flash and restore (procedure for a person; not run by the kit)
**Danger:** a wrong flash can leave a board unbootable. Do this only on a board you may lose. Read the vendor's recovery notes first.

1. **Read the original flash first** with an external programmer and a chip clip (for example flashrom with a CH341A or similar; your lab's tool). Read it twice and compare the two files; save with the board serial in the file name and note the sha256.
2. **Check the image** you will write: it must be one of the released images (`evidence/P09/` names the sha256 of s17 and s17-hardened). Do not use an image from an unknown source.
3. **Write** the image, then **read it back** and compare sha256 with the file.
4. **Boot** with the serial console attached and save the log. If it does not boot, restore the original image from step 1 and stop.
5. **Restore** at the end the same way (write the saved original, read back, compare), and boot once to confirm.
6. Do not publish the saved original image: it may contain the vendor's keys or settings.

Not covered by the emulator: this whole procedure. The emulator cannot test flashing, the chip, the clip or the recovery behaviour.
