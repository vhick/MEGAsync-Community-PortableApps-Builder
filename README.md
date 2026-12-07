# MEGA Desktop Community PortableApps Builder Kit — b1r18 (b1r16 user-tested cache baseline; b1r18 Windows build unverified)

**Mode:** PORTABLEAPPS only. **Upstream:** https://github.com/meganz/MEGAsync. This repository is an INDEPENDENT, community source-build project and is not affiliated with or endorsed by MEGA Limited or PortableApps.com.

**Important:** This ZIP is the *builder SOURCE KIT*, not an already compiled MEGA Desktop executable. The user reported b1r16 running successfully with the previously observed host-side Qt cache folders no longer recreated; this does not establish complete trace-free operation. The b1r9 Windows run successfully built the MEGAsync application and community launcher and validated the PortableApps ZIP, but the installer was rejected for an incorrectly formatted `running-exe` input. An extracted ZIP build is not proof of portable runtime behavior. The delivered solution cannot be considered successfully working until the GitHub workflow and interactive Windows acceptance tests pass. `publish_release` defaults to **false** for legal and runtime-safety reasons.

## What is included

- `.github/workflows/build-portableapps.yml`: independent official-tag discovery, pinned upstream source + SDK checkout, exact source data path patch, vcpkg/Qt setup, actual app source build, genuine MSVC C++ root launcher, completed PortableApps folder and validated ZIP, shared installer, dry-run, optional publication.
- `.github/workflows/packaging-only.yml`: reuses a **known, independently validated ZIP** from either a prior builder release or a verified failed-installer GitHub Actions run in this repository, with mandatory independent SHA-256 verification and no upstream recompilation. Source-run provenance is checked against GitHub workflow metadata (corrected in b1r11).
- `launcher/main.cpp` and `launcher/CMakeLists.txt`: real compiled Win64 launcher with pre-launch portable profile, job child tracking and simultaneous installed MEGA process guard. No host registry cleanup and no fake EXE.
- `scripts/detect_msvc_qt_compat.py` and `scripts/qt_msvc_probe/`: real MSVC `/WX` compiler probes using the downloaded Qt SDK and Qt's `QList<QString>::operator==`. Leave the target unchanged when compatible; apply a verified fix only after diagnosing the exact known STL4043 failure.
- `scripts/patch_msvc_qt_compat.py`: target-only, fail-closed compatibility adapter called **conditionally by the Qt probe**, never unconditionally by the workflow.
- `scripts/ensure_winrt_link.py`, `scripts/winrt_link_probe/`, and `scripts/patch_winrt_link.py`: Windows SDK C++/WinRT **compile + link** preflight, target-private `WindowsApp` linkage when verified necessary, and failure diagnostics before expensive vcpkg work.
- `scripts/patch_source.py`: fail-closed source adapter for `src/MEGASync/MegaApplication.cpp` `loadDataPath()`; preserves MEGA's native profile ACL routine. Does not tamper with installed MEGA data.
- `scripts/resolve.py`: numeric Windows stable-release selection; rejects RC/prereleases, non-Windows tags, drafts and missing requested versions.
- `scripts/stage.py`, `scripts/make_icons.py`, `scripts/packaging_only.py`: genuine PE tests, original red community MP icons embedded in launcher and AppInfo (not MEGA artwork), verified RCC runtime resources, Qt deployment, vcpkg DLL packaging, layout and ZIP validation, SHA-256 and provenance.
- `scripts/verify_vcpkg_path.py`: fail early if Windows MSBuild dependency paths are too long.
- `scripts/verify_vcpkg_checkout.py`: require a full-history, non-partial vcpkg checkout before CMake configure; catches incomplete version-tree checkouts early.
- `scripts/refresh_icons_only.py` and `.github/workflows/refresh-icons-only.yml`: restore a verified successful unpublished source-build ZIP, compile only the small launcher with the portable Qt cache policy and preserve matching community artwork; retain identical application binaries, verify checksums, and produce a fresh ZIP plus custom-NSIS installer.
- `tests/`: deterministic **static/fixture** tests covering dynamic preflight decisions, compiler source patching, workflow integration, vcpkg checkout, and regression safety. These are not Windows MSVC, GUI or portability acceptance tests.
- `docs/`: audit, licensing, procedure, limitations, release safety and Windows acceptance checklist.

## b1r14: red community MP icon (historical working baseline)

**USER-CONFIRMED (startup):** The user reports the b1r13 package is working and supplies a screenshot of the PortableApps menu. Its still-blue icon is expected: the old original `scripts/make_icons.py` draws a generic cloud by design. No evidence indicates that the menu failed to load the icon. Real synchronization, installed-MEGA coexistence, and relocation are not independently verified by this screenshot.

