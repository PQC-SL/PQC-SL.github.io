# Lattice Quest

Learn post-quantum cryptography by playing.

- **Explorer:** ten protocols (TLS 1.3, QUIC, SSH, IPsec, WireGuard, Signal, S/MIME, DNSSEC, firmware signing, login tokens). Watch the packets cross the network while a magpie copies them, switch between today's locks and post-quantum ones, look inside each packet, and play a mission for each protocol.
- **Training mine:** six chambers that teach how lattices and noise hide a key and how to plan a migration. One chamber runs the real standards.
- **Daily puzzle:** the same on the web and in every command-line edition.

**The lattice and noise code is toy maths for teaching. Do not protect anything with it.** Use a maintained library for real work.

## Run the web game

Open `apps/web/index.html` in a browser. No build or server is needed. Pushing to `main` deploys it to GitHub Pages once Pages is set to "GitHub Actions" in the repository settings.

The explorer's content is all in `apps/web/protocols.js`. To add a protocol, copy an entry and change it; the diagram, packet list, inspector and mission are built from the data. The explorer was inspired by [Protocol Explorer](https://protocol-explorer-alpha.vercel.app/) by DilumSanjaya, with its own code, art and text.

The art in `apps/web/art` is modelled and rendered from code with Blender: `tools/render/all.sh <python-with-bpy> <out>` makes the images, then `tools/render/pack.py <out>` prepares them for the web.

## Command line

Every edition has the same commands:

```
latticequest play [level 0-5]     find the hidden lattice point
latticequest daily                today's puzzle, the same in every language
latticequest scan <path>          list lines naming algorithms due for replacement
latticequest check <algorithm>    is this algorithm staying or going?
latticequest mosca 10 5 8         secrecy years, migration years, years until codes fall
latticequest demo                 real ML-KEM-768 and ML-DSA-65 (Node and Go editions)
```

`scan` exits with 1 when it finds something, 0 when it finds nothing and 2 on an error. It matches text, so it can flag a comment and it can miss crypto hidden in a library or binary. Use it to start an inventory, not to finish one. `daily` uses your local date, except in the Rust edition, which uses UTC.

## Packages

| Registry | Folder | Install, once published |
| --- | --- | --- |
| npm (also yarn, pnpm, bun) | `packages/js` | `npx latticequest` |
| PyPI (also pipx, uv) | `packages/python` | `pipx run latticequest` |
| Go modules | `packages/go` | `go install github.com/AshenWijesingha/latticequest/packages/go/cmd/latticequest@latest` |
| crates.io | `packages/rust` | `cargo install latticequest` |
| RubyGems | `packages/ruby` | `gem install latticequest` |
| Packagist | `composer.json`, `packages/php` | `composer require ashenwijesingha/latticequest` |
| deb, rpm, apk, Arch, Homebrew, Scoop, Docker | `.goreleaser.yaml` | built from the Go edition |

See [PUBLISHING.md](PUBLISHING.md) for the release steps.

```js
import { daily, walk, scan, mosca } from 'latticequest';
const p = daily('2026-12-24');
walk(p, ...p.solution).solved;             // true
scan('ssl_ecdh_curve X25519:P-256;');      // [{ line: 1, rule: 'x25519', ... }, ...]
mosca(10, 5, 8);                           // { atRisk: true, gap: 7 }
```

## How it stays in step

`spec/spec.json` holds the algorithm list and scan rules. `tools/sync.mjs` copies it into each package and writes `spec/vectors.json` from the JavaScript reference. Every port must reproduce those vectors.

```
cd packages/js && npm ci && cd ../..
./tools/test-all.sh          # all six languages
node tools/build-web.mjs     # rebuild the browser bundles
python3 tools/play.py        # play every chamber in Chromium (needs playwright)
```

To add a language, port `packages/js/src/core.js` (about 150 lines, integers only) and test it against `spec/vectors.json`.

## Licence

MIT. The web bundle includes the noble cryptography libraries (MIT, Paul Miller) and the fonts Bowlby One and Work Sans (OFL, licences in `apps/web/fonts`).
