Sentinel demo, replay-only copy.
EMULATED - NOT REAL HARDWARE. Every screen plays a saved run from an emulated BMC (QEMU).
Nothing here starts a run or talks to a server.

To open it (needs only Python 3, which a Mac already has):
    cd this-folder
    python3 -m http.server 8080
then open  http://localhost:8080  in a browser.
Or put the whole folder on any static web host (the page uses relative links, so a sub-folder works).
Opening index.html straight from disk does not work (browsers block file loading); use one of the above.
Full notes: docs/DEMO-TRY-IT.md in the project.