**PREVIEW:** `assets/community-icon-preview.png` is the original 256px community design included for review. The actual PNG and ICO files are reproducibly generated by `scripts/make_icons.py` during CI.

**ICON UPDATE:** Generate a distinctive red, rounded-square MP community monogram rather than the old blue cloud. Generate transparent 16/32/75/128/256 PNGs and a six-resolution Windows ICO. The launcher embeds exactly that ICO through `portable_icon.rc`; `stage.py` checks byte identity with the menu ICO. Never substitute MEGA's official trademarked icon; upstream `LICENCE.md` grants no use of its marks. The app's original binary and profile handling are unchanged.

**FAST LAUNCHER-ONLY REBUILD (b1r18):** Push this kit, open **Actions → MEGA Community PortableApps - update launcher and icons (no app rebuild)**, enter the successful source-build **Run ID** (`44997000086` for the user-confirmed b1r14 source build) and original portable application ZIP **SHA-256** (`4054acf34aae7eef26adbb870b2995b51a37b2cd473e534c72c09b44f2c23e07` for that b1r14 release). Leave `source_release_tag` blank: the workflow first checks an unexpired unpublished Actions artifact, then automatically discovers the matching published GitHub Release using the exact source-run link. Alternatively, set the exact release tag and omit Run ID. It verifies the release's repository, tag, asset filename, digest when provided, published checksum manifest, embedded upstream SHA and builder revision before reusing the original source-built binaries. It then recompiles **only the C++ launcher and icon**, retaining `App/MEGAsync` byte-for-byte, and generates the ZIP and custom-NSIS installer. **No b1r18 Windows build has yet been verified.**

**INSTALL/UPGRADE:** Close all MEGAsync background/tray processes before replacing package binaries. Never delete `Data/`. Refresh the PortableApps menu with **Apps → Refresh App Icons** (PortableApps Platform support guidance) and reopen it if Windows icon caching retains the old artwork. The new red design is an original community icon, not the official MEGA icon. GUI/runtime tests remain manual acceptance steps.

## b1r13: Windows runner bootstrap and path-alias regression repair (22 November 2026)

**ACTUAL FAILURE:** Uploaded `logs_121755836431.zip` shows the b1r12 GitHub Actions run failed in the initial `Test resolver and fail-closed source patch fixture` step. Exactly two of 80 tests failed; no Qt source build, launcher build, installer or publication was attempted. One test assumed a `Path.resolve()` result and the original test staging path would have the same spelling, but Windows' `RUNNER~1` / `runneradmin` DOS short/long folder names can identify the same underlying file. The other test invoked `scripts/make_icons.py` before the runner installed pinned `Pillow==11.3.0`, so `from PIL import Image` raised `ModuleNotFoundError`.

**FIX:** Install `requirements-build.txt` once immediately after checkout/path initialization, before the fixture tests. Fail explicitly if Pillow or aqt cannot be imported. Avoid re-installing the same requirements again at the Qt acquisition step. Change only the test's comparison to `actual.samefile(expected)` so Windows filesystem identity is checked; retain the actual installer's realpath/PE/containment safety checks. Add bootstrap regression tests to ensure test/build dependency installation always precedes the test suite.

**RUNTIME STATUS:** This run was blocked before compilation. The b1r12 fixes for five RCC resources and the embedded community launcher icon remain intact but are still not verified in a completed b1r13 Windows build or user-tested executable. Use a full source build with publishing off; do not repackage a previously incomplete ZIP.

## b1r12: fix confirmed missing runtime Qt resources and embed launcher icon (22 November 2026)

**USER-OBSERVED FAILURE:** Source-built b1r11 ran far enough to show MEGA's "Error loading application resources" screen. The supplied `MEGAsync.log` lists `Resources_common.rcc`, `Resources_qml.rcc`, `qml.rcc` and `Resources_dark.rcc` absent beside `App/MEGAsync/MEGAsync.exe`. Upstream also requires `Resources_light.rcc`. The Qt resource generation is defined in upstream `src/MEGASync/gui/gui.cmake`; CMake already copies all five outputs next to the compiled application, but earlier `scripts/stage.py` did not stage them.

