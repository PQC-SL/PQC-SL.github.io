# Security

Report a vulnerability through GitHub's private vulnerability reporting on this repository, not in a public issue.

The lattice and noise code is insecure on purpose: tiny parameters and a predictable random generator. That is not a vulnerability. Real ML-KEM and ML-DSA come from `@noble/post-quantum` in JavaScript and the standard library in Go.
