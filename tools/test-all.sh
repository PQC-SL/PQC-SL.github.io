#!/bin/sh
# Every port must agree with spec/vectors.json. Run from anywhere.
set -eu
cd "$(dirname "$0")/.."
node tools/sync.mjs
(cd packages/js && npm test --silent)
(cd packages/python && PYTHONPATH=src python3 -m unittest discover -s tests)
(cd packages/go && go vet ./... && go test ./...)
(cd packages/rust && cargo test --quiet)
ruby packages/ruby/test/vectors_test.rb
php packages/php/tests/vectors.php