**FIX:** Discover the generated resources from the exact tagged source CMake, require the five known resources, copy from the *same compiled executable output directory*, verify every RCC's `qres` magic, size, SHA-256, and ZIP member inventory. Stage `Other/Source/RCC-RESOURCE-MANIFEST.json`; validate its hashes before the installer. The independent source-build step now rejects missing RCC files earlier. The packaging-only workflow intentionally rejects old b1r9/b1r11 ZIPs that contain a compiled application without required resources; making an installer from those ZIPs cannot repair the runtime failure.

**ICON:** Embed the existing original community cloud icon into the compiled Win32 launcher using `launcher/portable_icon.rc`, pre-generate its .ico before compiling, and verify Windows RT_GROUP_ICON. Use the matching icon in AppInfo. The official MEGA logo is *not* used: upstream `LICENCE.md` section 3.1 does not grant rights to MEGA trademarks, even for a community source build. No branding permission or official endorsement is claimed.

**REQUIRED NEXT ACTION:** Run the **full source-build workflow** with `publish_release=false`; do NOT run packaging-only against the older missing-resource ZIP. Preserve `Data/` when upgrading; test startup with a disposable account and harmless sync folders before trusting important files.

**EVIDENCE:** b1r12 changes are locally testable. They are NOT YET verified by a new GitHub Windows compilation or interactive Windows runtime test.

## b1r11: fix false source-run rejection in packaging-only recovery (22 Nov 2026)

**FAILED/BLOCKED (real user run):** Uploaded `logs_121744908397.zip` shows
packaging-only `source_run_id=44918203381` and a 64-character checksum reaching
the Windows runner, then failing on `Source run does not belong to this builder
source-build workflow`. The b1r10 PowerShell regex incorrectly required a leading
slash before `.github/workflows/build-portableapps.yml@...`. GitHub's REST API
returns a workflow `path` relative to the repository root, normally
`.github/workflows/build-portableapps.yml@main`. The run failed **before** the
original ZIP download, checksum verification, NSIS compilation or publication;
the user's supplied checksum was not proven wrong.

**Fix:** `scripts/verify_source_run.py` now validates the returned run ID,
repository, completed manual-dispatch status, anchored documented workflow path,
and numeric workflow ID against a second official `GET /actions/workflows/build-portableapps.yml`
response. It accepts the documented repository-relative path and the optional
legacy leading-slash form but rejects unrelated workflow paths. The workflow
still retrieves only the named artifact from the same repository, verifies its
original `ZIP-SHA256.txt` and the user-supplied hash, and validates the ZIP layout
before running the pinned shared Package Builder. No MEGAsync source rebuild
is necessary. This compatibility fix has passed local fixtures, not a hosted
Windows re-run.

**Repackage settings:** Leave `source_release_tag` blank; use
`source_run_id=44918203381`; paste the exact `original_zip_sha256` from
`ZIP-SHA256.txt`; use the historical `installer_package_revision=b1r11` and
`publish_release=false`. This historical recovery procedure cannot fix the missing `.rcc` files in the old application ZIP. For a usable package, run the full b1r13 build; do not use the outer GitHub artifact digest.

## b1r10: Windows build success, shared-installer path correction and fast recovery (22 Nov 2026)

**WINDOWS-COMPILED / STATIC-VALIDATED evidence (real b1r9 run):** The user-provided
`logs_121571335574.zip` documents successful upstream `v6.7.1.0_Win`
source compilation (commit `650c9a2df326d7bf28d64e9f6e1588998757a862`),
conditional Qt/MSVC compatibility, WindowsApp link correction, a compiled
C++ root launcher, and creation + independent structural verification of
`MEGAsyncPortable_6.7.1.0_b1r9_x64.zip`. On 21 Nov 2026 UTC the installer
step failed before NSIS because pinned `Portable-Package-Builder@v1.0.0`
`Test-RelativeEXE` accepts **Windows backslashes only** in `running-exe`.
Both b1r9 workflows incorrectly sent `App/MEGAsync/MEGAsync.exe`.

**b1r10 correction:** Both workflows send the exact action-compatible value
`'App\MEGAsync\MEGAsync.exe'`, preflight the staged x64 PE, and reject
misconfigured lock paths *before* invoking the shared installer. No change to
MEGA Desktop compilation, Qt, WinRT, or user-data handling was necessary.

**Fast repackage after a failed installer:** Run the packaging-only workflow with
`source_run_id=44918203381`, blank `source_release_tag`, and
`original_zip_sha256` copied from the original artifact's `ZIP-SHA256.txt`.
The workflow downloads only `independently-validated-zip-installer-failed`
from the **same repository and source-build workflow**, checks the run and
both hashes, validates original package layout and x64 PE files, then invokes
the pinned custom-NSIS installer action. No source recompilation is required.
Keep publishing off until license terms and manual Windows sync tests pass.
Source run artifact: https://github.com/vhick/MEGAsync-Community-PortableApps-Builder/actions/runs/44918203381/artifacts/14715192825

