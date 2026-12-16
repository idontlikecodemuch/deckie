# Dependencies

What Deckie's PC and Linux track relies on that it did not write itself; last checked Oct 28, 2026 (section 8,
Oct 29; section 13, Nov 14). The rule (charter `docs/architecture/pc-linux-track.md`, decision P16): every dependency is pinned by version
and by hash, and its licence is quoted here before it is adopted. A hash, or digest, is a long fingerprint computed from a file's exact
bytes: change one byte and it changes, so a matching hash proves a file is the one recorded here.

**In short:** one toolchain and six GitHub Actions helpers, used only to build and test; two vendored C files,
dr_mp3, the MP3 decoder (section 4), and dr_flac, the FLAC decoder (section 5), which are compiled into
`DeckieDecode` and so are runtime dependencies (code that travels inside a Deckie program); miniaudio, by the same
author under the same choice of licences, for sound in when Desk listens (section 15, Nov 20, 2026); ONNX Runtime, the engine
that runs the beat tracker's model (section 6), of which only the C header is vendored, its library being opened at
run time from a file fetched per machine, never linked and never committed; the Beat This! beat tracker's
trained weights (section 7), exported once to a model file by a script whose Python tools are development-only,
the file published on this repository's release `models-1` and fetched by its hash; and the weights of Google's
YAMNet audio tagger, the vocal tagger's model (section 8), fetched by pinned URL and hash and exported and published
the same way; and the file of Deckie's own key reader (section 13), which Deckie trained itself on openly licensed
recordings, published as an asset of the same release and fetched by its hash, with its credit list. Deckie's Swift package (`core/`) declares no packages from elsewhere,
so it has no `Package.resolved` (Swift's list of exact package versions); dr_mp3, dr_flac and the ONNX Runtime header
are copied files pinned by their hashes, not packages.

## Acknowledgements table (the shape the apps render; keep it equal to the sections below)

The apps show an acknowledgements screen generated from this file (the main session, Oct 29, 2026): one row per
entry that ships, with its name, version, licence as the licence names itself, and for a model its training sets
with their terms and the replacement path. Its source is now `core/dependencies.json`, which the apps read instead of
this file: the table below is generated from it by `core/Tools/render_dependencies_table.py` and a test fails when
the two differ, while the sections below remain the quotes and the evidence, written by hand; a change there that
alters a row goes into the JSON in the same commit.

<!-- dependencies-table: generated from core/dependencies.json by core/Tools/render_dependencies_table.py; do not edit by hand -->

| Entry | Version | Licence | Training sets and their terms (models) | Replacement path (models) |
|---|---|---|---|---|
| Swift runtime and Foundation (with ICU) | 6.4.1 | Apache 2.0 with the Runtime Library Exception (section 1); ICU 76.1 inside Foundation is under the Unicode License V3 (section 3) | | |
| Microsoft Visual C++ runtime (Windows builds only) | 14, as the Swift 6.4.1 toolchain for Windows carries it | Microsoft's own terms, not open source: the Distributable Code section of the Microsoft Software License Terms for Visual Studio; four files, unmodified (section 3) | | |
| dr_mp3 | 0.7.4 | public domain (the Unlicense) or MIT No Attribution, taken as public domain (section 4) | | |
| dr_flac | 0.13.4 | the same choice, taken as public domain (section 5) | | |
| miniaudio (sound in, for listening inside Desk) | 0.11.26 | public domain (the Unlicense) or MIT No Attribution, taken as public domain (section 15) | | |
| stb_image and stb_image_write (covers) | 2.32 and 1.18 | public domain (the Unlicense) or MIT, taken as public domain (section 11) | | |
| ONNX Runtime | 1.31.1 | MIT; carries Eigen under MPL 2.0, unmodified by Deckie; carries ONNX Runtime's two published patches (IBM Z builds; nothing compiled on Linux, Windows or macOS differs), shipped beside Eigen's notice (section 6); the shipped library is Deckie's own build without Microsoft's usage-reporting client | | |
| Beat This! (beat tracker, checkpoint final0) | ISMIR 2024 release, checkpoint final0 | MIT (section 7) | 15 sets, everything but GTZAN; terms range from MIT and CC BY to CC BY-NC and all rights reserved, each in section 7's table | tempo and bar grid from Deckie's own code at lower confidence (section 7) |
| YAMNet (vocal tagger) | tensorflow/models commit a6e25e2 weights | Apache 2.0 (section 8) | AudioSet: labels CC BY 4.0, clips are their YouTube uploaders'; trained by Google (section 8) | vocal fields absent, record flagged vocal_unknown (section 8) |
| Deckie's key reader (learned model) | deckie-key-2b4fe8fa (engine 0.7.0) | Deckie's own model; its training recordings are under CC BY (credited in deckie-key-2b4fe8fa-credits.tsv, beside the model), CC0 or public domain (section 13) | 3,129 recordings, each under its own CC BY, CC0 or public-domain terms: 710 Freesound loops and 371 Free Music Archive songs with human key labels (labels CC BY 4.0), 48 CC0 piano recordings, 2,000 Free Music Archive clips whose key Deckie's untrained reader named; trained by Deckie (section 13) | the untrained three-answer reader, which needs no trained numbers and runs whenever the model's file is absent (section 13) |
| webview (Desk's window on Windows and Linux) | 0.12.0 | MIT (section 9) | | |
| Microsoft WebView2 SDK header (Desk's window on Windows) | 1.0.4191.47 | BSD 3-clause (section 10) | | |

<!-- /dependencies-table -->

## 1. The Swift 6.4.1 toolchain

The toolchain is the compiler plus the libraries that come with it; 6.4.1 is the version track M chose.

**On Linux** (this cloud session and the `core-linux` CI workflow; CI, continuous integration, is GitHub building
and testing the code on every push) it comes from the official image `swift:6.4.1-noble` on Docker Hub, the public
store of Docker images (an image is a ready-made file system for running software in a container; "noble" is Ubuntu
24.04). `6.4.1-noble` is a tag, a label the publisher can later move to another image, so the workflow names the
image by digest instead:

- Image index (the list with one build per kind of processor), the digest in `.github/workflows/core-linux.yml`:
  `sha256:6304481cf2717966b7ba175162e397ea2f2cc3161909f2b2a5cf40036079a0f7`
- Its build for 64-bit Intel and AMD Linux (amd64), the manifest (the image's parts list), 1,732 bytes:
  `sha256:1a784fc9de712a985020336bbc447c21050777cbe3b76f915eb352fd21b50f3d`
- The four layers it lists (compressed archives that, unpacked in order, make the file system):
  1. `sha256:7a48b8f0e5c73d0cc2a85b008978396aa19d253dc1b96fdb0b769ee6dcbeca4a` (about 30 MB)
  2. `sha256:f5f09386b896a175c2c6e4e5769fd236abaa07c8bf3d249ddb34955d752bdf30` (about 130 MB)
  3. `sha256:04c2cdae010c9a2b417d4535a3ef423bc7a60f729febfa808abe1e6e42445602` (about 1.15 GB)
  4. `sha256:bec0e898d00ed5962c7071e418d06a93eaf2e5addaba79a43d681279a23ef805` (173 bytes)

Built Oct 26, 2026 (manifest labels). On Oct 28 the index digest was read from Docker Hub's reply header and
confirmed by hashing the downloaded index, whose amd64 entry is the manifest above. This session unpacked these four
layers, each checked against its hash, into `/opt/swift-641` (status log entry 1), where Swift reports 6.4.1-RELEASE.

**On Windows** (the `core-windows` CI workflow) the Swift project's official 6.4.1-RELEASE installer is installed by
the action `compnerd/gha-setup-swift` (section 2), asked for `swift-version: swift-6.4.1-release` (the download
directory on swift.org) and `swift-build: 6.4.1-RELEASE` (the file). Its hash is not recorded yet: Swift's
download site is blocked from this cloud session (status log entry 1).

**Inside the toolchain:** Swift Testing (the test framework the parity tests use) and Foundation (Swift's library of
everyday types: text, dates, files) ship with it, so neither is a separate package dependency.

**Licence:** Apache 2.0 with the Runtime Library Exception. Quoted from the toolchain's own file,
`/opt/swift-641/usr/share/swift/LICENSE.txt` (211 lines, SHA-256 `770af8291f70...`), indentation trimmed:

```text
Apache License
Version 2.0, January 2004
...
## Runtime Library Exception to the Apache 2.0 License: ##
As an exception, if you use this Software to compile your source code and
portions of this Software are embedded into the binary product as a result,
you may redistribute such product without providing attribution as would
otherwise be required by Sections 4(a), 4(b) and 4(d) of the License.
```

In plain words: Apache 2.0 is on the allowlist, and a program built with Swift need not carry Swift's credit notice
just because parts of Swift's runtime (the support code every Swift program runs with) end up inside it.

## 2. GitHub Actions helpers (ready-made steps other projects publish for GitHub's build machines)

| Action | Version | What it does | Used in |
|---|---|---|---|
| `actions/checkout` | `v4` | copies this repository onto the build machine, and ONNX Runtime's source at its pinned commit for its build (section 6) | all four workflows |
| `compnerd/gha-setup-swift` | `main` (its documented reference; its `v3` tag does not exist) | installs the Swift toolchain on Windows | `core-windows.yml`, `pc-package.yml` |
| `actions/cache` | `v4` | keeps ONNX Runtime's library and the exported Beat This! and YAMNet models between runs (sections 6 to 8), keyed on the hashes of the scripts that make them | `core-linux.yml`, `core-windows.yml`, `pc-package.yml` |
| `actions/setup-python` | `v5` | installs Python 3.12, which runs ONNX Runtime's build scripts and Deckie's helper for that build | `onnxruntime-build.yml` |
| `actions/upload-artifact` | `v4` | keeps each built ONNX Runtime archive, the two pinned model files, the end-to-end crate files and test MP3, and the Windows zip, with the run that made them | `onnxruntime-build.yml`, `core-linux.yml`, `core-windows.yml`, `pc-package.yml` |
| `actions/download-artifact` | `v4` | gathers those archives for the job that publishes them; hands the test MP3 and the crate files from one job to the next | `onnxruntime-build.yml`, `core-windows.yml`, `pc-package.yml` |

All six are recorded by version tag only, which, like an image tag, the publisher can move. Pinning each to a commit
hash (the fingerprint of one exact version of its code) is pending, and so is quoting their licences: this session
may not read other GitHub repositories, so it cannot look either up. Nothing they do ends up in a Deckie product.

## 3. What will ship later

When a Windows or Linux build ships, the Swift runtime and Foundation (with its copy of ICU, a text-handling
library) travel with it; each will be listed here with its licence quoted before that build is released. dr_mp3
and dr_flac (sections 4 and 5) already travel inside anything built with `DeckieDecode`. A build that tracks beats
also carries ONNX Runtime's library (section 6) and the Beat This! model file (section 7); the shipped library is
Deckie's own build of the pinned release without Microsoft's usage-reporting client, never the official archive's
(section 6), and it contains Eigen, under MPL 2.0, which ships unmodified with its notice under the main session's
decision (section 6),
and the Beat This! weights ship under D15 with their training sets recorded (section 7) and shown in the
acknowledgements. A build that tags vocals carries the YAMNet model file (section 8), Apache 2.0,
with AudioSet's attribution in the acknowledgements.

**The first Windows build exists, as a workflow artifact only** (Nov 13, 2026, D29; not a release, not handed to
anyone yet). Since Nov 14, 2026 it is Deckie Desk with its window (D32), on the branch `pc/package-desk`. The
workflow `.github/workflows/pc-package.yml` builds the zip `DeckieDesk_Windows_<commit>.zip`, the folder "Deckie Desk for
Windows" (until Nov 30, 2026 "Deckie Desk for Windows (first test)"; D48), with
`core/Tools/windows/package.sh`, which downloads nothing. **What the zip carries:**

| In the zip | What it is | From |
|---|---|---|
| `Deckie Desk.exe`, `Make Crate File.exe` | the two starters: small C programs against Windows' `kernel32.dll` and `user32.dll` only, no C runtime inside | `core/Tools/windows/launcher.c`, built in the packaging step with the toolchain's clang |
| `app/deckie-desk.exe` | Desk's window, the release build of `desk-shell/`; the `webview` library (section 9) and the WebView2 SDK header's declarations (section 10) are compiled into it | this repository |
| `app/deckie-desk-engine.exe`, `app/deckie-make.exe` | Desk's engine and the program without a window, release builds from `core/`; dr_mp3 and dr_flac (sections 4 and 5) are compiled into both | this repository |
| `app/deckie-listen.exe` | the command-line listening tool, a console program for troubleshooting a tester's microphone (its inputs, and a crate heard live), release build from `core/`; dr_mp3 and dr_flac (sections 4 and 5) and miniaudio (section 15) are compiled into it | this repository |
| `app/desk-web/` | the pages the window shows: `index.html`, `desk.css`, `desk.js`. Deckie's own; they load nothing from the network and carry no font or library of anyone else's | `desk-web/` |
| `app/*.dll` (Swift) | exactly the Swift runtime libraries the four programs' own import tables name, read by `core/Tools/windows/pe_imports.py` and copied from the toolchain the runner installed | section 1 |
| `app/msvcp140.dll`, `msvcp140_1.dll`, `vcruntime140.dll`, `vcruntime140_1.dll` | Microsoft's Visual C++ runtime (below) | the same toolchain folder |
| `app/onnxruntime.dll` | Deckie's own build of ONNX Runtime without the usage-reporting client; the script refuses Microsoft's | section 6 |
| `app/models/` | the two pinned models | sections 7 and 8 |
| the icon, inside the two starters and `deckie-desk.exe` | Deckie's own plain picture (`deck-app/tools/icon-base1024.png`, no word on it; the iPad app's icon adds "Booth"), scaled and written as an `.ico` by `core/Tools/windows/make_ico.py` (Python's standard library only) and compiled by the resource compiler the runner already has (`llvm-rc` from the toolchain, else the Windows SDK's `rc.exe`); the `.ico` is made in each run and not committed | this repository |
| `app/licences/` | this file whole; the table above as `ACKNOWLEDGEMENTS.txt`; ONNX Runtime's `LICENSE` and `ThirdPartyNotices.txt` (Eigen's MPL notice is in it); the two Eigen patches (`core/notices/eigen/`); the Swift runtime's licence texts (`core/notices/swift/`, with their sources and hashes); Microsoft's notice for the Visual C++ runtime; **`webview-LICENSE.txt`** (section 9, the vendored `LICENSE`) and **`Microsoft-WebView2-SDK-LICENSE.txt`** (section 10, the vendored `LICENSE.txt`); and `FILES.txt`, every file in the zip with its size and SHA-256 and what is expected from Windows | |

**Not in the zip, and needed by the window: Microsoft's WebView2 Runtime** (section 10). It is part of Windows 11
and, in Microsoft's words, on "the vast majority of Windows 10 devices"; Deckie does not ship it, link it or
download it. A PC without it gets a message naming Microsoft's page for it, and `Make Crate File` still works there.
Shipping Microsoft's small installer for it ("Evergreen Bootstrapper") would be a new licence question, like the
Visual C++ runtime, and is the owner's to decide; it is not done.

Nothing new was added as a dependency for the window's packaging: the icon tool, the resource script and the
check of each program's kind (`core/Tools/windows/pe_kind.py`) are Deckie's own, in Python's standard library and
the tools the runner already had.

What the Swift runtime brings, listed as this section promised: the standard library and its companions, Foundation
(swift-foundation and swift-corelibs-foundation) and the dispatch library, all **Apache 2.0 with the Runtime Library
Exception**, on the allowlist; and inside Foundation, **ICU 76.1** (the Unicode Consortium's text library) under the
**Unicode License V3**, a short permissive licence of the MIT kind that is **not on the allowlist word for word**.
ICU cannot be left out (Foundation's dates and text need it). **Accepted: the owner, Nov 13, 2026**; the Unicode License
V3 is on the allowlist below, and ICU's licence file ships in the zip (`core/notices/swift/ICU-76.1-LICENSE.txt`).

**Microsoft's Visual C++ runtime ships in the zip** (the owner's yes, Nov 13, 2026, relayed by the main session).
Swift's runtime libraries and `onnxruntime.dll` all load it, and it is not part of every Windows: a PC has it only
when Windows Update or another program installed it, and a copy older than the one Swift was built with would stop
the program from starting. So the zip carries it beside the program, as Swift's own installer does.

| | |
|---|---|
| What | Microsoft's C and C++ runtime libraries for programs built with its Visual C++ tools, version 14 |
| The exact files | `msvcp140.dll`, `msvcp140_1.dll`, `vcruntime140.dll`, `vcruntime140_1.dll`, in the zip's `app` folder, unmodified. Nothing else of Microsoft's is included |
| From where | the copies the Swift 6.4.1 toolchain for Windows installs beside its own runtime libraries (section 1); `package.sh` copies them because the program's import tables name them, and stops if one is missing. Nothing is downloaded |
| Sizes, versions, hashes | all four are version 14.42.34433.0 (read from the files in `pc-package` run 43535065527): `msvcp140.dll`, 575,592 bytes, SHA-256 `9057d39b36b6c7d054865ee2bf9cde7a490fe3b01ec4e82514687e24f576269f`; `msvcp140_1.dll`, 35,944 bytes, `a65249861238e1c18b84ae5d112617c438d83a76b67eddc170ad82dbc2338665`; `vcruntime140.dll`, 120,432 bytes, `da72e6677bd1bcd01c453c1998aaa19aeaf6659f4774cf6848409da8232a95b2`; `vcruntime140_1.dll`, 49,744 bytes, `26e470b29bed3d873e0c328186e53f95e9edbfe0b0fd0cda44743a0b1a04a828`. Each run writes them into its summary, so a toolchain update that changes them shows |
| Notice in the zip | `app/licences/Microsoft-Visual-C++-runtime-NOTICE.txt` (source: `core/notices/microsoft-vc-runtime/NOTICE.txt`), and a row in the acknowledgements |

**Terms:** not open source. The files are Microsoft's "Distributable Code" under the Microsoft Software License
Terms for Visual Studio (`https://visualstudio.microsoft.com/license-terms/`). Quoted from the list those terms
refer to, "Distributable Code Files for Visual Studio 2022"
(`https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution`, read Nov 14, 2026):

```text
If you have a validly licensed copy of such software, you may copy and distribute with your program the unmodified
form of the files listed below, subject to the License Terms for the software.
...
Visual C++ Runtime Files
Subject to the License Terms for the software, you may copy and distribute with your program any of the files within
the following folder and its subfolders except as noted below. You may not modify these files.
[VisualStudioFolder]\VC\redist
```

In plain words: a program may carry these files, unchanged, when whoever distributes it holds a Visual Studio
licence. Two points for the attorney's read, neither checked here: the permission is given to **licensed Visual
Studio users** (the free Community edition counts, within its limits for organisations), so App Hold Media LLC
should hold one; and the copies come from the Swift toolchain's folder, not from a Visual Studio folder of the
owner's, though they are the same Microsoft files. The licence terms themselves were not quoted: the page did not
yield its text to this session.

The zip's starters (`core/Tools/windows/launcher.c`, built twice) still look for the four files before anything
else, in the program's own folder first, and say in plain words what to install should they be missing or too old.
The starters are built with the toolchain's clang against Windows' `kernel32.dll` and `user32.dll` (for the message
box) alone, with no C runtime inside them, so they add no dependency. `DECKIE_SHIP_VC_RUNTIME=0` builds the zip
without the files.

**Windows' Media Foundation** (since Nov 14, 2026, D33) decodes AAC and Apple Lossless files on Windows. It is part
of Windows, like the web view: nothing of it is shipped, linked or downloaded; `core/Sources/CMediaFoundation` opens
`mfplat.dll` and `mfreadwrite.dll` at run time, and on a Windows without them (the "N" editions) such files are
reported as unreadable. No licence to record.

**A test tool, not a dependency:** the workflows encode one MP3 of the synthesised test track with Ubuntu's `ffmpeg`
program (installed with apt in the Linux job, unpinned, as `curl` and `python3` already are there), because no audio
is committed and the Windows runner has no MP3 encoder. Nothing of ffmpeg is linked, shipped or used by the builder.

## 4. dr_mp3, the MP3 decoder (vendored)

dr_mp3 is a single C header file by David Reid that decodes MP3 (MPEG-1, 2 and 2.5 audio, layers I to III); its
decoding core is minimp3 by Lion (lieff). It is vendored: copied into the repository unmodified at
`core/Sources/CDrMp3/include/dr_mp3.h`, compiled as the C target `CDrMp3` (whose `dr_mp3.c` switches on the
implementation, leaves out the file-opening functions, `DR_MP3_NO_STDIO`, and decodes straight to float,
`DR_MP3_FLOAT_OUTPUT`), and used by `core/Sources/DeckieDecode/MP3Reader.swift`. Nothing is downloaded at build
time. The owner approved vendoring it on Oct 28, 2026, and the lead took responsibility for the one download.

| | |
|---|---|
| Version | the header's first lines say `dr_mp3 - v0.7.4 - TBD` (`DRMP3_VERSION_STRING` "0.7.4"): the copy on the `master` branch, whose release date is not set yet, so not a tagged release |
| Source | `https://raw.githubusercontent.com/mackron/dr_libs/master/dr_mp3.h`, downloaded Oct 28, 2026 |
| SHA-256 | `390e4e0ef0cff80fb86ebf1b461d6947cfa4ed699a4fe107e5a5e69a47db2950` |
| Size | 198,991 bytes, 5,140 lines |

The URL names a branch, which moves, so the hash is the pin: anything that does not hash to the value above is not
this file. The commit the branch pointed at is not recorded (the download was the only access to the repository
allowed). Compiled with clang it gives no warnings under the package's flags, `-Wall -Wextra` or `-pedantic
-std=c99`, so no warning is silenced.

**Licence:** a choice of public domain (the Unlicense) or MIT No Attribution (MIT-0). Deckie takes it as public
domain, and under MIT-0 where public domain is not recognised; both are on the allowlist (MIT-0 is MIT without the
condition to keep the notice). The minimp3 code inside is dedicated to the public domain under CC0, also on the
allowlist. Quoted from the end of the header:

```text
This software is available as a choice of the following licenses. Choose
whichever you prefer.

===============================================================================
ALTERNATIVE 1 - Public Domain (www.unlicense.org)
===============================================================================
This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or distribute this
software, either in source code form or as a compiled binary, for any purpose,
commercial or non-commercial, and by any means.

In jurisdictions that recognize copyright laws, the author or authors of this
software dedicate any and all copyright interest in the software to the public
domain. We make this dedication for the benefit of the public at large and to
the detriment of our heirs and successors. We intend this dedication to be an
overt act of relinquishment in perpetuity of all present and future rights to
this software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

For more information, please refer to <http://unlicense.org/>

===============================================================================
ALTERNATIVE 2 - MIT No Attribution
===============================================================================
Copyright 2023 David Reid

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
*/

/*
    https://github.com/lieff/minimp3
    To the extent possible under law, the author(s) have dedicated all copyright and related and neighboring rights to this software to the public domain worldwide.
    This software is distributed without any warranty.
    See <http://creativecommons.org/publicdomain/zero/1.0/>.
```

**Measured against the lab.** On the generated test tones, `DeckieDecode` decodes MP3 to the same length as the lab's
reader and at offset 0 from it, within 1.3e-6 sample for sample (`core/Tests/DeckieDecodeTests/WAVDecodeTests.swift`
has the numbers). The lab's reader, Python's `soundfile` 0.14.0 with its own libsndfile 1.2.2 (which decodes MP3
through mpg123), was installed from PyPI into this cloud session's user folder for that measurement only; nothing
in `core/` uses it.

**How to update:** download the header again to the same path (or a release's copy, if one is chosen), record the
new version line, SHA-256, URL and date here, re-quote the licence block, then run `swift build` (still no warnings)
and `swift test`: the MP3 tests pin frame counts and click positions to the sample. `MP3Reader.swift` switches off
dr_mp3's own trimming through four fields of its `drmp3` struct (`delayInPCMFrames`, `paddingInPCMFrames`,
`totalPCMFrameCount`, `onMeta`) and reads the tag through its metadata callback; check they still mean the same.

## 5. dr_flac, the FLAC decoder (vendored)

dr_flac is a single C header file by David Reid, the author of dr_mp3, that decodes FLAC, native or in an Ogg
container (Ogg-FLAC). It is vendored: copied into the repository unmodified at
`core/Sources/CDrFlac/include/dr_flac.h`, compiled as the C target `CDrFlac` (whose `dr_flac.c` switches on the
implementation and leaves out the file-opening functions, `DR_FLAC_NO_STDIO`, and sets no other option, so Ogg-FLAC
and the frame checksums stay on), and used by `core/Sources/DeckieDecode/FLACReader.swift`. Nothing is downloaded at
build time. The owner approved vendoring it on Oct 28, 2026, and the lead took responsibility for the one
download.

| | |
|---|---|
| Version | the header's first lines say `dr_flac - v0.13.4 - TBD` (`DRFLAC_VERSION_STRING` "0.13.4"): the copy on the `master` branch, whose release date is not set yet, so not a tagged release |
| Source | `https://raw.githubusercontent.com/mackron/dr_libs/master/dr_flac.h`, downloaded Oct 28, 2026 |
| SHA-256 | `b0bf397159f212676454ac9dc92b515adf5d535750bc7a9b122d9a8101ddd100` |
| Size | 523,451 bytes, 12,444 lines |

The URL names a branch, which moves, so the hash is the pin: anything that does not hash to the value above is not
this file. The commit the branch pointed at is not recorded (the download was the only access to the repository
allowed). Compiled with clang it gives no warnings under the package's flags, `-Wall -Wextra` or `-pedantic
-std=c99`, so no warning is silenced.

**Licence:** the same choice as dr_mp3's, word for word: public domain (the Unlicense) or MIT No Attribution
(MIT-0). Deckie takes it as public domain, and under MIT-0 where public domain is not recognised; both are on the
allowlist. The file holds no code under any other licence. Quoted from the end of the header:

```text
This software is available as a choice of the following licenses. Choose
whichever you prefer.

===============================================================================
ALTERNATIVE 1 - Public Domain (www.unlicense.org)
===============================================================================
This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or distribute this
software, either in source code form or as a compiled binary, for any purpose,
commercial or non-commercial, and by any means.

In jurisdictions that recognize copyright laws, the author or authors of this
software dedicate any and all copyright interest in the software to the public
domain. We make this dedication for the benefit of the public at large and to
the detriment of our heirs and successors. We intend this dedication to be an
overt act of relinquishment in perpetuity of all present and future rights to
this software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

For more information, please refer to <http://unlicense.org/>

===============================================================================
ALTERNATIVE 2 - MIT No Attribution
===============================================================================
Copyright 2023 David Reid

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
*/
```

**Measured against the lab.** On the generated test tones, 16-bit and 24-bit, `DeckieDecode` decodes FLAC to the
same length as the lab's reader, at offset 0 from it, every sample identical
(`core/Tests/DeckieDecodeTests/FLACDecodeTests.swift` has the numbers). The lab's reader is the same `soundfile`
0.14.0 with libsndfile 1.2.2 as for MP3 (section 4); libsndfile decodes FLAC through libFLAC. It cannot read
Ogg-FLAC, which dr_flac reads by default.

**Where dr_flac alone differs from the lab**, each handled in `FLACReader.swift` and pinned by a test: it cannot
open a file with an ID3v2 tag in front (it skips the tag, then reads the metadata blocks from byte 42, inside it),
so the reader skips the tags itself; it drops a frame whose checksum fails and goes on, and at a frame it cannot
parse, or a cut, stops as if the stream had ended, all without an error, so the reader reads frame by frame,
checks the frame numbers and refuses such files, as the lab does; and it decodes past STREAMINFO's frame count,
where the lab stops, so the reader stops there too.

**How to update:** download the header again to the same path (or a release's copy, if one is chosen), record the
new version line, SHA-256, URL and date here, re-quote the licence block, then run `swift build` (still no warnings)
and `swift test`: the FLAC tests pin every sample of the test tones and the messages for damaged files.
`FLACReader.swift` reads the `drflac` struct's `channels`, `sampleRate`, `bitsPerSample`, `totalPCMFrameCount`,
`maxBlockSizeInPCMFrames` and `memoryStream` (its read position), and the current frame's header numbers and
`pcmFramesRemaining`; check they still mean the same.

## 6. ONNX Runtime, the model runtime (header vendored, library opened at run time)

ONNX Runtime is Microsoft's engine for running trained models saved as ONNX (an open file format for neural
networks). `DeckieInference` uses it to run the Beat This! model (section 7). Microsoft's own Swift package builds
only on Apple's systems (track M section 6), so Deckie calls ONNX Runtime's C interface itself:

- **The header is vendored.** `onnxruntime_c_api.h` and the two headers it includes, `onnxruntime_ep_c_api.h` and
  `onnxruntime_error_code.h`, are copied unmodified from the Linux release archive into
  `core/Sources/COnnxRuntime/include/` (the Windows archive's copies are the same but for Windows line endings).
  With a small C file of Deckie's, `deckie_ort.c`, they make the C target `COnnxRuntime`.
- **The library is opened at run time, not linked.** `deckie_ort.c` opens the shared library with `dlopen`
  (`LoadLibraryExW` on Windows), looks up its one entry point, `OrtGetApiBase`, and asks it for the function table
  of the header's API version, 31; a library too old to offer it is refused with its version. So `swift build`
  needs no ONNX Runtime anywhere, which keeps the Windows probe and a fresh checkout building, and the tests that run
  a model skip, saying why, where the library is missing. The library's path comes from the environment variable
  `DECKIE_ONNXRUNTIME_LIB`, or by default `core/.deps/onnxruntime/lib/libonnxruntime.so` in the checkout.
- **The library is fetched per machine, not committed.** `core/Tools/fetch-onnxruntime.sh` downloads the Linux
  archive, checks its SHA-256 (below) before unpacking anything, and unpacks it into `core/.deps/onnxruntime/`, which
  `.gitignore` keeps out of the repository; CI caches that folder. Nothing is downloaded at build time or during
  analysis.
- **Its usage reporting is switched off before it starts.** Microsoft's official builds report usage to Microsoft
  unless the environment variable `ORT_DISABLE_TELEMETRY` is set before the library starts (the archive's
  `Privacy.md` says so; the Linux library carries Microsoft's 1DS reporting client and the address
  `mobile.events.data.microsoft.com`, the Windows one reports through Windows' event tracing). `deckie_ort.c` sets
  the variable to `1` in Deckie's own process before opening the library, unless the user already set it, and a test
  checks it; the C API's `DisableTelemetryEvents` is called too, as a second layer, though on its own it would come
  after the client has started. The Python tools below that import the `onnxruntime` package set the same variable
  before importing it, and both workflows set it for every step. Found Oct 29, 2026 (status log entry 12).
- **A shipped build carries a library we build ourselves, without the client** (the main session's decision, Oct
  29, 2026, recorded on `main` as a note on D3 and in the charter's constraints). The variable closes the matter for
  development, CI and the bench only, because it trusts the library to honour it. Before the first PC build, and
  before any Mac bench binary is handed to an engine bound for TestFlight, ONNX Runtime is built on the same CI from
  its pinned release tag with `--no_telemetry` (the build option that leaves the 1DS client out), and the resulting
  archives are pinned here by size and SHA-256 like the official ones. The promise is a release test, not the
  variable: `OnnxRuntime.ReportingClientScan` reads a library file for the client's traces (the reporting address,
  the 1DS client's own names, the SQLite and mbedTLS text inside it, and the Windows event-tracing provider name),
  and the test `shippedLibrariesCarryNoReportingClient` fails on any library named in `DECKIE_SHIPPED_ONNXRUNTIME`
  (paths separated by `:`, `;` on Windows) that carries one. The build time and the size difference against the
  official library go into the status log when the build exists.

The owner approved downloading the release archives on Oct 28, 2026, and the lead took responsibility for them.

| | |
|---|---|
| Version | 1.31.1: release tag `v1.31.1`, built Oct 23, 2026 from commit `41d4d61f14b9c1dd0b2ccda1e9b85dd415fd0496` (the archives' `GIT_COMMIT_ID`); C API version 31. The tag itself points at `6af1a932e2286d5c58166085d24c68783033edee`, not at that commit (a lightweight tag; found by the first run of Deckie's own build, Oct 29, 2026): Microsoft packaged 1.31.1 from a later point of the release branch than it tagged. Deckie's own build uses the archives' commit, the source of the binaries developed against, and the workflow pins both and stops if either moves |
| Source | `https://github.com/microsoft/onnxruntime/releases/download/v1.31.1/<archive>`, downloaded Oct 28, 2026, when it was the latest release. GitHub's API refused this session (`releases/latest` answered that the repository is not enabled for it), so "latest" was read from the repository's tags (`git ls-remote --tags`, the highest `vX.Y.Z`), not from GitHub's own "latest" label |
| Linux x86_64 archive | `onnxruntime-linux-x64-1.31.1.tgz`, 11,413,655 bytes, SHA-256 `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`, pinned in `fetch-onnxruntime.sh` |
| Windows x64 archive | `onnxruntime-win-x64-1.31.1.zip`, 82,929,944 bytes, SHA-256 `5869e26bb25314375f2d5ef1877e3ea06b1543d6c710e6e4a1ec2f7177ab4b2c`, pinned in `fetch-onnxruntime.sh` since Nov 13, 2026 (run in Git Bash on Windows it fetches this archive, or with `--deckie` Deckie's own, below, which is what the Windows workflows use); most of it is debug symbols (`.pdb`, 429 MB unpacked), which the script does not unpack |
| macOS arm64 archive | `onnxruntime-osx-arm64-1.31.1.tgz`, 36,936,435 bytes, SHA-256 `2e1344a1926ee50eb25b38153cb6992c3567515aef0e677a1a520a1798896d6f`, downloaded Oct 29, 2026 to record these facts for the Mac bench (its `GIT_COMMIT_ID` is the same commit); about half of it is debug symbols (`.dSYM`), not needed. The Mac fetches it by the same pinned pattern once the owner says yes in the main session |
| The libraries in them | `lib/libonnxruntime.so.1.31.1`, 29,345,384 bytes, SHA-256 `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`; `lib/onnxruntime.dll`, 17,253,728 bytes, SHA-256 `cb2fa518b18356617f6f9f460c012501da2819ec7e5c1d80bd8f5de20492db0c`; `lib/libonnxruntime.1.31.1.dylib`, 44,797,256 bytes, SHA-256 `17500d6b1e37e70f43a2c57d94233a1bc29fbcb297be0a5f8c7c13184f3307ba`. The macOS library carries the 1DS reporting client too (its address, namespace and source-file names are in it) but none of curl, mbedTLS or SQLite: on macOS the client uses the system's own HTTP, TLS and database libraries. `ORT_DISABLE_TELEMETRY` is honoured there as on Linux |
| Vendored headers | `onnxruntime_c_api.h`, 422,790 bytes, SHA-256 `43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa`; `onnxruntime_ep_c_api.h`, 165,249 bytes, `b64036772115dbc6f06a900487ce22d34e862100db03e2ad62210758e27a19b2`; `onnxruntime_error_code.h`, 2,775 bytes, `5ce3b054e798eced8d14f5b86e98692fd33470463f96194ce0700a2d53dd8721` |

**Deckie's own build** (the library a shipped build carries; first built Oct 29, 2026, the workflow's run 2). The workflow
`.github/workflows/onnxruntime-build.yml` builds the release above on GitHub's machines, Linux x86_64
(`ubuntu-latest`), Windows x64 (`windows-latest`) and macOS arm64 (`macos-latest`), when started by hand (Actions,
onnxruntime-build, Run workflow) and when a push changes the workflow or its scripts. Each job checks out commit
`41d4d61f14b9c1dd0b2ccda1e9b85dd415fd0496`, the archives' commit, and stops if the tag `v1.31.1` moves from the commit
pinned beside it (the table above), then runs ONNX Runtime's
own `build.sh` (`build.bat` on Windows) with `--config Release --build_shared_lib --parallel --skip_tests
--skip_submodule_sync --no_telemetry --compile_no_warning_as_error --cmake_extra_defines onnxruntime_BUILD_UNIT_TESTS=OFF
FETCHCONTENT_TRY_FIND_PACKAGE_MODE=NEVER`, plus `--osx_arch arm64 --apple_deploy_target 14.0` on macOS (14.0 being the
oldest macOS Microsoft's macOS archive is built for) and, on Windows, the Visual Studio generator the machine has: a
CPU-only release build of the shared library, tests neither built nor run, without the reporting client. The
workflow's comments say where each flag comes from. **Its dependencies** (abseil, Eigen, protobuf, ONNX, flatbuffers
and the rest of what a CPU build needs) are downloaded by the build itself, through CMake, from the addresses in
ONNX Runtime's `cmake/deps.txt` at that commit, each checked against the SHA-1 written beside it there, and never
taken from what the build machine has installed. One of them, mp11 (Boost.Mp11, header-only), is declared without a
hash in ONNX Runtime's CMake, so `core/Tools/onnxruntime-build.py` fetches it first, checked against deps.txt the same
way, and hands CMake that copy. With `--no_telemetry` the 1DS client, and the curl, mbedTLS, SQLite and zlib it
brings, are neither fetched nor built. **The gate:** before uploading, each job scans its library with
`core/Tools/scan-onnxruntime.sh` (Linux, macOS) or `scan-onnxruntime.ps1` (Windows), whose markers are copies of
`ReportingClientScan.markers` that a first job checks against the Swift list, and uploads nothing that carries any.
Each job then uploads an archive named like Microsoft's with `-deckie-no-telemetry` added and laid out the same way
(the library and its links, the three vendored headers, checked against the vendored copies, `LICENSE`,
`ThirdPartyNotices.txt`, `Privacy.md`, `VERSION_NUMBER`, `GIT_COMMIT_ID`), with a `.sha256` file beside it, and writes
the library's and the archive's sizes and SHA-256 values and the build time into its job summary. Started with
`publish` ticked, the workflow puts them on this repository's release `onnxruntime-1.31.1-deckie-no-telemetry`
(`https://github.com/idontlikecodemuch/deckie/releases/tag/onnxruntime-1.31.1-deckie-no-telemetry`), from which
`fetch-onnxruntime.sh --deckie` fetches the Linux archive, or on Windows (Git Bash) the Windows x64 one, each checked against the hash recorded here and in the script. There is no archive for Windows on Arm: none is built or pinned, and GitHub's Arm Windows machines have not been tried with this build; a PC with an Arm processor runs the x64 program through Windows' own emulation, untested.

| Platform | File | Bytes | SHA-256 |
|---|---|---|---|
| Linux x86_64 | `onnxruntime-linux-x64-1.31.1-deckie-no-telemetry.tgz` (published) | 10,183,126 | `aa2ea7283836606d6a7eda70b0e67d7a35a801ef99268d275c62c7b9374b9ecf` |
| | `lib/libonnxruntime.so.1.31.1` in it | 27,162,888 | `e7f280f9f2805cfe1b5f0e488388f845bded5bd7dee8e75883cb4dd604c175a3` |
| Windows x64 | `onnxruntime-win-x64-1.31.1-deckie-no-telemetry.zip` (published) | 6,632,634 | `6a5b551f3b446f1d38f3b55cfb058e8ae8e9a6632834ada83a26da624a79a48f` |
| | `lib/onnxruntime.dll` in it | 18,449,408 | `7e271be626f38602c07c9a9e40d578b4739c3f48047b34f9cc74748d99c1909f` |
| macOS arm64 | `onnxruntime-osx-arm64-1.31.1-deckie-no-telemetry.tgz` (published) | 8,078,821 | `f6f5b2909767ab8c032e0d60b757c5853f1fd4866261d016ceb1003c3fcc9d43` |
| | `lib/libonnxruntime.1.31.1.dylib` in it | 28,793,144 | `11aaad020b6da108e1ba24393d77a431884cf1a9b4097198e3c48f7c31b0f7c1` |

**Published** Oct 29, 2026, with the owner's approval, by the workflow's publish run (run 6) to the release
`https://github.com/idontlikecodemuch/deckie/releases/tag/onnxruntime-1.31.1-deckie-no-telemetry`, each archive
with a `.sha256` beside it. All three were fetched back here the same day, matched their hashes, and passed the
Swift release test (`shippedLibrariesCarryNoReportingClient`: no marker on Linux and macOS; on Windows the
provider's name alone, reported, not fatal). Reproducibility: the Linux and macOS libraries hashed the same in two
independent builds (runs 2 and 6), the Windows one did not (`790026a5…` in run 2, `7e271be6…` in run 6: the linker
writes a build time into the file), so the pinned values are the published ones and a rebuild of Windows gives a
new hash to record. Build times in run 6: Linux 21 min 34 s, macOS 24 min 42 s, Windows 46 min 33 s.

Run 2 (Oct 29, 2026), wall clock from configure to the finished library, on GitHub's 4-core machines: Linux 22 min
42 s, macOS 21 min 53 s, Windows 46 min 54 s. Against Microsoft's libraries: Linux 27,162,888 bytes against
29,345,384 (7.4 percent smaller, the client and its curl, mbedTLS, SQLite and zlib gone); macOS 28,793,144 against
44,797,256 (35.7 percent smaller: Microsoft's also holds the CoreML and WebGPU execution providers this CPU-only
build leaves out); Windows 18,449,408 against 17,253,728 (6.9 percent larger, Microsoft's being built with
link-time optimisation this build does not use). The Linux and macOS gates found 0 of 9 markers; the Windows gate
found 1 of 9, the event-tracing provider's name, as predicted below. Two things found while reading ONNX Runtime's
build files at the pinned commit, both decided by the main session: **on Windows**, `--no_telemetry` means the
event-tracing provider is never registered (the Windows environment then holds ONNX Runtime's base telemetry class,
whose functions do nothing, instead of `WindowsTelemetry`), but the provider's definition,
`onnxruntime/core/platform/windows/telemetry.cc`, is compiled into every Windows build, so its name,
`Microsoft.ML.ONNXRuntime`, stays in the DLL (run 2 confirmed it), and the rule for it is below; and **Eigen**: ONNX Runtime's build applies
two patches of its own to Eigen's source on every platform (`cmake/patches/eigen/s390x-build.patch` and
`s390x-build-werror.patch`, as Microsoft's builds do), changing three files used only on IBM Z (s390x) and
`Eigen/src/Core/RandomImpl.h` (a branch for big-endian machines only), so the MPL decision below, which rests on
Deckie shipping Microsoft's library unrebuilt with Eigen unmodified, meets a rebuilt library whose Eigen files are
patched, though not in any code these three platforms compile differently.

**Licence:** MIT, on the allowlist. Quoted from the archives' `LICENSE` (1,073 bytes, SHA-256 `2f07c72751ae...`, the
same text in both); each vendored header begins "Licensed under the MIT License":

```text
MIT License

Copyright (c) Microsoft Corporation

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**What the library carries.** The archives' `ThirdPartyNotices.txt` (338,088 bytes, SHA-256 `143764b952fd...`) lists
the code of others built into ONNX Runtime, across all of its builds. Most of it is under licences on the allowlist
(Apache 2.0, BSD, MIT, zlib, public domain). One entry is under the Mozilla Public License 2.0: **Eigen**, a C++
maths library. ONNX Runtime's CPU kernels use Eigen, so the library file contains MPL 2.0 code. MPL 2.0 is copyleft
file by file: it covers Eigen's own files (unmodified in ONNX Runtime's build) and not Deckie's code, and a binary
distribution must tell its users where Eigen's source is. Nothing of ONNX Runtime's is built into Deckie's program.

The notice text is the file `ThirdPartyNotices.txt` at the top of the archive's one folder, beside `LICENSE`;
`fetch-onnxruntime.sh` unpacks it to `core/.deps/onnxruntime/ThirdPartyNotices.txt`. Eigen's entry starts at its
line 417 (after the `_____` that separates entries) and runs on with the licence's full text; its first lines:

```text
Eigen

MPL v2.0
Mozilla Public License Version 2.0


==================================

1. Definitions

--------------
```

**What the official Linux library carries for its reporting client** (read from the library's own strings, Oct
29, 2026). Besides the notice file's entries, the official Linux library statically contains, for the 1DS client
above: **curl 8.20.0** (the curl licence, an MIT-style permission notice that is not on the allowlist word for
word; the notice file lists it), **mbedTLS** (Apache 2.0), **SQLite 3.53.1** (public domain) and **zlib** (zlib
licence). The official Windows library has none of these. **Decision** (the main session, Oct 29, 2026): the curl
licence is not added to the allowlist; these four are present only in the official development binaries and leave
with the client when Deckie's own `--no_telemetry` build replaces them (above). Should that build still link any of
them, which and why is reported to the main session before anything ships. RapidJSON, whose test files carry the
JSON Licence, leaves no trace in either library.

**The MPL 2.0 decision** (the main session, Oct 28, 2026). Files under MPL 2.0 ship when they are unmodified, with
their notices in the app's acknowledgements. Any change Deckie ever makes to an MPL file is published. Where an
equivalent under a licence already on the allowlist exists, it is preferred. Eigen inside ONNX Runtime qualifies as
it is: Deckie ships Microsoft's library file without changing or rebuilding it, and the acknowledgements carry
Eigen's entry from the notice file above. MPL 2.0 is on the allowlist in those terms (below).

**Eigen is patched by ONNX Runtime's build, and the wording follows** (the main session, Oct 29, 2026, a note on
D14). Reading the build files for Deckie's own build showed that ONNX Runtime applies two patches of its own to
Eigen's source on every platform, in Microsoft's builds too: `cmake/patches/eigen/s390x-build.patch` (three files used
only on IBM Z and one big-endian-only branch in `Eigen/src/Core/RandomImpl.h`) and `s390x-build-werror.patch`. Nothing
compiled on Linux, Windows or macOS differs. The MPL asks that modified files' source be available, so the two patch
files (ONNX Runtime's own, MIT) are committed in `core/notices/eigen/` with their hashes and ship beside Eigen's notice
in the acknowledgements, and the acknowledgements say: "unmodified by Deckie; carries ONNX Runtime's two published
patches (IBM Z builds; nothing compiled on Linux, Windows or macOS differs)".

**The Windows event-tracing provider and the scan** (the main session, Oct 29, 2026, a note on D3). With
`--no_telemetry` the Windows build never registers its event-tracing provider, but the provider's definition
(`onnxruntime/core/platform/windows/telemetry.cc`, name `Microsoft.ML.ONNXRuntime`) is compiled into every Windows
build, so its name stays in the library: run 2 confirmed it (1 of 9 markers, the name alone). So the Windows scan
(`core/Tools/scan-onnxruntime.ps1`) and the Swift scan's `ReportingClientScan.verdict` report that one marker, in a
`.dll` only, as "present, never registered", naming the one call that would register it, `TraceLoggingRegisterEx`
in `WindowsTelemetry::WindowsTelemetry()`, and why it never runs: with `--no_telemetry` neither
`USE_WINDOWS_TELEMETRY` nor `USE_1DS_TELEMETRY` is defined, so `WindowsEnv` (`windows/env.h`) holds the base
`Telemetry` class and that constructor is never called. Every other marker still fails hard, in any file, and the
name fails too in a file that is not a `.dll`. No patched build. Because a later version could register the provider whatever the flag,
the scan is not the only guard: the update steps below include rereading `windows/telemetry.cc`.

**How to update:** choose the release and read its notes for changes to the C API; reread
`onnxruntime/core/platform/windows/telemetry.cc` and `windows/env.cc` and confirm that nothing registers the
event-tracing provider when `onnxruntime_USE_TELEMETRY` is off; fetch the Eigen patches at the new commit into
`core/notices/eigen/` and update its table; download both archives from the
release page; record their sizes and SHA-256 values here, and the Linux archive's in `fetch-onnxruntime.sh`
(`VERSION`, `SHA256`, `SIZE`); copy the three headers from the Linux archive over the vendored ones and record their
hashes (a new API version changes `ORT_API_VERSION`, so the test that expects 31 changes with it; the shim then
refuses libraries older than the header, while newer libraries still offer the older version); re-quote `LICENSE`
and reread `ThirdPartyNotices.txt` for new licences; reread `Privacy.md` and check that `ORT_DISABLE_TELEMETRY` is
still the switch (`strings` on the library should show it); delete `core/.deps/onnxruntime` and run the script again;
run `swift build` (no warnings) and `swift test`, which reruns the beat tracker's parity tests. CI fetches the new
archive once, since the script's hash is its cache key. Then rebuild Deckie's own archives: change `ORT_VERSION`,
`ORT_TAG`, `ORT_COMMIT`, `RELEASE_TAG` and the archive names in `onnxruntime-build.yml`, run it with `publish`, and
record its archives above and the Linux one in `fetch-onnxruntime.sh` (`--deckie`).

## 7. Beat This!, the beat tracker (exported once, fetched by pinned hash; development-only Python tools)

Beat This! is the beat and downbeat tracker of Francesco Foscarin, Jan Schlüter and Gerhard Widmer (Institute of
Computational Perception, JKU Linz; "Beat This! Accurate Beat Tracking Without DBN Postprocessing", ISMIR 2024),
published as the Python package `beat_this` with trained checkpoints (a checkpoint is a saved set of a network's
learned numbers, its weights). Deckie uses the `final0` checkpoint, the paper's main model trained on all its data
except the GTZAN set, with seed 0, exported to ONNX:

- `core/Tools/export_beat_this.py` loads the checkpoint through the package's own loader, which downloads it once
  from the authors' file share (the package's `CHECKPOINT_URL`; the checkpoints are not on GitHub's release pages),
  checks its SHA-256, exports the network alone (spectrogram in, beat and downbeat logits out, for any length) to
  `core/.models/beat_this_final0.onnx`, which `.gitignore` keeps out of the repository, and checks the export
  against PyTorch. The model file is not committed: it is published once and fetched by its hash (below).
- The rest of the package's method, the spectrogram, the chunking of long pieces and the peak picking, is ported to
  Swift in `DeckieCore` (`Sources/DeckieCore/Beat/`), following the package's source; no Python runs during
  analysis.

An export gives the same bytes only with the same tool versions (another torch writes another graph), so every
machine fetches the pinned file instead of exporting it (the main session, Oct 29, 2026): the exported graph is
published as an asset of this repository's release `models-1`,
`https://github.com/idontlikecodemuch/deckie/releases/download/models-1/beat_this_final0.onnx` (82,098,829 bytes,
SHA-256 `f1d932049c9344ae3b1192673ef895c97807ba59fc1aa3d4e8d3d17c43c9b8dc`), with `beat_this_final0.onnx.sha256`
beside it. `core/Tools/fetch-models.sh` downloads it and moves it into `core/.models/` only once its SHA-256 is the
one pinned in the export script (`ONNX_SHA256`, read from there, so the value is recorded in code once); CI does the
same when its cache misses. When the release or the file cannot be had, or a file does not match, the script says
which and falls back to the export above, which also remains the way to make the next version: that goes into a new
release (`models-2`, with both models, its tag then written in `fetch-models.sh`), so that an older checkout still
finds the file its hash names. Until `models-1` exists, each run of `core-linux.yml` keeps the two pinned files and
their `.sha256` files for 90 days as the run artifact `models-beat-this-f1d93204-yamnet-96bb0dc5`.

The owner approved the downloads (the model, the package and the Python tools that export it) on Oct 28, 2026,
and the lead took responsibility for them.

| | |
|---|---|
| Package | `beat_this` 1.1.0 from PyPI (`beat_this-1.1.0-py3-none-any.whl`, SHA-256 `3f2b2d1e027c6dac380bf80c71555e3c28a4036a7f1af20129a945915a72a645`); repository `https://github.com/CPJKU/beat_this` |
| Checkpoint | `final0`: `https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/final0.ckpt`, downloaded Oct 28, 2026, 81,058,141 bytes, SHA-256 `8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331` (pinned in the export script, which refuses any other file). A PyTorch Lightning 2.3.0 checkpoint of 20,251,712 parameters, read with `weights_only=True` (tensors only, no code is run) |
| Exported model | `beat_this_final0.onnx`, 82,098,829 bytes, SHA-256 `f1d932049c9344ae3b1192673ef895c97807ba59fc1aa3d4e8d3d17c43c9b8dc` (also in the export script, which says whether a new export matches), ONNX opset 17; input `spect` (float32, 1 x T x 128), outputs `beat` and `downbeat` (float32, 1 x T), T free. Two exports here gave these same bytes: one under Python 3.13, one in a fresh Python 3.12 environment set up as CI sets it up |
| Export check | largest difference between ONNX Runtime 1.31.1 and PyTorch in a logit: 2.3e-6 on random spectrograms of 13 to 1,512 frames, 1.1e-5 on a click track whose logits reach 12.5 |

**Licence:** MIT, on the allowlist, for the code and, as the authors state, for the published weights. Quoted from
the repository's `LICENSE`, fetched raw from GitHub (`https://raw.githubusercontent.com/CPJKU/beat_this/main/LICENSE`)
on Oct 28, 2026 (1,113 bytes, SHA-256 `909ab6549794...`; the wheel carries the identical file):

```text
MIT License

Copyright (c) 2024 Institute of Computational Perception, JKU Linz, Austria

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

and from the repository's README (fetched the same way, 17,037 bytes, SHA-256 `be7b51a9b6ff...`), section "License":

```text
The code and the published model weights are released under the [MIT license](LICENSE). Note that some of the training files are fully copyrighted or under limited Creative Commons licenses, and it is up to the user to assess whether this may impact their use case.
```

So the weights are under the same terms as the code. The second sentence leaves it to users to judge whether a model
trained partly on copyrighted recordings and recordings under limited Creative Commons licences affects them. That is
a question about the training data, not a licence on the weights, and the main session's training-data rule (in the
allowlist below) now answers it: the MIT weights ship even though Deckie could not ship the recordings they were
trained on, unless one of those data sets' own licences forbids commercial use, in which case the weights count as
non-commercial. The rule asks for each data set, its licence and the trainer to be recorded here beside the weights:
that record follows (Oct 29, 2026). In short, three sets state non-commercial terms on their own pages (ASAP, RWC,
Filosax), much of the rest is commercial music the sets do not license, and the trainer holds no rights in the
recordings. Under the Oct 28 wording that read as non-commercial; the owner decided on Oct 29 (P19, now D15 in the
allowlist below) that weights ship under their publisher's licence with the training sets recorded as disclosure, so
Beat This! ships, MIT, with the record below shown in the acknowledgements.

**Published** Oct 29, 2026, with the owner's approval: the release `models-1`
(`https://github.com/idontlikecodemuch/deckie/releases/tag/models-1`) carries `beat_this_final0.onnx` and `yamnet.onnx`
with their `.sha256` files, published by `.github/workflows/models-publish.yml` from the branch `assets/models-1`
after checking the pinned hashes; `fetch-models.sh` verified both downloads against the pins the same day.

**The export is not reproducible byte for byte.** The same script with the same pinned requirements gives a graph
whose numbers agree (the export's check against PyTorch passes everywhere) but whose bytes differ with the torch
build that made it: this container's export is the pinned `f1d93204…`, GitHub's Ubuntu machine makes `ab1203af…`,
the Mac `442de936…` (Oct 29, 2026). That is why the pinned file is published once (the release `models-1`) and
fetched by hash rather than re-exported per machine; the export remains the fallback, numerically equivalent, and
a machine running on its own export records that graph's hash, not the pinned one.

**Training data.** This is the record the "Still to do" above asks for: what the `final0` checkpoint was trained on,
on what terms each data set's audio and beat annotations are published, and who trained it. All of it was read on
Oct 29, 2026, from the places named; where a host did not answer, the text says so. A *beat annotation* is a list of
the times of a piece's beats, in most sets with the first beat of each bar (the *downbeat*) marked; the network learns
to reproduce them. A *spectrogram* is a picture of a recording's frequencies over time, which the network reads in
place of the audio. Creative Commons (CC) terms: BY means credit the author, NC non-commercial use only, SA
share-alike (adaptations keep the same licence); CC BY and CC BY-SA allow commercial use, CC BY-NC and CC BY-NC-SA do
not. "Own page" below means the distributor's own page, read on GitHub. "mirdata" means the loader for that set in
mirdata (`https://github.com/mir-dataset-loaders/mirdata`, file `mirdata/datasets/<set>.py`), an open-source Python
library for music data sets whose loaders record a licence line and a download address; that is second-hand evidence,
its maintainers' reading and not the distributor's word.

*What `final0` saw.* The README (`https://raw.githubusercontent.com/CPJKU/beat_this/main/README.md`): "`final0`,
`final1`, `final2`: Our main model, trained on all data except the GTZAN dataset, with three different seeds"; its
training section says "All 16 datasets and annotations must be correctly set up". The training code (`launch_scripts/train.py` and
`beat_this/dataset/dataset.py` on GitHub, read through the fetch tool) makes GTZAN the only test set and keeps it out of
training and validation. From every other set it takes each piece that the set's `single.split` file marks `train` or
`val` (all 15 have one; GTZAN has none), and the `--no-val` flag, which the README's commands for `final0` to `final2`
use, moves the `val` pieces into training as well. No piece is marked as a test piece. So `final0` was trained on every
piece of the 15 sets in the table below, including the pieces the paper holds out as test folds in its 8-fold
cross-validation (testing in which each eighth of the data takes a turn at being held out); the only data it never saw
is GTZAN. The paper could not be fetched (see the last paragraph); web-search excerpts of its text give 4,556 pieces for
these sets after dropping two (a Beatles piece without downbeats and one with empty beats), with about 15 percent of
each set as the validation part, GTZAN's 993 pieces as the test set, SIMAC and SMC as beats only, and RWC as four
collections (classical, pop, royalty-free, jazz). One excerpt says Filosax is used as its backing tracks only and
GuitarSet as its comping (accompaniment) tracks only; a second search did not repeat that, so it is unconfirmed.

*Where the files come from.* The beat annotations are copied into `https://github.com/CPJKU/beat_this_annotations`
(own page: v1.0 is the paper's set, v1.1 has corrections; `LICENSE` is MIT, "Copyright (c) 2024 Institute of
Computational Perception"). Its README names each set's source, says only "Please cite the relevant papers when using
these beat annotations", and states no terms for any set; the MIT line is on the repository. The authors do not publish
the audio. The spectrograms they trained on are published as one .zip per set in Zenodo record 13922116 (named in the
README; zenodo.org did not resolve, so any licence the record carries is unread), and the README's way to rebuild them
needs the user to hold the original audio.

| Data set: what it is | Audio: who has it, on what terms | Beat annotations: who, on what terms |
|---|---|---|
| **Ballroom**: 698 excerpts of about 30 s, eight dance styles (Gouyon et al., ISMIR 2004 tempo contest) | Commercial music the set does not license: the 30 s previews on ballroomdancers.com, a CD seller (search text of the Extended Ballroom paper, Marchand and Peeters); the contest copy is at mtg.upf.edu (not read). No licence read. mirdata: CC BY-NC-SA 4.0, without saying for which part | Krebs, Böck and Widmer (ISMIR 2013), `https://github.com/CPJKU/BallroomAnnotations`: no licence stated (own page); "It does not include the audio files" |
| **SIMAC**: the rhythm part of the EU project Semantic Interaction with Music Audio Contents; beats only | Not published (mirdata: "not available for download"); where the audio comes from is not stated in what I read. mirdata: CC BY-NC-SA 4.0 (its source, semanticaudio.org, not tried) | Böck, Davies and Knees (ISMIR 2019), `https://github.com/superbock/ISMIR2019`, folder `simac/`: no licence file or statement on the page (own page) |
| **SMC**: 217 excerpts of 40 s chosen because beat trackers find them hard (Holzapfel et al., IEEE TASLP 2012; MIREX 2012); beats only | Source of the audio and its licence not found: search excerpts give no licence and no public download | Holzapfel et al.; copy in `superbock/ISMIR2019`, folder `smc/`: no licence stated (own page) |
| **Hainsworth**: 222 excerpts of about 60 s, six genres (Hainsworth's PhD thesis, 2004) | Commercial music the set does not license: "drawn directly from CD recordings" (search text of a downbeat-tracking review, arXiv 1906.03870). mirdata: "not available for download", yet gives CC BY-NC-SA 4.0 with no source I could read | Hainsworth's, revised by Böck et al. in 2014 (mirdata); copy in `superbock/ISMIR2019`, folder `hainsworth/`: no licence stated (own page) |
| **HJDB**: hardcore, jungle and drum and bass dance music, 235 or 236 excerpts of 30 s to 2 min, sources differ (Hockman, Davies and Fujinaga, ISMIR 2012) | Source and licence not stated in anything read; the Zenodo record is said to link to where the audio can be had, and to say that many of these sets' audio is not public (search text; zenodo.org not resolved) | Downbeats by a drum-and-bass musician (search text); copy in `superbock/ISMIR2019`, folder `hjdb/`: no licence stated (own page) |
| **Beatles**: 179 songs with beats, chords, keys, sections (Isophonics, Queen Mary C4DM) | Commercial recordings the set does not license: mirdata, "audio files ... are not available for download", the user supplies a copy | Isophonics, isophonics.net (not tried); mirdata: "we couldn't find the license information"; copy in `superbock/ISMIR2019`, folder `beatles/`: no licence stated (own page) |
| **Harmonix Set**: 912 Western pop tracks, beats, downbeats, structure (Nieto et al., ISMIR 2019; reproduced and partly corrected in a later paper the annotation README says to cite as well) | Not included: YouTube links (the uploaders' audio) and alignment scores; no audio licence on the page. A 1.2 GB archive of mel spectrograms (spectrograms on a hearing-based pitch scale) is on Dropbox: "Users must agree to the License included before using these data" (own page) | Oriol Nieto, `https://github.com/urinieto/harmonixset`: MIT, "Copyright (c) 2019 Oriol Nieto" (`LICENSE` read raw): commercial use allowed |
| **RWC**: the Real World Computing music database, AIST, Japan (Goto et al.); pop (100 songs), jazz (50), classical (50) per mirdata, plus royalty-free | Recorded for the database, not released commercial music (mirdata). Original terms, as mirdata quotes them: "Users who have submitted the Pledge and received authorization may freely use the database for research purposes". Re-released as RWC 2.0 on Zenodo (record 17177919) "under a Creative Commons license" of unnamed kind (own page, `https://github.com/rwc-music/rwc-annotations`; zenodo.org not resolved); mirdata gives CC BY-NC 4.0 for RWC Popular | AIST's annotations (staff.aist.go.jp, not tried), partly corrected by Böck and by Foscarin (annotation README). The newer set at `rwc-music/rwc-annotations`: "licensed under the CC BY-NC 4.0" (own page): non-commercial |
| **TapCorrect**: 101 tracks, tapped beats corrected by a program and by hand, with downbeats (Driedger, Schreiber, de Haas and Müller, ISMIR 2019) | Not hosted: "YouTube links to all 101 music recordings" (own page); the set licenses none of that audio | "The TapCorrect dataset is published under a Creative Commons Attribution-ShareAlike 4.0 International" (own page, `https://github.com/chordify/tapcorrect`): commercial use allowed, adaptations under the same terms; the program's code is LGPL 3, not used here |
| **JAAH**: Jazz Audio-Aligned Harmony, 113 tracks from two Smithsonian jazz anthologies (Eremenko, Demirel, Bozkurt and Serra, ISMIR 2018, UPF MTG) | Not in the repository (annotations and chroma features only); the tracks come from two commercial anthologies (search text), which the set does not license | `https://github.com/MTG/JAAH`: no licence file or statement on the page (own page); the Zenodo record v0.1 is said to list "CC-BY" (search text; zenodo.org not resolved). Beats and downbeats corrected and added for Beat This! by Vogl and Foscarin (annotation README) |
| **Filosax**: 48 multitrack jazz recordings of about 6 min, up to five saxophonists, stems including the original Aebersold backing track (Foster and Dixon, Queen Mary University of London, ISMIR 2021) | Under an access agreement that mirdata quotes: "Filosax may be used only for non-commercial research purposes", and it "may not be sold, leased, published or distributed to any third party without written permission". The Aebersold backing tracks are commercial play-alongs (mirdata links their sales pages), not licensed by the set | Foster and Dixon (bar starts and chord changes), partly corrected by Foscarin (annotation README); the one agreement covers the whole set (mirdata): non-commercial research only |
| **ASAP**: Aligned Scores and Performances, classical piano with beat, downbeat and time-signature annotations (Foscarin et al., ISMIR 2020) | Not distributed there: "The audio files are not distributed in this repository" (own page); taken from MAESTRO v2.0.0 by Google Magenta, which mirdata gives as CC BY-NC-SA 4.0 | Foscarin, `https://github.com/fosfrancesco/asap-dataset`: "made available under a Creative Commons Attribution Non-Commercial Share-Alike 4.0 (CC BY-NC-SA 4.0) license" (README, and `LICENSE.md` read raw): non-commercial |
| **Groove MIDI**: 1,150 MIDI files, 13.6 hours of drumming on an electronic kit, with audio synthesised from the playing (Gillick et al., Google Magenta, ICML 2019) | Google Magenta; synthesised audio, not recorded music (mirdata). mirdata: CC BY 4.0 (magenta.tensorflow.org not tried) | From Magenta's data (the annotation README names its page); terms as for the audio, CC BY 4.0 per mirdata |
| **GuitarSet**: 360 excerpts of about 30 s of acoustic guitar, 16 annotations each (Xi, Bittner, Ye, Pauwels and Bello, NYU MARL, ISMIR 2018) | Recorded for the set (hexaphonic pickup and a Neumann U-87 microphone, mirdata), not released music. On Zenodo, record 3371780 (own page); the data's licence is unread (zenodo.org not resolved). The GitHub repository is MIT ("Copyright (c) 2018 Music and Audio Research Laboratory - NYU"); mirdata's "MIT License" matches it and is not a statement about the data | In the same Zenodo archive; terms unread, as for the audio |
| **Candombe**: 35 studio recordings, over 2 hours, of candombe drumming in groups of three to five drums, beats and downbeats by an expert (Nunes, Rocamora, Jure and Biscainho, ISMIR 2015) | Recorded in studio for musicological research (mirdata); Zenodo record 6533068; mirdata: CC BY 4.0 (zenodo.org not resolved) | In the same record, same terms (mirdata) |

Not in `final0`'s training: **GTZAN**, the test set (Tzanetakis and Cook; 1,000 excerpts of 30 s, 10 genres). mirdata says
its audio is "no longer available for download" and that it "couldn't find the license information"; beat annotations
in `superbock/ISMIR2019`, folder `gtzan/`.

*Reading the table.* The audio is commercial music that its set does not itself license for Ballroom, Hainsworth, the
Beatles, JAAH and Filosax's backing tracks; for Harmonix and TapCorrect it is YouTube recordings whose rights are the
uploaders' and rights-holders'; for SIMAC, SMC and HJDB no source read says what the audio is. Terms stated as
non-commercial: ASAP (CC BY-NC-SA 4.0, on its own page; its audio source MAESTRO is CC BY-NC-SA 4.0 per mirdata), RWC
(CC BY-NC 4.0 on the re-release's annotations; the original was for research purposes under a pledge) and Filosax
(non-commercial research only); second-hand only, from mirdata, for SIMAC, Hainsworth and Ballroom (CC BY-NC-SA 4.0).
Terms that allow commercial use, stated by the distributor: Harmonix (MIT) and TapCorrect (CC BY-SA 4.0); second-hand,
from mirdata, for Groove MIDI and Candombe (CC BY 4.0). No licence stated on the page read: the SIMAC, SMC, HJDB,
Hainsworth, Beatles and Ballroom annotations, and JAAH's repository. Not read: the data licences of GuitarSet,
Candombe, Groove MIDI and JAAH at their own hosts.

*What the authors say, and the trainers.* Only the README's "License" section (quoted above): the code and the
published weights are MIT, and "some of the training files are fully copyrighted or under limited Creative Commons
licenses, and it is up to the user to assess whether this may impact their use case." Nothing in the README, the
annotations README or the training code that I read says more about rights in the training audio, or states that the
data's licences were checked. The trainer is the Institute of Computational Perception, JKU Linz (the `LICENSE`'s
copyright holder). No source read says it holds rights in any of the training audio, and the README's own sentence
says some of it is copyrighted by others. Two of the paper's authors made or corrected beat annotations: Foscarin
(ASAP, and corrections to RWC, Harmonix, JAAH and Filosax) and Widmer (Ballroom, with Krebs and Böck; the annotation
README also credits Böck with RWC corrections and Vogl with JAAH's). That is authorship of annotations, not ownership of
the recordings.

*What could not be read.* These hosts did not resolve from this session ("getaddrinfo ENOTFOUND"): arxiv.org and
ar5iv.labs.arxiv.org (the paper, arXiv 2407.21658), zenodo.org (the spectrogram record and the Zenodo pages of
GuitarSet, Candombe and JAAH), huggingface.co, ismir2024program.ismir.net, research.jku.at and themoonlight.io. After
those failed no further host outside GitHub was tried, so isophonics.net, staff.aist.go.jp, magenta.tensorflow.org,
dave-foster.github.io, mtg.upf.edu, mtg.github.io, semanticaudio.org and mirdata.readthedocs.io are unread. The paper
is therefore known only from excerpts of its text in web-search results (the data set list, the 4,556, the 15 percent,
GTZAN as the test set, the second-hand claims marked "search text"). The fetch tool returns a summary with quotations
of at most 125 characters; the quotations above are from it, and, unlike the `LICENSE` and README quotations earlier
in this section, were not saved, counted or hashed. The GitHub tool here covers only this repository. Nothing was
downloaded and no dataset or code was run.

These are the facts the allowlist's D15 asks to be recorded and shown; under it the weights ship (above).

**Replacement path** (D15 asks for one per model): without the beat model, Deckie's own code in `DeckieCore` still
gives a tempo and a bar grid, the lab's model-free way (the grid fit over onsets with the tempo multipliers, the
phrase lattice from novelty), at lower confidence and with `grid.source` saying so; the main session is measuring
that path against the shipped grid on the 373 tracks (Oct 29, 2026) and its result settles whether the path is the
fallback or, as the owner asked, whether a model is needed for beats at all.

**Development-time tools (never shipped).** The export script and the fixture scripts (`make_beat_fixtures.py`,
`make_onnx_fixture.py`) run on PyTorch and its companions, pinned by version in `core/Tools/export-requirements.txt`
and installed only on a developer's machine and in CI's export step (licences from each package's own metadata;
none of this code reaches a Deckie program, and nothing in `core/` imports it):

| Package | Version | Licence |
|---|---|---|
| `torch` | 2.15.0+cpu, PyTorch's CPU-only build from `https://download.pytorch.org/whl/cpu` | Apache 2.0, BSD 2- and 3-clause, BSL 1.0, ISC, MIT, zlib (its parts) |
| `torchaudio` | 2.11.1+cpu, same index | BSD |
| `beat_this` | 1.1.0 | MIT |
| `einops` | 0.8.2 | MIT |
| `rotary-embedding-torch` | 0.9.1 | MIT |
| `soxr` | 1.1.0 | LGPL 2.1 or later (python-soxr, around libsoxr): the package's own resampler, used only to make the reference numbers |
| `numpy` | 2.5.3 | BSD 3-clause and others |
| `onnx` | 1.23.2 | Apache 2.0 |
| `onnxruntime` (for Python) | 1.31.1 | MIT |

Only these direct dependencies are pinned, and by version only: what they pull in is not pinned, and no wheel is
pinned by hash yet. The exported model is pinned by its hash and checked numerically, which is what reaches Deckie.
torch 2.9 and later call the exporter used here (TorchScript-based, `dynamo=False`) "legacy"; their default one
needs the `onnxscript` package as well. If a later torch drops the legacy exporter, the export moves to the new one
and its model is checked the same way.

**How to update:** change the pins in `export-requirements.txt` (and the torch line in `core-linux.yml`, which
installs torch first); for another checkpoint, record its URL and SHA-256 in the export script and here; run the
export script, record the new model's SHA-256 in the script (`ONNX_SHA256`) and here; regenerate the reference
numbers with `make_beat_fixtures.py` and run `swift test`, which compares the Swift port with the package again;
re-quote the `LICENSE` and the README's licence section; publish the new file as above. CI exports again once
(the release's old file no longer matches the hash), since the export script and its requirements are its cache key.

**Replacement path** (D15): without YAMNet the vocal fields are absent, the mix windows treat every bar as
vocal-free and the record carries the flag `vocal_unknown` (status log entry 11); the place for a second model
(`VocalPatchModel`) is built and empty.

## 8. YAMNet, the vocal tagger's model (exported once, fetched by pinned hash; development-only Python tools)

YAMNet is Google's audio event tagger (tensorflow/models, `research/audioset/yamnet`, maintained by Manoj Plakal and
Dan Ellis): a MobileNet v1 network of 3.7 million weights that scores 521 classes of sound, singing, choir and
rapping among them, for each 0.96 s patch of audio, every 0.48 s, and gives a 1,024-value embedding (a vector
describing how the patch sounds) before its classifier. `DeckieInference`'s vocal tagger reads it as one vocal
probability per bar in the lab's shape and uses the mean embedding as the track's style vector (the research and the
choice: `docs/research/n-vocal-tagger.md`; the main session chose YAMNet on Oct 28, 2026 after ruling out Spleeter
and EfficientAT under the training-data rule).

- `core/Tools/fetch-vocal-models.sh` downloads the Keras weights, `yamnet.h5`, from Google's own storage (the URL
  the model's README gives) and the three source files that define the network and its features (`params.py`,
  `features.py`, `yamnet.py`) from tensorflow/models at a pinned commit, checks every file's SHA-256 (below) before
  using it, and runs `core/Tools/export_yamnet.py`, which builds the network with those files in TensorFlow, loads
  the weights, converts the network alone to ONNX with tf2onnx (log-mel patches in, scores and embeddings out),
  checks ONNX Runtime against TensorFlow and writes `core/.models/yamnet.onnx`, which `.gitignore` keeps out of the
  repository. The weights are not kept. The model file is published once and fetched by its hash (below).
- The front end (YAMNet's log-mel patches, from `features.py`) is rewritten in Swift in `DeckieCore`
  (`Sources/DeckieCore/Vocal/YAMNetFrontEnd.swift`), checked against `features.py` run in TensorFlow by
  `core/Tools/make_yamnet_fixtures.py`; no Python runs during analysis.

As with Beat This! (section 7), every machine fetches the pinned file instead of exporting it (the main session,
Oct 29, 2026); here it matters more, since the pinned TensorFlow has no wheel for every Python (none for the Mac's
Python 3.14). The exported graph is published as an asset of this repository's release `models-1`,
`https://github.com/idontlikecodemuch/deckie/releases/download/models-1/yamnet.onnx` (14,938,528 bytes, SHA-256
`96bb0dc54745dbbc95ef3f289830c94eec92a6914c4ab711a821bc8aa1c93cfd`), with `yamnet.onnx.sha256` beside it, and
`core/Tools/fetch-models.sh` moves it into `core/.models/` only once its SHA-256 is the one pinned in
`export_yamnet.py` (`ONNX_SHA256`); CI does the same when its cache misses. When the release or the file cannot be
had, or a file does not match, the script says which and falls back to `fetch-vocal-models.sh` above, which also
remains the way to make the next version, published as section 7 says.

The owner approved the download (vocal-model weights, and the one-time export tools) on Oct 28, 2026, and the
lead took responsibility for it.

| | |
|---|---|
| Weights | `https://storage.googleapis.com/audioset/yamnet.h5`, downloaded Oct 28, 2026: 15,296,092 bytes, SHA-256 `13c3308955bbfaef262f175ac9c40e47b134573a93984f009220dd7cc12a1744` (pinned in the fetch script and the export script, which refuse any other file); the server's own record of the file: last modified Nov 18, 2019, MD5 `8234225c045859752bd4a2e101f8cd1a` |
| Model code | tensorflow/models commit `a6e25e28dc8433dde6c1319186a41e6d81a03f2d` (Oct 28, 2026), `research/audioset/yamnet/`, fetched raw from `https://raw.githubusercontent.com/tensorflow/models/<commit>/research/audioset/yamnet/<file>`: `params.py` 1,847 bytes, SHA-256 `925bb1e62461016031f98aea09aeac28975dd516f5747513767de5d1b06b6145`; `features.py` 7,490 bytes, `e6cd53f81d072c7c43be4c7fff2b9dd0c5ccc7d64f2fbcfc85b44013d6d2ed5e`; `yamnet.py` 5,541 bytes, `7ef3df32b7ecb782490b5a04d7581a23cfcf701dbf476bc4d03deefe22cdb040`. Used to build the network for the export and to make the reference numbers; nothing of them is copied into Deckie |
| Exported model | `yamnet.onnx`, 14,938,528 bytes, SHA-256 `96bb0dc54745dbbc95ef3f289830c94eec92a6914c4ab711a821bc8aa1c93cfd` (also in the export script, the fetch script and `YAMNet.recordedExportSHA256`, which say whether a new export matches), ONNX opset 17; input `patches` (float32, n x 96 x 64), outputs `scores` (float32, n x 521, after the sigmoid) and `embeddings` (float32, n x 1024), n free. Every export here gave these same bytes: three under Python 3.13, one in a fresh Python 3.12 environment set up as CI sets it up |
| Export check | largest difference between ONNX Runtime 1.31.1 and TensorFlow 2.21.0: 2.6e-6 in a score and 1.6e-6 (relative) in an embedding, on random patches in batches of 1, 7 and 33 and on the patches of synthesised music; the network as built for the export against the source's own waveform model: identical |
| Class indices | read from `yamnet_class_map.csv` beside the code at the same commit (14,096 bytes, SHA-256 `cdf24d193e19...`), which is not copied: Deckie names the classes it uses in its own words (`YAMNetClass`), and the crate never carries the ontology's names |

**Licence:** Apache 2.0, on the allowlist, for the code and the weights. tensorflow/models' `LICENSE` at the pinned
commit (11,512 bytes, SHA-256 `5b17814bf0de8cf65069bc6d7cc38cff19fcaa864d243423ad3ef3db01b52385`) opens:

```text
Copyright 2022 Google LLC. All rights reserved.

All files in the following folders:
/community
/official
/orbit
/research
/tensorflow_models

Are licensed as follows:

                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/
```

and each of the three source files begins "Copyright 2019 The TensorFlow Authors All Rights Reserved. Licensed under
the Apache License, Version 2.0". The weights file is not in the repository: the model's README in that folder
(5,183 bytes, SHA-256 `e837352cc874...`) points to it ("YAMNet model weights ... in Keras saved weights in HDF5
format") and states no other terms for it, and the TensorFlow Hub and Kaggle listing of the same model gives Apache
2.0 (second-hand, from track N; kaggle.com could not be reached from this session). So the weights are taken as
Apache 2.0, published by the code's owner beside its Apache 2.0 code.

**Training data and trainer, and the attribution (the training-data rule).** The README: "YAMNet is a pretrained
deep net that predicts 521 audio event classes based on the AudioSet-YouTube corpus". Data set: **AudioSet**, by
Google: about two million 10-second excerpts of YouTube videos labelled with 527 sound classes (YAMNet drops six:
"the gendered versions (Male/Female) of Speech and Singing", "Battle cry and Funny music"). Its labels are published
under CC BY 4.0, which allows commercial use (second-hand, from track N: research.google.com could not be reached
from this session to quote it). AudioSet publishes no audio, only video IDs, times and labels; the audio is each
YouTube video's, under its uploader's copyright and YouTube's terms. Trainer: Google, which runs YouTube; Google is
not the owner of the uploaders' audio. The main session accepted AudioSet-trained weights under the rule on Oct 28,
2026 (YAMNet "trained on AudioSet alone", with AudioSet attributed). Attribution, for the app's acknowledgements:

```text
YAMNet audio event model by Google (tensorflow/models, research/audioset/yamnet), Apache License 2.0.
Trained on AudioSet by Google: J. F. Gemmeke, D. P. W. Ellis, D. Freedman, A. Jansen, W. Lawrence, R. C. Moore,
M. Plakal and M. Ritter, "Audio Set: An ontology and human-labeled dataset for audio events", ICASSP 2017;
https://research.google.com/audioset/ ; AudioSet labels licensed under CC BY 4.0.
```

**Development-time tools (never shipped).** The export and the fixture script run in a Python environment of their
own, pinned by version in `core/Tools/yamnet-export-requirements.txt`, installed only on a developer's machine and
in CI's export step (licences from each package's own metadata; none of this code reaches a Deckie program):

| Package | Version | Licence |
|---|---|---|
| `tensorflow-cpu` | 2.21.0 (TensorFlow's CPU-only build, 274 MB wheel) | Apache 2.0 |
| `tf-keras` | 2.21.0 (Keras 2, which YAMNet's code needs; installed without its dependencies, since it asks for the full `tensorflow` package) | Apache 2.0 |
| `tf2onnx` | 1.17.0 | Apache 2.0 |
| `onnx` | 1.23.2 | Apache 2.0 |
| `onnxruntime` (for Python) | 1.31.1 | MIT |
| `numpy` | 2.5.4 | BSD 3-clause and others |

They pull in, unpinned, among others protobuf 7.36.2 (BSD 3-clause), h5py 3.14.0 (BSD 3-clause) and keras 3.15.1
(Apache 2.0, unused by the export). Like section 7's, only the direct dependencies are pinned, by version; the model
that reaches Deckie is pinned by its hash and checked numerically.

**How to update:** for new weights or code, record the new URL or commit and the SHA-256 values in
`fetch-vocal-models.sh` (`WEIGHTS_*`, `SOURCE_COMMIT`, `SOURCE_SHA256`) and in `export_yamnet.py`, and here; check
the class indices `YAMNetClass` uses against the class list at the new commit; change the tool pins in
`yamnet-export-requirements.txt` (and the tf-keras line in `core-linux.yml` and in the fetch script's message); run
`fetch-vocal-models.sh --force --keep-source`, record the new model's SHA-256 in both scripts, in
`YAMNet.recordedExportSHA256` and here; regenerate the reference numbers with `make_yamnet_fixtures.py --source
core/.models/yamnet-source` and run `swift test`; re-quote the licence; publish the new file as section 7 says. CI
exports again once, since the scripts and the requirements are its cache key.

## 9. webview, the window around Desk's pages on Windows and Linux (vendored)

D32: Desk on Windows and Linux is web pages (`desk-web/`) in a window of its own, made by a small Swift program
(`desk-shell/`, `deckie-desk`). The window is the system's own web view, reached through the `webview` library
(github.com/webview/webview), a C and C++ library that puts WebView2 (Windows), WebKitGTK (Linux) and WKWebView
(macOS) behind one C interface, which Swift calls. It is one header, vendored unmodified at
`desk-shell/Sources/CDeskShell/vendor/webview/webview.h` with its `LICENSE` beside it, and compiled into the C++
target `CDeskShell` (`deskshell.cc`, with `WEBVIEW_STATIC`). Nothing is downloaded at build time. Fetched Nov 13,
2026, by the Desk window session.

| | |
|---|---|
| Version | tag `0.12.0`, commit `3ab4b5d722438fc8a13e6ca830c5e2372d19a01d` (the latest tag; `master` has moved since, to Oct 22, 2026) |
| Source | `https://codeload.github.com/webview/webview/tar.gz/refs/tags/0.12.0`, 165,487 bytes, SHA-256 `e2c8d0bed3fcd13e624074448b7d3b1d0b0d03546a15839f17ee0013f2cba1db` |
| Vendored file | `core/include/webview/webview.h` from that archive, 4,557 lines, SHA-256 `b1ff6e11431d031e5f7917e5301f4bcdf3910a2763a0720abfd291994eee7f7b` |
| Its licence file | `LICENSE`, SHA-256 `22c4c38a605ae5362bdbd795b4358f3599c7a7e58d4824c4ed55e3be192386e0` |

**Licence:** MIT, on the allowlist. Quoted from the vendored `LICENSE`:

```text
MIT License

Copyright (c) 2017 Serge Zaitsev
Copyright (c) 2022 Steffen André Langnes

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, ...
The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

It has no file chooser, no drag and drop and no installer; the shell adds the choosers and the Windows drop handler
itself (`deskshell.cc`, `Window.swift`). It sends nothing anywhere.

## 10. The system's web views, and Microsoft's WebView2 SDK header (vendored)

**The web views themselves are the platform's, not shipped by Deckie** ("use the platform first"):

- **Windows: the Microsoft Edge WebView2 Runtime**, part of Windows 11 and installed on most Windows 10 PCs. The
  shell loads it at run time with the `webview` library's own loader (`WEBVIEW_MSWEBVIEW2_BUILTIN_IMPL`), so no
  `WebView2Loader.dll` travels with Desk. The CI runner had version 156.0.4314.58 (Nov 13, 2026). A PC without it
  gets no window: since Nov 14, 2026 `deckie-desk` then says so in a message box, names Microsoft's own page for
  people who need the runtime (`https://developer.microsoft.com/microsoft-edge/webview2/consumer/`), opens it only
  if the DJ says yes, and points to `Make Crate File`, which does not need it. Nothing is downloaded by Deckie.
  Bundling Microsoft's bootstrapper is a question still open, for the owner. Its terms are Microsoft's for the
  runtime, which Deckie does not redistribute.
  What Microsoft says about which Windows has it (read Nov 14, 2026, "Distribute your app and the WebView2 Runtime",
  `https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution`, page dated Oct 2, 2026): "The
  Evergreen WebView2 Runtime will be included as part of the Windows 11 operating system", and "The vast majority
  of Windows 10 devices have the WebView2 Runtime installed already ... A small number of Windows 10 devices don't
  have the WebView2 Runtime installed." The same page gives the registry values that say whether it is installed
  (`pv` under `EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}`, for the PC and for the account), which
  the shell reads to say why a window could not be made; the window itself is made by the `webview` library's
  loader, which reads the neighbouring `ClientState` values, so the loader's answer is the test.
- **Linux: WebKitGTK 4.1 with GTK 3**, from the distribution (Ubuntu's `libwebkit2gtk-4.1-0`; CI installs
  `libwebkit2gtk-4.1-dev` from Ubuntu 24.04's archive, 2.52.6 with GTK 3.24.41 on Nov 13, 2026). LGPL 2.1, loaded
  from the system as separate libraries, which the allowlist allows; nothing of it is copied into Deckie. The apt
  packages are named, not pinned by hash: they are the build machine's system libraries, as the Swift image's are.
- **macOS: WKWebView**, part of the system. The Mac's own Desk is the SwiftUI app; the shell builds on the Mac only so
  the pages can be seen there.

**WebView2's SDK header** is needed to compile the Windows window: `WebView2.h` from Microsoft's NuGet package
`Microsoft.Web.WebView2`, vendored unmodified at `desk-shell/Sources/CDeskShell/vendor/WebView2/WebView2.h` with the
package's `LICENSE.txt` beside it. Only the header is used (it declares the interfaces and defines their ids); none of
the package's libraries or tools are.

| | |
|---|---|
| Version | 1.0.4191.47 (a recent release; any version since 1.0.1150.38 serves the `webview` library) |
| Source | `https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/1.0.4191.47/microsoft.web.webview2.1.0.4191.47.nupkg`, 9,259,926 bytes, SHA-256 `f492bbf547d0da329553b6727435b677579b1e9f91cc9e4a1ad029366d5f23d0` |
| Vendored file | `build/native/include/WebView2.h`, 2,939,599 bytes, SHA-256 `dff1e3181ec7ec203a34ef6efa966590e0ef0ba1a5c3fe3b69da6508c2f8a02e` |
| Its licence file | `LICENSE.txt`, SHA-256 `0af8f1b807512aae39c2ac1aa4d0cae65cabecb6fd554b8439a5162a0d6eca55` |

**Licence:** BSD 3-clause in substance, on the allowlist. Quoted from `LICENSE.txt`:

```text
Copyright (C) Microsoft Corporation. All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:
   * Redistributions of source code must retain the above copyright
notice, this list of conditions and the following disclaimer.
   * Redistributions in binary form must reproduce the above
copyright notice, this list of conditions and the following disclaimer
in the documentation and/or other materials provided with the
distribution.
   * The name of Microsoft Corporation, or the names of its contributors
may not be used to endorse or promote products derived from this
software without specific prior written permission.
```

So the Windows Desk's acknowledgements carry Microsoft's notice (the table above has the row).

**Not adopted: the Inter font.** The pages name Inter first, as the site does, but do not carry it: its licence (SIL
Open Font Licence 1.1) is not on the allowlist. Where Inter is not installed the system's own interface font shows
(Segoe UI, Cantarell, Ubuntu). Carrying it is the owner's call.

## 11. stb_image and stb_image_write, for covers (vendored)

Two single-file C libraries by Sean Barrett and contributors, from the `stb` collection: **stb_image** decodes
pictures, **stb_image_write** encodes them. Deckie uses them on Linux and Windows to make a song's cover (D36;
`docs/architecture/crate-format.md`, "Addition with D36"): a JPEG or PNG from a file's tag in, one small JPEG out.
On Apple's systems the system's image code does this and these two are compiled but not called. They are vendored:
copied unmodified into `core/Sources/CStbImage/include/`, compiled as the C target `CStbImage` by `deckie_cover.c`,
which switches on only what a cover needs (`STBI_ONLY_JPEG`, `STBI_ONLY_PNG`, no file access: `STBI_NO_STDIO`,
`STBI_WRITE_NO_STDIO`; no HDR) and holds Deckie's own scaling (area averaging in whole numbers, so every machine
gives the same bytes; stb's resizer, a third file with floating point, is not used). Nothing is downloaded at build
time.

| | stb_image | stb_image_write |
|---|---|---|
| Version | the header's first line says `stb_image - v2.32` | `stb_image_write - v1.18` |
| Source | `https://raw.githubusercontent.com/nothings/stb/master/stb_image.h`, downloaded Nov 14, 2026, when `master` was commit `9600522de53973336fa033a289858a4354cbb04c` (read with `git ls-remote`) | the same, `stb_image_write.h` |
| SHA-256 | `deb4f18c9ca21b751a1323019031c94c0bf5ca1d2929ef5913cc56f00aab6e91` | `a8e7f77f0ccfdc9bac09a71268b131931ff81aafca82c393aeb6aaba10d9e7ca` |
| Size | 277,883 bytes, 7,798 lines | 80,759 bytes, 1,924 lines |

The URL names a branch, which moves, so the hash is the pin, as for dr_mp3 and dr_flac (sections 4 and 5).

**Licence:** a choice of the MIT licence or public domain (the Unlicense), the same choice as the dr libraries'
with the alternatives in the other order; both are on the allowlist. Deckie takes them as public domain, and under
MIT where public domain is not recognised (which asks that the copyright notice travel with the software: it is
quoted here and in the zip's copy of this file). Quoted from the end of both headers, the same text in each:

```text
This software is available under 2 licenses -- choose whichever you prefer.
------------------------------------------------------------------------------
ALTERNATIVE A - MIT License
Copyright (c) 2017 Sean Barrett
Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
------------------------------------------------------------------------------
ALTERNATIVE B - Public Domain (www.unlicense.org)
This is free and unencumbered software released into the public domain.
Anyone is free to copy, modify, publish, use, compile, sell, or distribute this
software, either in source code form or as a compiled binary, for any purpose,
commercial or non-commercial, and by any means.
In jurisdictions that recognize copyright laws, the author or authors of this
software dedicate any and all copyright interest in the software to the public
domain. We make this dedication for the benefit of the public at large and to
the detriment of our heirs and successors. We intend this dedication to be an
overt act of relinquishment in perpetuity of all present and future rights to
this software under copyright law.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN
ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```

**What was weighed.** A picture inside a music file is data from anywhere, and stb_image is known to be less
hardened than the big decoders: its own header says it is for images a program trusts. What is done about that here:
only JPEG and PNG are compiled in; a picture's size in pixels is read first and anything over 8,192 a side or 32 MB
is refused before decoding; a picture that fails to decode gives no cover and nothing else. The alternatives:
**libjpeg-turbo with libpng and zlib** (BSD-style, IJG and zlib licences, on the allowlist) are the hardened
standard but are three libraries with build systems of their own on three platforms; **Wuffs** (Apache 2.0, one C
file, written to be safe on hostile input) decodes JPEG and PNG and would be the stronger decoder, with
stb_image_write kept for encoding. Wuffs is the upgrade to make if covers ever come from somewhere less trusted
than the DJ's own files; it was not vendored now because it is 1.5 MB of generated C to review and pin for a
picture 128 pixels across. **Stated, not hidden: this is a judgement, and the main session may prefer Wuffs now.**

**How to update:** download both headers again to the same paths, record the new version lines, hashes, the commit
and the date here, re-quote the licence, then `swift build` and `swift test`: `DeckieCoversTests` pins the bytes of
two thumbnails, so a change in either library's output shows at once (and is then a new pin, since covers already
written elsewhere keep their old bytes under the same name, which the format allows).
## 12. Networking for the lookup (D36): each system's own; nothing ships; Swift's networking on Linux and Windows not adopted

**Decided: way (2) below, the owner, Nov 14, 2026.** The lookup now works on Windows and Linux through each
system's own HTTP client, behind the interface it already had (`LookupTransport`), by a small C layer inside the
lookup's folder (`core/Sources/DeckieLookup/CLookupNet`, Deckie's own code, about 450 lines):

| | What | Where it comes from | Licence | Ships with Deckie |
|---|---|---|---|---|
| Windows | WinHTTP (`winhttp.dll`) | part of Windows; opened at run time from the system folder only | Windows' own | no |
| Linux | libsoup 3 (`libsoup-3.0.so.0`; 3.4.4 on Ubuntu 24.04), with GLib and GLib's networking (`glib-networking`, for HTTPS and proxy settings) | the system's packages; already on any PC that can show Desk's window, since WebKitGTK 4.1 needs them; opened at run time by name | LGPL 2.1 or later (a few of libsoup's files: LGPL 2 or later) | no |
| Mac | Foundation's URL loading | part of macOS | Apple's own | no |

- **Used, not shipped, not linked.** Nothing is linked against either library and no header of theirs is needed
  to build: the few functions are found by name at run time, as ONNX Runtime's are. Where the library cannot be
  opened the lookup says it is not on this computer. The LGPL's terms for a program that uses a library the user's
  own system supplies ask nothing of Deckie's code; this is the same standing as WebKitGTK itself (section 10).
  **The owner's yes of Nov 14, 2026 covers this line.** The allowlist below is unchanged: it lists what ships.
- **The same behaviour on all three:** HTTPS checked against the system's certificates, the computer's proxy
  settings followed, no cookies, no cache, no credentials, a 20-second wait, the two headers the lookup gives and
  no others of ours, one request a second.
- **In the workflows** `core-linux` installs `libsoup-3.0-0`, `glib-networking`, `python3` and `openssl` from
  Ubuntu's archive for the transport's tests, which ask a small server on the runner itself
  (`core/Tools/lookup_test_server.py`, Python's standard library) and never the real service; `core-linux`,
  `core-windows` and `desk-window` set `DECKIE_LOOKUP_OFF`, which turns the lookup's way out off. `pc-package`
  leaves it on, so its check can see the lookup available in the zip, and then presses "Not now": nothing is sent.
- **Ported on Dec 15, 2026** from the earlier repository, where it passed its checks on Nov 14, 2026. Not yet tried
  against the real service from a real PC.

What follows is the record of Nov 14 from before the decision, kept because it says why Swift's own networking was
not taken.


"Look up songs via MusicBrainz" (D36) is the first thing in Deckie that uses the network, all of it in
`core/Sources/DeckieLookup`. **No dependency was added.** What it uses, checked Nov 14, 2026:

- **On the Mac:** Foundation's URL loading (`URLSession`), part of macOS itself, as the Mac's window already uses the
  system's other frameworks. Nothing ships for it.
- **On Linux and Windows: not built.** Swift's Foundation keeps URL loading in a separate library,
  FoundationNetworking (swift-corelibs-foundation, Apache 2.0 with the Runtime Library Exception, like the rest of
  the toolchain), and that library is a layer over **libcurl**, whose licence (the "curl license", MIT-style) is not
  on the allowlist below; the note on D3 of Oct 28 left it off on purpose. `DeckieLookup` therefore does not import
  FoundationNetworking, and on those systems the lookup says, in plain words, that it is not on this computer yet.
  What adopting it would mean, from a report-only step in each CI workflow (`What FoundationNetworking would need`):
  - **Linux** (the `swift:6.4.1-noble` image, run 43571502342): `/usr/lib/swift/linux/libFoundationNetworking.so`
    links the system's `libcurl.so.4` (Ubuntu's `libcurl4t64` 8.5.0-2ubuntu10.16), and through it, at run time:
    OpenSSL 3 (`libssl`, `libcrypto`; Apache 2.0), nghttp2 (MIT), libpsl (MIT), brotli (MIT), zstd (BSD), zlib,
    MIT Kerberos (`libgssapi_krb5`, `libkrb5`, …; MIT), libidn2 and libunistring (LGPL 3 or GPL 2), librtmp (LGPL
    2.1) with GnuTLS (LGPL 2.1), Nettle, Hogweed and GMP (LGPL 3 or GPL 2), libssh (LGPL 2.1), OpenLDAP (`libldap`,
    `liblber`; the OpenLDAP Public License, not on the allowlist) with Cyrus SASL (BSD-style), p11-kit (BSD),
    libtasn1 (LGPL 2.1), libffi (MIT). A shipped Linux build would carry or require all of that, on the user's
    system or in the package. At build time it needs nothing more than the toolchain image already has.
  - **Windows** (the Swift 6.4.1 toolchain on GitHub's runner, run 43571502369): `FoundationNetworking.dll`
    (1,477,120 bytes) imports no curl library: curl is built into it, with Windows' own TLS (the file names
    Schannel, and imports `CRYPT32`, `bcrypt`, `WS2_32` and `Normaliz`, all part of Windows), beside Swift's own
    runtime DLLs and the Visual C++ runtime the zip already carries (section 3). Shipping it ships curl's code. At
    build time it needs nothing the toolchain does not already install.
- **The ways open, for the owner:** (1) accept the curl licence onto the allowlist (it is permissive: "Permission to
  use, copy, modify, and distribute this software for any purpose with or without fee is hereby granted, provided
  that the above copyright notice and this permission notice appear in all copies"), and on Linux decide about the
  system libraries curl brings, the OpenLDAP licence among them; (2) use each system's own HTTP client, as the Mac
  does: WinHTTP on Windows (part of Windows, nothing to ship), and on Linux libsoup (LGPL 2.1, dynamically linked,
  already on any machine with WebKitGTK, which Desk's window needs there anyway), each a second small transport in
  `DeckieLookup` behind the same interface; (3) leave the lookup Mac-only for now.
## 13. Deckie's key reader: a model Deckie trained itself (a release asset, fetched by pinned hash)

From engine 0.7.0 the record's key is read by a small convolutional model of Deckie's own (`LearnedKey`,
`core/Sources/DeckieCore/Key/LearnedKey.swift`; research X4, `docs/research/x4-key-complete.md`). It is the first
model Deckie trained, so D15's record is written from the other side: there is no publisher's licence to quote, and
what is recorded is where every training recording came from and under what terms. Checked Nov 14, 2026.

**Status: shipped as a release asset, by the owner's decision of Nov 14, 2026** to publish it. Like the
two other models, the file is an asset of this repository's release `models-1`, fetched by its pinned SHA-256
(`core/Tools/fetch-key-model.sh`); no trained numbers are in the git tree. Its name carries its version, so a
retrained model is a new file and a new pin, never the same name with other bytes. The model is optional by design:
where the file is absent, or is not the pinned file byte for byte, the engine reads keys with the untrained
three-answer reader and says so. **The two files below went onto the release on Nov 21, 2026**, each with its
`.sha256` file, and `fetch-key-model.sh --require` fetched both back as the pinned files. A build that cannot
reach them fetches nothing and falls back, and `fetch-key-model.sh` says so in one line. `pc-package.yml` has a
`KEY_MODEL` setting at the top: `optional` makes the zip without them, `required` makes a run fail without them.
It is `required` since Nov 21, 2026, after a package run showed the model in the zip and the engine saying
"key reader: learned".

| | |
|---|---|
| The file | `deckie-key-2b4fe8fa.f16`: 235,598 numbers as 16-bit floats, 471,196 bytes; `https://github.com/idontlikecodemuch/deckie/releases/download/models-1/deckie-key-2b4fe8fa.f16`. Looked for at `DECKIE_KEY_MODEL`, in `models/` beside a shipped program, then in `core/.models/` (`KeyModel`). It runs in plain Swift: no model runtime |
| Name and hash | `deckie-key-2b4fe8fa`; SHA-256 `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d`, pinned in `LearnedKey.Model`; a file with any other hash is not used |
| Where builds get it | `core/Tools/fetch-key-model.sh`, run by `core-linux.yml`, `core-windows.yml`, `desk-window.yml` and `pc-package.yml` after the other models; the PC package copies it to `app/models/` and its credit list to `app/licences/`, both or neither, and names the list in `ACKNOWLEDGEMENTS.txt` (`core/Tools/windows/package.sh`); the Mac desk takes both from `Vendor/models/` (`fetch-key-model.sh --into desk-app/Vendor/models`), puts the model in its bundle's `models/` and the list in its `licences/` (`desk-app/project.yml`) and points the engine at the file (`DeskApp.swift`, `Bundled`); the Mac test window and `deckie-make` in a checkout find it in `core/.models/` |
| Which reader ran | the Desk engine's log line `key reader: learned, deckie-key-2b4fe8fa, <path>` or `key reader: untrained (<why>)` (in the window's check log), the Mac desk's `--check-engine`, and `deckie-make`'s run log (`key model: present (deckie-key-2b4fe8fa)`, `missing` or `not the pinned file`) |
| In a record | `engine.models` names the model (`deckie-key-2b4fe8fa`), and `key.source` is `learned-key`; so a crate file says which reader, and which version of it, gave each key |
| Made by | `mixer/keytrial/kt_x4.py` (`cnn mix`, then `export mix`), Nov 14, 2026, on one computer's CPU in 47 minutes; the script, its settings and its random seeds are in the repository, the training audio is not |
| What it holds | weights of small filters over a picture of the pitch content of sound. No audio, no picture of any recording and no list of labels is in it |
| Training recordings | 3,129, listed one a line with each one's title, its page at the source and its licence in `deckie-key-2b4fe8fa-credits.tsv` (710,133 bytes, SHA-256 `8769b179fc1c09ba39ba9d84fdb03d57f67359be32cbb30771797e43d14c87f5`, pinned in `fetch-key-model.sh`), a second asset of the release, written by `kt_x4.py record mix`. It ships beside the model and is the credit CC BY asks for; the acknowledgements point to it. It is not in the git tree |
| Replacement path | the untrained three-answer reader (`ThreeAnswerKey`), which needs no trained numbers and is what runs without the file. A recording's owner who objects is answered by retraining without that recording, or by this path |

**The recordings and their terms.** Only recordings whose own licence allows commercial use and adaptation were
used: CC BY (any version), CC0, or a public-domain mark. Recordings under non-commercial, no-derivatives or
share-alike licences, and those marked "Public Domain / Sound Recording Common Law Protection", were left out before
anything was fetched (research X3, section 1, gives the reasons).

| Source | Recordings | Each recording's own licence | The key it was taught with |
|---|---:|---|---|
| Freesound Loop Dataset (Zenodo record 3967852) | 710 loops | CC0 1.0: 379; CC BY 3.0: 331 (from the set's `metadata.json`) | a person's: the set's annotations (record licence CC BY 4.0), used only where the annotators agree |
| Free Music Archive songs labelled by FMAK (Zenodo record 10719860; audio licence from the archive's `tracks.csv`) | 371 songs | CC BY, versions 2.0 to 4.0: 345; CC0 or public-domain mark: 26 | a person's: FMAK's labels (record licence CC BY 4.0) |
| Open Well-Tempered Clavier, Book 1 | 48 recordings | CC0 1.0 | the key in each piece's title |
| Free Music Archive, 30-second clips (`fma_large.zip` of the archive's research data set) | 2,000 clips | CC BY, versions 1.0 to 4.0: 1,717; CC0 or public-domain mark: 283 | none of anyone's: the key Deckie's untrained three-answer reader named, used only where that reader was sure |

**Attribution.** CC BY asks that the author be credited, the licence named and changes indicated. The credit list
gives, for every recording, its title, its page at the source (which names its author) and its licence with the
licence's page. It ships beside the model (the PC package's `licences/` folder, the Mac desk's bundle) and the
acknowledgements row names it; it is not pasted into the product's screens. The recordings were not changed and
are not redistributed; they were read to fit the model's numbers.

**Not settled, written down so nobody has to find it again** (research X3, "For the attorney", has the detail):

- Whether a list of pages is credit enough for the CC BY 3.0 recordings, or the authors' names must be printed in
  the app. The names are on the listed pages and can be added to the list in a day.
- FMAK's record says CC BY 4.0 and also "The dataset is meant for research purposes". The labels of 371 songs come
  from it. Without them the model would be retrained on the other 2,758 recordings.
- The 71 Free Music Archive recordings marked "Public Domain" or "Public Domain Mark 1.0" rest on their uploaders'
  statements.

**Nothing trained on the GiantSteps sets ships or is prepared to.** They are used only to score the reader
(research X4).

**To publish a retrained model**: train and export it (`kt_x4.py cnn`, `export`), which names the file by the
first eight digits of its hash; write its credit list (`record`); upload both to the release `models-1`; change
`pinnedName`, `pinnedByteCount`, `pinnedSHA256`, `pinnedMinorLean`, `pinnedTemperature` in
`LearnedKey.Model`, `fileName`, and `CREDITS_SHA256` in `fetch-key-model.sh`; change
the row in `core/dependencies.json` and this section. The old file stays on the release.

## 14. Chromaprint's method, ported for the lookup by sound (prepared; not yet used by Desk)

"Look up songs by sound" (the note on D30) needs a fingerprint in the form AcoustID reads: Chromaprint's algorithm 2.
Research letters B and AA planned to ship Chromaprint itself, which as a whole is LGPL 2.1, as a separate library or
its `fpcalc` program beside Desk. Instead `core/Sources/DeckieChroma` is a Swift port of the parts of Chromaprint
that are under its MIT licence, so nothing LGPL is in Deckie and nothing extra ships. Checked Nov 14, 2026; research
AA4 (`docs/research/aa4-lookup-by-sound.md`) has the measurements.

| | |
|---|---|
| Source | `https://github.com/acoustid/chromaprint`, release v1.6.2, commit `3b38c100022bdfb49be7797c4828a476f1621d55` (the tag `v1.6.2` points at it, read from the repository's refs) |
| Licence of the project | its `LICENSE.md`: "Chromaprint's own source code is licensed under the MIT license, but we include some parts of the FFmpeg library, which is licensed under the LGPL 2.1 license. As a whole, Chromaprint should be therefore considered to be licensed under the LGPL 2.1 license." |
| What was ported (each file's header: "Distributed under the MIT license") | `src/fingerprinter_configuration.cpp` (frame size and step, the chroma filter's weights, the table `kClassifiersTest2`), `src/fingerprinter.cpp` (28 Hz to 3,520 Hz), `src/fft.cpp` and `src/fft_lib_kissfft.cpp` (the windowed power spectrum), `src/audio/audio_slicer.h`, `src/chroma.cpp`, `src/chroma_filter.cpp`, `src/chroma_normalizer.h`, `src/utils.h`, `src/fingerprint_calculator.cpp`, `src/classifier.h`, `src/filter.h`, `src/filter_utils.h`, `src/quantizer.h`, `src/utils/rolling_integral_image.h`, `src/fingerprint_compressor.cpp`, `src/fingerprint_decompressor.cpp`, `src/utils/pack_int3_array.h`, `src/utils/pack_int5_array.h`, `src/utils/base64.h` |
| Read for numbers only, nothing ported | `src/cmd/fpcalc.cpp` (the 120-second default; it has no header of its own and falls under the project's MIT notice) and `src/audio/ffmpeg_audio_processor_swresample.h` (MIT: the settings fpcalc gives FFmpeg's resampler, 16 taps, cutoff 0.8) |
| Not used, not read | `src/avresample/` (FFmpeg's resampler, LGPL 2.1), FFmpeg's FFT (which `fft_lib_avfft.cpp` and `fft_lib_avtx.cpp` call), kissfft (`src/3rdparty`, BSD), FFTW. DeckieChroma's resampler is Deckie's own (`Resampler.swift`, a Kaiser-windowed sinc), its Fourier transform DeckieCore's |
| Notice | Chromaprint's MIT notice, "Copyright (C) 2010-2016 Lukas Lalinsky", kept in `core/Sources/DeckieChroma/LICENSE-chromaprint`, which also lists the files above |

**Status: prepared, not shipped.** No window of Desk calls it yet, so the acknowledgements table above has no row
for it. When Desk does, the row to add to `core/dependencies.json` is: name "Chromaprint (ported to Swift: the
sound fingerprint for the lookup by sound)"; version "1.6.2 (algorithm 2)"; licence "MIT (Chromaprint's own code;
none of its LGPL parts are used)".

**Not a dependency: `fpcalc`.** The official macOS build of `fpcalc` 1.6.2
(`chromaprint-fpcalc-1.6.2-macos-arm64.tar.gz` from the release page, SHA-256
`f3bc56cb42d89a01237bb3f3629329e4ec75f7c1b0217acf6e9bf952ac47979b`) was used on one Mac to check the port. It is
not committed, not shipped and not needed by the tests, which keep what it printed for four generated sounds as
numbers (`core/Tests/DeckieChromaTests/FpcalcPrints.swift`).

## 15. miniaudio, sound in for listening inside Desk (vendored)

miniaudio is a single C header file by David Reid, the author of dr_mp3 and dr_flac (sections 4 and 5), that plays
and captures sound through each system's own interface. Deckie uses only its capture: the booth inside Desk (research
`booth-in-desk`, step 1, Nov 20, 2026) lists the computer's inputs, opens one in shared mode at its own rate and
channel count, and hands its samples to the shared listener. The owner approved adding one small open-licence
sound-capture library for this (Nov 20, 2026). It is vendored: copied into the repository unmodified at
`core/Sources/CMiniaudio/vendor/miniaudio.h` with the repository's `LICENSE` beside it, compiled as the C target
`CMiniaudio` by `deckie_capture.c`, which switches on the implementation with only four system interfaces (WASAPI,
Core Audio, PulseAudio, ALSA; `MA_ENABLE_ONLY_SPECIFIC_BACKENDS`) and leaves out everything else it can (decoding,
encoding, generation, its engine, node graph and resource manager), and used by `core/Sources/DeckieCapture`.
Nothing is downloaded at build time.

| | |
|---|---|
| Version | the header's first lines say `miniaudio - v0.11.26 - 2026-10-31`: the tagged release `0.11.26` |
| Source | `https://raw.githubusercontent.com/mackron/miniaudio/0.11.26/miniaudio.h` and `.../0.11.26/LICENSE`, downloaded Nov 20, 2026; the tag points at commit `877ea4a7c2601c7b0f2a44e83dfac42e6470fea6` (read with `git ls-remote`), committed Oct 31, 2026 |
| SHA-256 | `miniaudio.h` `6b376c7fbb1352ba1e0e432ab66069b335ea9405e45cb6c30b97ef0f3c9c3e0e`; `LICENSE` `457f1b500e0adf6bc059edddfa78a2f62012e7c3bb43476c20e0bd23b25ba0eb` |
| Size | 4,161,918 bytes, 96,949 lines (of which `deckie_capture.c` compiles the capture path and the four interfaces) |

**Licence:** the same choice as dr_mp3's and dr_flac's: public domain (the Unlicense) or MIT No Attribution
(MIT-0), "Copyright 2025 David Reid" under the second. Deckie takes it as public domain, and under MIT-0 where public
domain is not recognised; both are on the allowlist. The file says so in its first line ("Choice of public domain or
MIT-0. See license statements at the end of this file") and the `LICENSE` file beside it holds the two texts,
which are the same words as dr_mp3's quoted in section 4. It travels in the Windows zip as
`licences/miniaudio-LICENSE.txt`.

**What each system needs, every line of it in `core/Package.swift`'s `CMiniaudio` target:** on the Mac, the
frameworks CoreFoundation, CoreAudio and AudioToolbox are linked and `MA_NO_RUNTIME_LINKING` is set (so nothing is
opened by name at run time, which Apple's notarisation wants); on Linux, `dl`, `pthread` and `m` are linked and
PulseAudio and ALSA are opened at run time (no development package is needed to build, and a computer without one
uses the other); on Windows, `ole32` is linked (miniaudio also loads it, and `avrt`, itself). No new package is
installed on any build machine.

**What could not be asked of the system.** No voice processing is asked for anywhere. On Windows miniaudio 0.11.26
opens a shared stream of the category "Other" (not "Communications", so Windows' call processing is off) but has no
setting for the RAW stream option, so a driver's own "audio enhancements" stay as the person set them; asking for
RAW would mean changing the vendored file, which is not done. On the Mac the HAL unit it opens has no voice
processing. On Linux nothing is added unless the person made an echo-cancelling source their default.

**How to update:** download the header and `LICENSE` again from the new tag to the same paths, record the version,
commit, hashes, size and date here and in `core/dependencies.json` (then `python3 -I
core/Tools/render_dependencies_table.py`), check the licence is unchanged, then `swift build` and `swift test`
(`DeckieCaptureTests` plays generated songs through the capture path and the listener).

## Checked and rejected

**ffmpeg's libraries from Ubuntu 24.04**, checked Oct 28, 2026 as the Linux decoder track M section 3.1 names:
`libavformat-dev`, `libavcodec-dev`, `libswresample-dev`, `libavutil-dev` and the runtime libraries they require
(`libavformat60`, `libavcodec60`, `libswresample4`, `libavutil58`), all version `7:6.1.1-3ubuntu5` (ffmpeg 6.1.1)
from the archive's `universe` section. **Rejected: these builds are GPL**, which the allowlist forbids even
dynamically linked. ffmpeg's own code is mostly LGPL, but Debian and Ubuntu build it with its GPL parts switched on
(`--enable-gpl`, with GPL libraries such as x264 linked in). Quoted from `/usr/share/doc/libavcodec60/copyright`
(SHA-256 `2be0250f940dc713...`; the eight packages carry the identical file):

```text
For building the default Debian packages some of the GPL licensed files are used,
so the resulting binaries are licensed under GPL v2+.
```

The installed `libavcodec.so.60` bears it out: it links libx264, libx265 and libxvidcore, whose own copyright
files each say `License: GPL-2+`. So no Deckie code links ffmpeg, and CI installs none of it. An ffmpeg built
with the LGPL configuration would be a separate decision, recorded here first.

**The ffmpeg command-line program** (Ubuntu package `ffmpeg`, the same GPL build, `7:6.1.1-3ubuntu5`) is used only
as a development tool, on a developer's machine, to make the test files that are not WAV (`tone.mp3`,
`tone48k.mp3`, `tone_mono.mp3`, `tone.m4a`, `tone.aiff`, `tone_sowt.aifc`, `tone.flac`, `tone24.flac` and
`tone.oga`) from Deckie's own generated signal (`core/Tools/make_audio_fixtures.py`). It is not installed in CI,
and nothing in the package links it or calls it; the files it writes are test data.

## Licence allowlist (track M section 3.4, confirmed as the single list by the main session, Oct 28, 2026)

MPL 2.0, CC BY 4.0 and the training-data rule were added by the main session's decisions of Oct 28, 2026.

- **Ship:** MIT, BSD 2-clause and 3-clause, Apache 2.0, ISC, zlib, public domain, CC0, and MPL 2.0 (unmodified,
  with notices): any change Deckie ever makes to an MPL file is published, and an equivalent under a licence above
  is preferred where one exists (section 6).
- **Ship for model weights and data only, never code:** CC BY 4.0, with the attribution shown in the app's
  acknowledgements and in this file, and nothing added that stops the files' extraction.
- **Ship:** the Unicode License V3 (ICU, inside Swift's Foundation), with its notice: accepted by the owner, Nov 13,
  2026 (section 3).
- **Ship as named files only, never as a licence for other code:** Microsoft's Visual C++ runtime, the four files
  section 3 names, unmodified, under Microsoft's Distributable Code terms, with its notice: the owner, Nov 13, 2026.
- **Ship only dynamically linked** (kept as a separate library file, not built into Deckie's program), with each
  case named in this file: LGPL 2.1 and LGPL 3.
- **Never:** GPL, AGPL, CC BY-NC (non-commercial), research-only.
- **Model weights and their training data** (D15, the owner's decision of Oct 29, 2026 on P19, replacing the Oct
  28 wording): weights ship under the licence their publisher grants. A model is refused only when the publisher's
  own terms restrict the use (madmom, Essentia, umxl) or when an owner of its training data has objected. For
  every model, this file records the training sets and their terms as disclosure, and the app's acknowledgements
  show them, together with a named replacement path (what Deckie does without the model). The owner accepted this
  assessment and asked for the point to be made clear in the terms of service (Oct 29, 2026); the attorney reviews
  the line. The reason for the change: the Oct 28 wording refused sets that say "non-commercial" while accepting
  all-rights-reserved recordings that grant nothing at all, which is most sets, YAMNet's clips and whatever Apple
  trained its own framework on, and no permissively licensed beat tracker with clean training terms exists.
- The CI check of this list is not built yet.

## How to update: on the quarterly update day, or within a week of a security advisory (track M)

1. Choose the new version and read its changelog (the publisher's list of what changed).
2. Re-record every hash here. Swift image: the `docker-content-digest` header Docker Hub returns for
   `registry-1.docker.io/v2/library/swift/manifests/<tag>`, confirmed by hashing the fetched index, then its amd64
   manifest and layers; the index digest also goes into `core-linux.yml`. Windows: the tag in `core-windows.yml` and
   the installer's hash. Actions: the tag and, once possible, the commit hash. ONNX Runtime, Beat This! and YAMNet:
   sections 6 to 8 say what to record.
3. Re-quote the licence file and check it is still on the allowlist.
4. Rerun the parity tests on both CI workflows, and ask the main session to rerun the 373-track benchmark on the Mac.
5. Update the "last checked" date above. Any new direct dependency gets a written reason here.
6. Update the entry in `core/dependencies.json` (a new shipped dependency gets one of its own) and run
   `python3 core/Tools/render_dependencies_table.py` to regenerate the table at the top; `DependenciesTests`
   fails until the two agree.

## Key profiles and the HPCP: numbers from the literature

The engine's key method (`HPCPKey`, `core/Sources/DeckieCore/Key/`; research R, `docs/research/r-key-parity.md`, row
3f) is Deckie's own code on numbers published in research papers: three key profiles (twelve weights per mode, how
much of each note a key tends to have) and the parameters of the harmonic pitch-class profile (HPCP) it builds from
the audio. No file, code or data set of anyone else's is used or shipped; the numbers sit in the Swift beside their
citation (`HPCPKeyProfiles.swift`, `HPCPKey.swift`). Essentia's `key.cpp` (AGPL), from which `mixer/key_light.py`
transcribed its profiles, was not read: the numbers were checked against the papers instead (Oct 29, 2026), and where
the two disagree the paper's is used.

| | |
|---|---|
| edma | Faraldo, Gómez, Jordà and Herrera, "Key estimation in electronic dance music", ECIR 2016 (Springer LNCS 9626, pp. 335-347, doi 10.1007/978-3-319-30671-1_25): the median of the averaged chromagrams of 925 EDM tracks. The paper draws the profiles (figure 3, scaled to sum to 1) but prints no numbers; they are printed above the bars of figure 6.5 (p. 150) of Faraldo's thesis (below), two decimals, tonic 1.00. All 24 equal `key_light.py`'s but one: major, minor sixth, **0.32** in the thesis, 0.31 in key.cpp (the point the thesis plots there reads 0.3159). The engine uses 0.32 |
| braw | Faraldo, Jordà and Herrera, "A multi-profile method for key estimation in EDM", AES International Conference on Semantic Audio 2017 (paper P2-5): the median profile of 600 Beatport tracks, half major, half minor. Drawn in the paper (figure 2), whose section 3.1 says the major profile's four weakest degrees sit just under 0.2 and the minor's only weak one is the tritone; printed to two decimals above the bars of the thesis's figure 6.12 (p. 158), and plotted to four, which the PDF's vector data give: the four-decimal values, equal to `key_light.py`'s in every place |
| bgate | braw with its four weakest degrees set to zero (major: minor second, minor third, tritone, minor sixth; minor: minor second, major third, tritone, major sixth; the AES paper, section 3.1), the rest to two decimals; the thesis's figure 6.12, printed and plotted alike; equal to `key_light.py`'s |
| HPCP | Gómez, "Tonal description of music audio signals", PhD thesis, Universitat Pompeu Fabra, 2006: squared peak amplitudes (equation 3.30, p. 76); the cos^2 weighting window, `cos^2(pi/2 · d / (0.5 l))` within `0.5 l` of the bin, l = 4/3 semitone (equation 3.33, p. 77); the harmonic weight `s^(n-1)` with s = 0.6 (equation 3.35 and table 3.2, pp. 78-79); "the first four harmonics" (section 4.2.2, p. 106); bins from A4 = 440 Hz (equations 3.29 and 3.31; the method leaves out the tuning correction). Faraldo's thesis, table 6.1 (p. 147), lists Essentia's settings after Gómez (4 harmonics and slope 0.6 for the key) and Faraldo's own analysis: a 4,096-sample Hann window, 60 peaks per frame, 25 to 3,500 Hz; ECIR 2016's footnote 7 gives the same window and band at 44.1 kHz, and the AES paper's section 3 non-overlapping frames of 4,096 samples (the hop) |
| Not from the literature | Research R's own choices, measured on its dev split or from first principles, as the memo's parameter table records: the peak floor 1e-5 (Essentia's default, the "defaults" column of the thesis's table 6.1), whitening by the largest value within a third of an octave (the memo's stand-in for the envelope of Röbel and Rodet, DAFx 2005), no per-frame normalisation (Gómez normalises each frame, equation 3.36; the memo measured without), the three-profile average and the sure margin 0.08 |
| Files read | ECIR 2016, the accepted version in UPF's repository (`repositori.upf.edu`, handle 10230/33060, `Faraldo_ECIR2016_key.pdf`, 884,200 bytes); AES 2017, likewise (`faraldo_aes2017_multi.pdf`, 344,098 bytes); Faraldo, "Tonality estimation in electronic dance music: a computational and musically informed examination", PhD thesis, Universitat Pompeu Fabra, 2017, from Zenodo (record 1154586, doi 10.5281/zenodo.1154586, `Faraldo_PhDThesis.pdf`, 17,075,729 bytes); Gómez 2006 from the Music Technology Group's own copy (`mtg.upf.edu/system/files/publications/emilia-PhD-2006.pdf`, 8,669,499 bytes). Tried and refused: the thesis portal TDX (`tdx.cat`, reached through `hdl.handle.net`: blocked by its firewall); the authors' code on GitHub (`angelfaraldo/edmkey`, `angelfaraldo/keyest-paper`: not reachable from the session). Springer's and AES's own pages and arXiv were not needed. Nothing downloaded is kept in the repository |

**Licence:** numbers taken from a paper are facts and carry no licence; nothing of the papers' text, figures or code
is copied or shipped. The thesis PDF is published under CC BY-NC 4.0 and the two papers' accepted versions under
their publishers' terms (Springer, the Audio Engineering Society), which govern the documents, not the values cited.
Not legal advice; research R's licence notes say the same of the method.

**Checks:** `core/Tools/make_key_parity_fixtures.py` runs `mixer/key_parity.py`'s own functions with both tables
(`key_light` and `literature`) and `KeyTests.swift` compares each stage; `HPCPKeyTests.constantsWindowAndTables`
fails if a profile number here changes without the fixture, and names edma's major minor sixth as the one difference
from `key_light.py`. When a profile number changes, the 373-track sheet (`key_parity_keys.tsv`, in the lab's private data,
DECKIE_LAB_DATA) is made again on the Mac with the same numbers.
