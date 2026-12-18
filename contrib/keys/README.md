# XCL Core release signing key

Every XCL Core release includes a `SHA256SUMS` file (the fingerprint of each download)
and `SHA256SUMS.asc`, a signature over it made with this key:

| | |
|---|---|
| Name | Project Excelsior Developers <dev@projectxcl.com> |
| Fingerprint | `C379 4D33 9128 9D5E C54D  DB25 B7DF 4E72 2DC2 3C33` |
| Type | ed25519, signing only |
| Created | 2026-12-18 (expires 2029-12-17, will be extended) |

## Verify a download

1. Download your file, plus `SHA256SUMS` and `SHA256SUMS.asc`, from the same release.
2. Import the key (once):
   ```
   gpg --import xcl-release-key.asc
   ```
3. Check the signature:
   ```
   gpg --verify SHA256SUMS.asc SHA256SUMS
   ```
   You should see `Good signature from "Project Excelsior Developers <dev@projectxcl.com>"`
   and the fingerprint above.
4. Check your file's fingerprint:
   - Linux/macOS: `sha256sum --ignore-missing -c SHA256SUMS`
   - Windows (PowerShell): `Get-FileHash .\projectxcl-<version>-win64-setup.exe` and compare
     it with the matching line in `SHA256SUMS`.

Releases from 0.21.7.2 onward are signed.