**NOT YET VERIFIED:** b1r10 Windows installer execution, installation / upgrade,
actual application GUI/synchronization functionality, profile isolation,
ShellGuard and post-exit host behavior, and publisher dry-run / publication.

## b1r9: fix the WindowsApp compiler probe (21 Nov 2026)

**FAILED/BLOCKED (real user Windows run):** `logs_121566860828.zip` and
`winrt-link-compatibility-diagnostics.zip` show that the b1r8 probe's CMake
configuration passed on VS 2022/MSVC 19.44 and Windows SDK 10.0.26100.0,
but compiling `scripts/winrt_link_probe/probe.cpp` stopped at:
`error C2065: 'E_FAIL': undeclared identifier` (line 13). No WindowsApp
linking, application compilation or package construction occurred in that run.
This is a missing explicit header in the community probe, *not* a WindowsApp
import-library failure. Microsoft's Windows SDK defines `E_FAIL` in `winerror.h`.

**b1r9 correction:** Explicitly `#include <winerror.h>` before the C++/WinRT
namespace headers. Preserve the genuine WinRT activation and exception paths
and the actual `target_link_libraries(... WindowsApp)` link test; do not create
stub WinRT implementations or skip compilation. Regression tests now assert
that the SDK header precedes `E_FAIL` and that both paths are still exercised.
Those stages had **NOT YET BEEN VERIFIED at the time b1r9 was prepared**; the subsequent b1r9 GitHub run did confirm source compilation and ZIP staging. Installer execution and real sync remain unverified.

## b1r8: WindowsApp C++/WinRT linkage (21 Nov 2026)

**FAILED/BLOCKED evidence:** `logs_121549679805.zip` shows the b1r7 source build
progressing past vcpkg, the conditional STL4043 Qt/MSVC fix, and nearly all
MEGAsync sources. Its final **linker** failed with exactly two `LNK2019`
references from `DesktopManager.obj`: `WINRT_IMPL_RoGetActivationFactory` and
`WINRT_IMPL_RoOriginateLanguageException` (`LNK1120`). The actual upstream
`v6.7.1.0_Win/src/MEGASync/platform/win/DesktopManager.cpp` uses the Windows
SDK C++/WinRT TaskbarManager API. Microsoft's Windows C++/WinRT documentation
requires linking to the **WindowsApp.lib** umbrella import library.

**b1r8 correction:** `scripts/winrt_link_probe/` compiles and links a small
Windows SDK C++/WinRT sample against `WindowsApp` on the actual Windows x64
MSVC runner, after the Qt compatibility probe but **before** costly vcpkg
compilation. It does **not** execute Windows Runtime APIs. If the link probe
fails, the job fails closed and uploads `winrt-link-compatibility-diagnostics`.
If it passes, `scripts/patch_winrt_link.py` verifies the upstream Windows
MEGAsync target, checks source-level WinRT usage, and adds only
`target_link_libraries(MEGAsync PRIVATE WindowsApp)` inside the Windows MSVC
branch. It does not overwrite upstream library declarations, alter the
SDK, disable notifications/taskbar support, or silence linker errors. If
upstream already links WindowsApp, the adapter leaves the target unchanged.
An upstream target rename or missing evidence is reported, not guessed.

The JSON report `out/winrt-link-compatibility.json` is packaged alongside
`out/compiler-compatibility.json` and embedded as
`Other/Source/WINRT-LINK-COMPATIBILITY.json` in a validated ZIP. All runtime
portability and GUI behavior remain **NOT YET VERIFIED**. Passing a miniature
link probe cannot prove the complete application links or runs.

## b1r7: handle real upstream CMake definition structure (21 Nov 2026)

The user's b1r6 Windows run reached the **real** Qt/MSVC preflight: baseline failed with
`C4996` / `STL4043` as expected and the targeted recompile **succeeded** using
`_SILENCE_STDEXT_ARR_ITERS_DEPRECATION_WARNING`. The run then failed in our source
adapter, which incorrectly required exactly one `target_compile_definitions(MEGAsync...)`
command. Official `v6.7.1.0_Win` has TWO valid commands: the main `PUBLIC` target
definitions and a `PRIVATE CRASH_BACKEND_URL` within `if(USE_BREAKPAD)`.

