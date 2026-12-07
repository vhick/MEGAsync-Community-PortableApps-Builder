## Suggested GitHub Desktop commit — b1r18

**Summary:** `Add MEGAsync 7.0 Qt6 source-build compatibility - b1r18`

**Description:** Detect Qt requirements from the exact upstream tag; use Qt 6.8.3 MSVC2022 with StateMachine and ShaderTools add-ons for MEGAsync 7.0, retaining Qt5 for 6.7. Support qt_add_executable and four external RCC resources while recognizing embedded Qt6 QML modules. Keep targeted Qt5 compiler compatibility and WinRT checks, portable profile/cache handling, M icon, verified ZIP, installer, publisher, and revision guards. Add Qt6 source fixtures and upgrade safety documentation. Windows source compilation and runtime remain unverified.

# GitHub Desktop commit — b1r18

**Current commit summary:** `Fix stale builder revision tests and source-build identity - b1r18`

The following older b1r16 commit message is preserved for historical reference only:

**Summary**
`Fix launcher-only recovery from published GitHub Releases - b1r16`

**Description**
```
Fix the b1r15 workflow failure when a successful source build was published
as a GitHub Release instead of an unpublished Actions artifact.

Automatically find the matching release through the original successful
source-build Run ID, or accept an exact explicit release tag.

Verify same-repository provenance, release state, source-run backlink,
asset identity and GitHub digest (when present), original ZIP SHA-256,
SHA256SUMS.txt, and embedded upstream version/commit before reuse.

Rebuild only the cache-contained C++ launcher and red M icon. Preserve
MEGAsync binaries and Qt RCC resources, PortableApps Data safety, and the
shared installer/release integrations. Add release-source regression tests.
```

**Status:** b1r16 local fixtures and static checks only. The full Windows
launcher refresh, installer, and actual Qt cache containment need testing.

## b1r18 source build repair

Commit summary: `Fix stale builder revision tests and source-build identity - b1r18`

The source-build CI had three failing assertions referencing b1r15 and a stale staging revision. The tests now use the staging revision dynamically, and a preflight verifies consistent revision metadata across workflows and tools. No application, launcher, icon, or profile logic changed.
