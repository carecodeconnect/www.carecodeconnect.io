MAD-SLIP ELIZA on CTSS on an emulated IBM 7094, in the browser.
Source: https://github.com/rupertl/eliza-ctss commit 3af426b7da48224a55af682d0de1562c1af666ea
Emulator: s709 2.4.4, Paul R. Pierce and David G. Pitts, MIT (LICENSE-s709.txt).
s709-wasm.patch replaces the network terminal and clock threads; build.sh.txt compiles it
with Emscripten 3.1.64. DISK/DRUM .bin files are gzipped disk images: CTSS installed with that
repository's scripts and ELIZA compiled on CTSS from Weizenbaum's source.
Not changed: ELIZA, SLIP, MAD, CTSS.
ELIZA, SLIP and CTSS setup scripts are CC0 per that repository's README; about 4% of SLIP
was missing from the printout and reconstructed there.