b1r7 verifies the **unique Windows `add_executable(MEGAsync WIN32)` declaration**
and inserts the conditional `PRIVATE` definition immediately after it, leaving all
upstream compile definitions untouched (including Breakpad). It tolerates harmless
whitespace changes but fails closed on missing, duplicate, or unexpectedly renamed
Windows targets. The macro is still applied **only** when the actual Windows
compiler proves the specific issue and the targeted test passes. Regression
fixtures replicate the two upstream definition blocks. The b1r7 user-run log confirms this Qt patch reached the final Windows
application link stage; linker errors prevented a finished executable. The
launcher, installer and runtime still require separate verification.

## b1r6/b1r7 adaptive compiler compatibility (21 Nov 2026)

After the real Qt download and **before vcpkg** (to avoid a costly dependency compile on known toolchain incompatibility), the workflow compiles an isolated Qt `QList<QString>::operator==` probe twice *only when needed*, using the same MSVC Visual Studio 2022 generator and Qt Core package. The `/WX` warning-as-error policy is preserved. Results:

1. **Baseline compiles:** no source patch is applied.
2. **Baseline fails explicitly with STL4043/C4996 and checked_array_iterator:** recompile the same probe with the specific `_SILENCE_STDEXT_ARR_ITERS_DEPRECATION_WARNING` definition; apply the target-specific upstream patch only if that second compile succeeds.
3. **Missing MSVC API or unknown failure:** stop before vcpkg; do not automatically weaken warning handling or patch application code.

The workflow writes `out/compiler-compatibility.json`, and the independently validated ZIP embeds it under `Other/Source/COMPILER-COMPATIBILITY.json`. This records the detected Qt and compiler versions, whether any patch was applied, and the verification stage. Probe build logs remain in the runner's short temporary build directory. **A successful preflight is not proof that the entire application compiles.** Future versions may introduce unrelated breaking changes and still require a builder revision.

## Historical b1r5 fixed compiler compatibility remedy (21 Nov 2026)

`logs_121526272643.zip` shows the **b1r4 workflow now runs and compiles the MEGA SDK**. The previous vcpkg/lib­sodium errors are absent. The `MEGAsync` target then fails while compiling `syncs/control/MegaIgnoreManager.cpp` because Qt 5.15.2's `QList` headers instantiated deprecated `stdext::checked_array_iterator` from Microsoft STL (`xutility`), producing **STL4043 / C4996**. Upstream MEGAsync treats warnings as errors (`C2220`). This is a build-toolchain compatibility problem, not evidence of faulty sync logic.

The existing `scripts/patch_msvc_qt_compat.py` adapter applies a **target-verified, fail-closed** CMake source adapter to `src/MEGASync/CMakeLists.txt`. It adds `_SILENCE_STDEXT_ARR_ITERS_DEPRECATION_WARNING` **only to the `MEGAsync` target and only when building with MSVC**. It does **not** disable `/WX`, does **not** broadly disable `C4996`, and does **not** modify cryptography or synced-file algorithms. The workflow calls this patch conditionally, only after the real compiler probe has established that it is needed and works. Multiple deterministic source-patch regression tests check the change and reject unexpected upstream drift. The b1r7 Windows log confirms compilation reached the final application link stage; executable linking did not succeed.

## b1r4 GitHub Actions workflow registration fix

b1r3 introduced three `${{ runner.temp }}` expressions under `jobs.build.env` while shortening vcpkg/Qt/source paths. **GitHub rejects that syntax before allocating a Windows runner**, even though the file passes ordinary YAML parsing. It may display the filename `.github/workflows/build-portableapps.yml` instead of the declared workflow name and fail in approximately one second.

b1r4 keeps the same short paths but initializes `QT_ROOT`, `SOURCE_ROOT` and `BUILD_ROOT` in the first PowerShell step *after checkout*, using Windows' `RUNNER_TEMP` variable. The step writes those values into `GITHUB_ENV` for subsequent steps. Added focused GitHub expression-context regression tests. This fixes the invalid-workflow declaration, **not** the unverified application compilation or runtime portability. Existing failed runs remain in GitHub Actions history.


## b1r16: published GitHub Release reuse (fix for logs_121850625114.zip)

**Observed failure:** The b1r15 launcher-only workflow trusted source run `44997000086` but stopped with `Expected exactly one unexpired validated unpublished source ZIP artifact; found 0`. The user supplied the correct run ID and a valid 64-character SHA-256. The original source-build published a GitHub Release but did not upload an unpublished Actions artifact. The failure occurred before any ZIP download or launcher compilation.

