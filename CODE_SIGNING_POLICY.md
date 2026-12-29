# Code Signing Policy

Free code signing provided by [SignPath.io](https://signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

## Scope

This policy covers official Windows installer binaries (`KuzenBot_Setup_v*.exe`) built from the public repository [`kicpir99/KuzenBot`](https://github.com/kicpir99/KuzenBot) under the [MIT License](LICENSE).

Binaries are compiled exclusively through the public GitHub Actions workflow [`.github/workflows/build.yml`](.github/workflows/build.yml) (PyInstaller + Inno Setup). Local developer builds are never signed.

## Team Roles

All accounts with repository or signing permissions are protected with two-factor authentication (2FA):

- **Authors / Committers:** [kicpir99](https://github.com/kicpir99)
- **Reviewers:** [kicpir99](https://github.com/kicpir99)
- **Approvers:** [kicpir99](https://github.com/kicpir99)

## Privacy Policy

KuzenBot will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it. It only fetches public Smite 2 build, item, and portrait data as well as public GitHub release metadata over HTTPS to display builds and check for updates. It does not collect personal information, credentials, or user telemetry.

## Release Verification

Each published installer is accompanied by a SHA-256 checksum listed in the corresponding [GitHub Release](https://github.com/kicpir99/KuzenBot/releases) and verified automatically by the built-in updater before launching the installer.
