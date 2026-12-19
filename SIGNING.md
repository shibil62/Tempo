# Code signing policy

**Current status:** The initial Windows preview is unsigned. Tempo is preparing an application to the [SignPath Foundation](https://signpath.org/). No certificate, approval or sponsorship is claimed.

## Roles

[Shibil (@shibil62)](https://github.com/shibil62) maintains the project, reviews contributions and approves releases. External contributions require maintainer review before release. Signing requests require explicit maintainer approval. Maintainers must enable multifactor authentication on GitHub and SignPath before signing.

## Release process

The proposed signing workflow builds the installer from the repository on GitHub Actions. It requests signing only for the Tempo installer. Upstream programs and libraries are excluded as signing targets. A signed release must pass Authenticode verification and have a fresh checksum before publication. An unsigned build must never be presented as signed.

After project approval, configure the SignPath project and signing policy, a ZIP artifact containing Tempo-3-Setup.exe, and metadata restrictions for product Tempo and the release version. Configure SIGNPATH_ORGANIZATION_ID, SIGNPATH_PROJECT_SLUG and SIGNPATH_POLICY_SLUG as GitHub Actions variables and SIGNPATH_API_TOKEN as an Actions secret. Never commit credentials. Run the signing option only from a reviewed main branch.

## Privacy

Tempo processes files locally. Only an explicit request to download missing media tools contacts package providers. See the [privacy policy](PRIVACY.md).