**Correction:** The b1r16 launcher-only workflow tries the same-repository validated Actions artifact first. If none exists, it selects **exactly one published release** linked to the verified source-build Run ID, or the exact `source_release_tag` explicitly provided by the user. It rejects drafts/prereleases, wrong repositories, mismatched tags/asset versions, ambiguous releases, changed release asset digests, wrong `SHA256SUMS.txt` entries, and mismatches between tag upstream SHA and `Other/Source/BUILD-IDENTITY.json`. The original ZIP must also match the user-supplied SHA-256 before extraction. The workflow does not automatically trust whatever GitHub labels “latest.” If no matching trusted source is available, the process stops without repackaging or publishing.

**For the currently published b1r14 application:** `source_run_id=44997000086`, `source_release_tag` blank, `original_zip_sha256=4054acf34aae7eef26adbb870b2995b51a37b2cd473e534c72c09b44f2c23e07`, `publish_release=false`. The exact b1r14 release tag is `mega-portable-v6.7.1.0-b1r14-650c9a2df326d7bf28d64e9f6e1588998757a862` if the user prefers explicit-tag selection. The resulting output has **b1r18** identity while preserving all original `App/MEGAsync` binary contents.

**Testing status:** Published-release API/download and Windows launcher compilation remain NOT YET VERIFIED. Local metadata selection and checksum/identity tests are fixtures, not a live GitHub release download.

## Prerequisites

- A new standalone GitHub repository containing this kit, public or private at your discretion.
- GitHub Actions enabled, GitHub-hosted Windows runners and access to GitHub/Qt/vcpkg dependencies.
- No local compiler, no Git command-line initialization, no installed MEGA required to trigger CI.
- For published builds, a genuine **non-commercial** use/distribution right, compliance with MEGA's licence and third-party notices. The publisher is opt-in.

## GitHub Desktop quick start

1. On GitHub, create a **new repository** such as `MEGAsync-Community-PortableApps-Builder`. Do **not** fork `meganz/MEGAsync`.
2. Consider **Private** initially, while checking runtime and licensing. In GitHub Desktop select **File → Clone Repository**, select this new repo.
3. Extract the builder ZIP into the CLONED REPOSITORY ROOT (not into an extra subfolder). Enable hidden files so `.github/workflows` is copied intact.
4. In GitHub Desktop commit the full b1r18 builder with summary `Fix stale builder revision tests and source-build identity - b1r18`, then **Push origin**.
5. For this cache/launcher update, use **Actions → MEGA Community PortableApps - update launcher and icons (no app rebuild)**. Provide source run `44997000086`, the matching b1r14 ZIP SHA-256 shown in the fast launcher-only section, and leave `source_release_tag` blank and `publish_release=false`. Only use the full source-build workflow when no verified original ZIP is available.
6. Follow each step's green/red status. A failed `Install verified-route Qt`, `Build actual MEGA Desktop application`, or `Stage and independently validate ZIP` step indicates no complete package; do not use partial outputs.
7. On success and publish disabled, download the workflow artifact from the completed run. It contains the ZIP, installer, `ZIP-SHA256.txt`, `compiler-compatibility.json`, and `winrt-link-compatibility.json`. On preflight failure, download `qt-msvc-compatibility-diagnostics` or `winrt-link-compatibility-diagnostics` to inspect the relevant compiler/linker logs. The app package is **not** this builder ZIP.
8. Extract `MEGAsyncPortable_...zip` to an NTFS or ReFS folder and start **MEGAsyncPortable.exe**. Alternatively run the independent `.paf.exe` installer after separate installer acceptance.
9. After complete Windows acceptance (see `docs/WINDOWS-TESTING.md`), you can rerun using `publish_release=true`, but ONLY if non-commercial distribution and notices are authorised. Then check your own repository's **Releases** section.

## Historical b1r9 installer-only retry (not required for the b1r16 launcher update)

Use this route to avoid recompiling the successfully built b1r9 MEGAsync application:

1. Open GitHub Actions run `44918203381` in the **same repository** and download the `independently-validated-zip-installer-failed` artifact. Inside the artifact archive, open `ZIP-SHA256.txt` and copy the **64-character SHA-256 of `MEGAsyncPortable_6.7.1.0_b1r9_x64.zip`**. Do not copy the hash of the surrounding Actions artifact archive.
2. After pushing b1r10, go to **Actions → MEGA Community PortableApps - trusted ZIP to installer only → Run workflow**.
3. Set `source_run_id` to `44918203381`; leave `source_release_tag` blank; paste the ZIP hash into `original_zip_sha256`; leave `installer_package_revision` as `b1r10` and `publish_release` as `false`.
4. The workflow checks the exact original build's repository, workflow identity, artifact name, hash and embedded source identity. It validates the staged executable before invoking `vhick/Portable-Package-Builder@v1.0.0` with the backslash-separated `running-exe`.
5. On a successful run, download `MEGA-verified-repackage-b1r10` from the Actions run. It contains the **unchanged original b1r9 application ZIP** alongside the independently generated **b1r10 installer** and the original ZIP checksum. An installer-only revision does not imply the application was rebuilt as b1r10.

