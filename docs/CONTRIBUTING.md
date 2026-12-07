# GitHub Desktop commit — b1r17

**Current commit summary:** `Fix stale builder revision tests and source-build identity - b1r17`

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

## b1r17 source build repair

Commit summary: `Fix stale builder revision tests and source-build identity - b1r17`

The source-build CI had three failing assertions referencing b1r15 and a stale staging revision. The tests now use the staging revision dynamically, and a preflight verifies consistent revision metadata across workflows and tools. No application, launcher, icon, or profile logic changed.
