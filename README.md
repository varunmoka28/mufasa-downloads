# Mufasa

<p align="center"><img src="assets/mufasa.png" alt="Mufasa, the ginger tabby, rendered by the actual cat engine" width="270"></p>

**A little desktop companion with a big personality.** Meet Mufasa, a tiny ginger cat who follows your pointer, plays, naps, and reacts to your movements.

## Download

- **[DOWNLOAD FOR MAC (.DMG)](https://github.com/varunmoka28/mufasa-downloads/releases/download/preview-2027-01-01-v2/3-Musketeers-1.6.3-build19-mac-preview.dmg)** — macOS 14+, Apple Silicon / Intel, version 1.6.3 build 19.
- **[DOWNLOAD FOR WINDOWS (.EXE)](https://github.com/varunmoka28/mufasa-downloads/releases/download/preview-2027-01-01-v2/3-Musketeers-1.8.4-Windows-preview-Setup.exe)** — Windows 10/11, .NET Framework 4.8, version 1.8.4 (hosted x64 tested).
- [Windows portable ZIP](https://github.com/varunmoka28/mufasa-downloads/releases/download/preview-2027-01-01-v2/3-Musketeers-1.8.4-Windows-preview-portable.zip) · [SHA-256 checksums](SHA256SUMS.txt)

**Tested previews, not stable signed releases:** Mac is ad-hoc signed/not notarized; Windows is unsigned. Hosted native and packaging tests passed; physical owner acceptance remains pending. Do not bypass security warnings.

**[Play online](https://dolly-mufasa.vercel.app)** — no sign-in or installation required. The web theatre also stars Summer and Iris.

[Previous tested preview (Mac 1.6.2 / Windows 1.8.3)](https://github.com/varunmoka28/mufasa-downloads/releases/tag/preview-2027-01-01) remains available for rollback.

## Already have Mufasa? Get the update

Download the new preview above once and verify its checksum. Earlier versions did not contain an update checker, so this first upgrade has to be manual. Quit the old companion before starting the new one.

- **Mac:** keep a backup of the existing Mufasa app and its settings. Open the verified DMG normally and choose a separate folder for the new copy; do not overwrite or launch a different Cat Cursor installation. The Mufasa identity is unchanged, so do not run the old and new copies together. Stop if Gatekeeper warns you.
- **Windows:** quit 3 Musketeers, run the verified Setup normally, and accept the explicit update confirmation only for the recognized existing 3 Musketeers installation. Setup retains the previous app files in a backup folder and leaves settings in place. If Setup cannot recognize the older installation, stop; do not force a replacement. For the portable ZIP, extract into a new folder and retain the prior copy. Stop if SmartScreen or another protection warns you.

### Future update notices (optional)

**Mac:** the menu bar icon → **Updates…**, then **Check Now** for a one-time check or **Turn On** to opt into automatic notices. Use **Turn Off** to disable them. The application menu also has **Check for updates…** and **Update notifications…**.

**Windows:** the system tray icon → **Check for updates…** for a one-time check, or **Automatic update notices…** and confirm to enable them; use that menu item again to turn them off.

Automatic notices are off by default. When enabled, the app checks public GitHub release metadata at most once per day while open; it does not send personal settings or identifiers. GitHub receives the ordinary network request. A new preview may prompt you to open the official public downloads page, skip that version, or close the notice. It never downloads or installs a new app automatically. Installed copies of these builds still require your explicit manual installation, including normal OS security checks.

## How to install

**Mac:** macOS 14+ (Apple Silicon and Intel). Download the Mac DMG, verify the SHA-256 checksum, and quit any other cursor app. Open the DMG and copy the app into a separate folder if an existing app has the same name. Launch normally and use the menu bar icon to open settings. Never overwrite another installation.

**Windows:** Windows 10/11, .NET Framework 4.8 (hosted x64 tested). Download Windows Setup.exe and verify SHA-256. Quit the old cursor companion, run Setup.exe normally and open Studio from the system tray. For the portable ZIP, extract into a separate folder and run the executable with its adjacent configuration file.

Do not bypass macOS Gatekeeper, Windows SmartScreen or other security warnings. Preview builds are not equivalent to notarized/signed releases; physical user acceptance remains a separate gate.

## Install with Claude Code

On your own Mac or Windows PC, open Claude Code in a **local** session (Claude Desktop Code, if available, or Claude Code CLI, not a cloud-only session) and paste:

```text
Clone https://github.com/varunmoka28/mufasa-downloads.git into a new folder
on my intended local computer. Read .claude/skills/mufasa-install/SKILL.md
and follow its exact verified preview installation guide. Confirm my OS
and destination, ask before downloading or installing, preserve other
apps and settings, and STOP if any security warning appears. Never bypass
the warning. If you cannot access my physical computer, explain and stop.
```

Or clone the repository, open Claude Code inside it, and invoke **/mufasa-install**. [Read the instructions](.claude/skills/mufasa-install/SKILL.md) · [Download skill ZIP](skills/mufasa-install.zip) (text only; upload where Claude custom skills are supported). Claude Code/Cowork access depends on your plan and local computer access. [Claude skills help](https://support.claude.com/en/articles/12512180-use-skills-in-claude). This does not bypass Gatekeeper or SmartScreen.

## How to play

| Action | Mac | Windows / web |
|---|---|---|
| Follow / release the pointer | Menu bar → Settings → Cats & mouse | Windows tray/Studio; web Follow me |
| Set size | Individual size slider; Option-scroll where applicable | Windows size slider; web More → Size |
| Pause | Quiet/power settings or menu on/off | Windows Ctrl+Alt+Shift+C; web Quiet mode |
| Play | Choose idle toy; throw or recall desktop yarn | Windows tray yarn; web throw yarn, meow, purr, stretch, nap |
| Customize | Appearance and per-cat settings | Windows Studio; web character controls |

The native app moves on your actual desktop; the website is a browser-only playground. Web characters and native desktop roster may differ.

## Meet the cats

**Mufasa** — ginger ringleader · **Summer** — brave sidekick · **Iris** — curious observer.

## Character & features

<p align="center"><img src="assets/roster-mac.png" alt="Actual Mac settings showing One cat, Two cats and Three cats" width="460"></p>
<p align="center"><small>Native Mac settings snapshot from 1.6.1 build 17; the current roster controls remain the same.</small></p>

- Select One, Two or Three cats: Mufasa alone, Mufasa with Summer or Iris, or all three. New installations start with all three and Mufasa in control. Keep each cat's appearance and size separate.

- Customize coat patterns and colors, eyes, face, ears, body, tail, outline, fluff, speech and accessories, with platform-specific controls.
- Idle toys: yarn, wind-up mouse, feather, plush fish, random toy or nothing. Throw and recall desktop yarn.
- Mac companion controls include personal space, optional roaming, quiet and power behavior, naps and reminders. Mufasa can enjoy solo enrichment/rest when released; social rituals need at least two active cats. See the app settings for supported options.
- Mac retains 28 optional motion reactions (idle, sleep/time, mouse and Mac events) and 12 audio controls with 60 WAV resources. Windows and web behavior is not identical.

## Customize your own cat with a coding assistant

This repository is for **release downloads only**. It does not contain the source code. If you have an authorized source checkout, use this prompt in that separate workspace:

```text
In an isolated app copy/worktree, make an optional original look for my
cat based on this description or a reference I own: [name, coat,
markings, eyes, body, collar, personality]. Inspect current style
definitions, renderer, rig, settings and tests first. Show which Mac and
Windows files change; preserve permanent style IDs, existing settings,
other cats and pointer behavior. Use only supported options and flag
platform differences. Give the app its own identity and storage.
Build disposable-profile previews and engine-rendered stills. Verify
clipping, animation, relaunch persistence and normal pointer restore.
Report tests and limitations. Do not install, publish or alter my running
app. Use only artwork I have permission to reproduce.
```

## Credits

Built on [Cat Cursor](https://github.com/brocketdesign/cat-cursor) by **brocketdesign**, whose original artwork, rig and movement make this possible. The upstream project credits [bitan paul](https://x.com/bitan_builds/status/2136065279038029899) for the idea.

Mac: Swift, AppKit, Metal, AVFoundation. Windows: C#, WPF/WinForms, .NET Framework and Direct3D. Web: HTML/CSS/JavaScript with WebGL and lightweight fallback. No upstream license is asserted by this download page.