If the artifact has expired, the workflow has lost permission to read it, or a hash mismatches, it stops without silently using another download source. Publishing remains off by default.

## Portable data and upgrades

The launcher passes an absolute `MEGA_PORTABLE_DATA_DIR` before app startup. The patch in MEGA's own `loadDataPath` uses it to store MEGAsync configuration, sessions and logs under:

    MEGAsyncPortable\Data\MEGAsync\

That path is excluded from code/installer overwrites. **Do not delete Data**, move an actively syncing folder, or assume portable profile credentials remain valid on another Windows account. `Data/MEGAsync` contains login material and should be secured. The launcher rejects FAT/exFAT and checks for potentially unsafe symlink/junction directories. It refuses to start if any other MEGAsync.exe is running.

For upgrades, fully exit the app from the tray and ensure all MEGA processes are stopped. Make a full backup of the portable folder (and separately back up external synced files). Replace app binaries or use an independently tested installer WITHOUT deleting `Data`. Roll back the same way, but app database schema downgrades may be incompatible; always keep pre-upgrade backups. Moving drives may invalidate synced-folder paths. **Never enable automatic two-way sync after moving until mapped local folders are verified.** Wrong mappings can result in cloud/local deletions.

This builder does **not** perform implicit migration from the installed app, does **not** create host autostart, does **not** register shell extensions, and does **not** promiscuously harvest AppData or registry keys.

## Testing and trust

The earlier b1r2 revision fixed the b1r1 GitHub Actions failure logged on 21 Nov 2026: vcpkg was obtained with `--filter=blob:none`, causing on-demand historical port Git object downloads to fail when GitHub DNS was unavailable. It now uses `git clone --no-single-branch` (full history), checks SHA and non-partial/non-shallow status before CMake. A network outage while fetching the full clone can still fail, but no CMake work is attempted until the clone is structurally verified.

b1r3 addresses the subsequent `logs_121516712196.zip` failure: libsodium 1.0.20#3 MSBuild could not open two C sources. The failing uncollapsed compiler path is 264 characters long under GitHub's `D:\a\Repo\Repo` checkout. b1r3 puts the full-history vcpkg checkout into the job-local short `RUNNER_TEMP\vcpkg` and keeps upstream source/Qt/build directories under the short runner temp root, performs a strict path-length preflight before clone, retains exact vcpkg SHA verification, and uses the source-evidenced `x64-windows-mega` target triplet when staging DLLs. Windows verification is still pending.

The local authoring tests included: Python syntax, resolver test fixtures, patch fail-closed fixtures, vcpkg Git history fixtures, static C++ launcher text checks, and workflow YAML parsing. **Windows application compilation, launcher runtime, Qt dependencies, GUI, notifications, actual sync, installer use and release publication have NOT been performed in this environment.** See `docs/EVIDENCE.md`.

**Critical limitations:** MEGA Desktop upstream has an app-specific restrictive **non-commercial** source licence, not an ordinary open-source licence. Custom community cloud icon is included in place of MEGA's trademarked logo. The application itself may still contain MEGA's official assets, so redistribution rights and branding require independent review. Shell/runtime traces, integrated updater and framework caches are not fully audited with runtime evidence. If any unexpected host modification occurs, stop and file evidence before using this build with valuable synced files.

## References

- MEGA code: https://github.com/meganz/MEGAsync
- Windows source build: https://github.com/meganz/MEGAsync/blob/v6.7.1.0_Win/README.win.md
- MEGA specific licence: https://github.com/meganz/MEGAsync/blob/v6.7.1.0_Win/LICENCE.md
- Shared installer action: https://github.com/vhick/Portable-Package-Builder/blob/v1.0.0/action.yml
- Shared publisher action: https://github.com/vhick/portable-release-publisher/blob/v1.1.1/action.yml

Read `docs/AUDIT.md`, `docs/WINDOWS-TESTING.md`, and `docs/EVIDENCE.md` before using real cloud data.


## b1r16 — portable Qt QML and shader caches (user-observed host traces)

