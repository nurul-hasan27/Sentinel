# bench/keys — public TEST keys of the emulated bench (never real keys)
`p06-signing.pub` is the public half of a throw-away RSA test key. The hardened image (P06) trusts only this key for firmware packages. The private half lives in `bench/.cache/p06/` (gitignored) and signs the test packages of `shield/bad-image`. Regenerate with `openssl genrsa` if lost; rebuild the hardened image afterwards.
