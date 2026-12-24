# Publishing

Nothing here has been published yet. The names were free on npm, PyPI and crates.io on 24 December 2026. RubyGems and Packagist were not checked.

## Once

1. Create the GitHub repository `AshenWijesingha/latticequest` and push. If you use another owner or name, replace it in `go.mod`, the Go import, and the package manifests.
2. Settings, Pages: set the source to "GitHub Actions".
3. Settings, Environments: create `release` and add yourself as a required reviewer.
4. Publish version 0.1.0 by hand on npm (`npm publish --access public` in `packages/js`) and crates.io (`cargo publish` in `packages/rust`). Both need the package to exist before a trusted publisher can be added.
5. Add a trusted publisher on npm, PyPI, crates.io and RubyGems: this repository, workflow `release.yml`, environment `release`. PyPI and RubyGems accept a pending publisher before the first release. No registry tokens are stored in GitHub.
6. Submit the repository URL at packagist.org. It follows Git tags after that.
7. Optional, for Homebrew and Scoop: create `homebrew-tap` and `scoop-bucket` repositories, and store a token that can write to them as the secret `TAP_TOKEN`. Without it those two are skipped.

## Each release

1. Change the version in `spec/spec.json`, `packages/js/package.json`, `packages/python/pyproject.toml`, `packages/rust/Cargo.toml` and `packages/ruby/latticequest.gemspec`.
2. Run `./tools/test-all.sh` and `node tools/build-web.mjs`, and commit.
3. Tag twice, because Go modules in a subfolder need their own tag:

```
git tag packages/go/v0.2.0 && git tag v0.2.0
git push origin main packages/go/v0.2.0 v0.2.0
```

For the first tag after publishing by hand, the npm and crates.io jobs fail because 0.1.0 already exists. Start the automated releases at 0.1.1, or ignore those two failures.

## Not covered

NuGet, Maven Central, Swift, Dart, Hex, CRAN, winget, Chocolatey, Snap, Flathub, nixpkgs and the official Debian or Fedora archives. The language registries need a new port. The system ones can take the Go binary, but each has its own review.