The latest user-confirmed working baseline was b1r14. A real Windows inspection subsequently
found Qt-generated host paths:

- `%LOCALAPPDATA%\Mega Limited\MEGAsync\cache\qmlcache` — QML compilation cache.
- `%LOCALAPPDATA%\cache\qtshadercache-x86_64-little_endian-llp64` — Qt OpenGL shared shader cache (sometimes only an empty folder).

The b1r16 C++ launcher sets **per-process** environment settings before `CreateProcessW`:

- `QML_DISK_CACHE_PATH=<PortableRoot>\Data\Cache\QML`: preserves QML cache persistence and avoids the ordinary host cache.
- `QT_DISABLE_SHADER_DISK_CACHE=1` and `QSG_RHI_DISABLE_SHADER_DISK_CACHE=1`: disables optional shared shader disk caching to avoid unrelated host cache ownership and deletion hazards. This may slightly increase shader compilation time; rendering itself remains enabled.
- If the portable path has non-ASCII characters or is extremely long, Qt 5.15's QML environment decoder can be lossy. In that case only QML **disk caching** is disabled, rather than write to the host; application and account data remain portable. No system environment changes or global LocalAppData redirection are performed.

The above was source-inspected and statically tested and was later **user-observed working in b1r16** for the two previously reported cache locations. It is not a complete absence-of-traces guarantee. Even the shader-cache disable flag is not a substitute for before/after ProcMon tests: Qt or drivers might create empty directories on some configurations.

### Recommended fast update (do not rebuild MEGAsync)

1. Commit the full b1r18 builder and push.
2. Open GitHub Actions → **MEGA Community PortableApps - update launcher and icons (no app rebuild)**.
3. Supply the **original successful source-build Run ID** and original validated application ZIP SHA-256. The published b1r14 release is supported by b1r16 and is preferred over relying on an expired b1r13 Actions artifact.
4. The workflow reuses the existing app files and all five RCC resources, builds only the C++ launcher with updated cache controls and the same red M icon, revalidates and creates ZIP and installer. No source rebuild.
5. Save a backup of the installed `MEGAsyncPortable\Data` before replacing any binaries; close MEGA from the tray. Test on disposable sync folders before normal use.
6. Use `docs/WINDOWS-TESTING.md` to verify no **new** cache files appear in the two host locations during fresh launches. Do not auto-delete anything from host paths.

**Pre-existing host caches:** Leave them untouched unless individually proven exclusively owned and safe. The Qt shader path is shared with other applications and must never be broadly deleted by this builder.

## b1r18: December 2026 source-build test revision repair

- The previous source-build run failed before upstream retrieval: 112 tests ran, 109 passed and three checks used outdated b1r15 literals or an out-of-sync `scripts/stage.py` in the pushed repository.
- This kit aligns `scripts/stage.py`, adaptive toolchain reports, all three workflows, package tags, and documentation with b1r18.
- Revision-sensitive assertions use `REV` from `scripts/stage.py` instead of hard-coded b1r15/b1r16 strings; the preflight verifies all build/package revision fields agree.
- This revision does not change the source-built MEGAsync application, C++ launcher, red M icon, portable profile, or Qt cache behavior. The updated upstream source build has not yet been verified on Windows.
- Unzip the *entire* kit over the separate builder repository root, including hidden `.github/` files. Confirm `scripts/stage.py` says `REV='b1r18'` before pushing. Never overwrite your installed portable `Data/` folder while testing.


## b1r18: MEGAsync 7 Qt6 migration (experimental)

A 2026-12-07 source build resolved `v7.0.0.3_Win` (commit `05f663ca0f77bc1831b773302d53ece8927f1ebf`) and stopped at the Qt5-only `add_executable` preflight before compilation. Source inspection confirms Qt6 6.8+, `qt_add_executable`, `qt_add_binary_resources` (four files), and embedded QML replacing `qml.rcc`. This builder adds source-derived Qt selection: the legacy 6.7 branch retains Qt5 and its validated 5-file layout, while 7.0 selects upstream-documented Qt 6.8.3 MSVC2022 plus qtscxml/qtshadertools. The Qt6 QML modules are embedded and must not be treated as an absent qml.rcc.

**Verification is not claimed:** Qt6 source compilation, portable startup, cross-major profile migration and custom installer behavior have NOT been tested on a real Windows runner in this kit. Keep the working b1r16 package and Data in a separate folder. Do not use a Qt6 build against your active synced profile until disposable-account tests confirm sync and schema migration safety. The new Qt architecture preflight fails rather than silently using Qt5 for Qt6 sources or unsupported future source changes.
