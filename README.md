# Personal Codex skills

This repository contains 59 personal skill definitions and their supporting files. It preserves both user skill locations and the Skills CLI source records. Install plugin skills through the Codex desktop app. Codex supplies its system skills separately.

## Skill authorship

| Skill | Author |
| --- | --- |
| [highvoltagedesign](.codex/skills/highvoltagedesign) | Erdong Wang |
| [doe-monthly-report](.codex/skills/doe-monthly-report) | Erdong Wang |
| [technical-pptx-polish](.codex/skills/technical-pptx-polish) | Erdong Wang |
| [bigfactorydesign](.agents/skills/bigfactorydesign) | Erdong Wang |

## Install on macOS

With Git available and Codex closed, paste this block into Terminal. It clones the public GitHub repository into your home folder and copies the skills into `~/.agents/skills/` and `~/.codex/skills/`. Existing files are kept.

```bash
repo="$HOME/codex-skills-wed"
git clone https://github.com/rfeynman/codex-skills-wed.git "$repo" &&
  mkdir -p "$HOME/.agents/skills" "$HOME/.codex/skills" &&
  rsync -a --ignore-existing "$repo/.agents/skills/" "$HOME/.agents/skills/" &&
  rsync -a --ignore-existing "$repo/.codex/skills/" "$HOME/.codex/skills/"
```

If you already cloned the repository, point `repo` at that folder and run the commands starting with `mkdir`. Reopen Codex and type `$caveman` in a new chat to check the installation.

## Restore on Windows

With Git for Windows available and Codex closed, paste this block into PowerShell. It clones the repository into your user profile, then installs the skills under that profile and keeps existing files.

```powershell
& {
    $repo = Join-Path $env:USERPROFILE 'codex-skills-wed'
    git clone https://github.com/rfeynman/codex-skills-wed.git $repo
    if ($LASTEXITCODE -ne 0) { return }

    $skillsArchive = Join-Path $env:TEMP 'codex-skills-restore.tar'
    git -C $repo archive --format=tar -o $skillsArchive HEAD .agents/skills .agents/.skill-lock.json .codex/skills
    if ($LASTEXITCODE -eq 0) {
        tar.exe -xkf $skillsArchive -C $env:USERPROFILE
    }
}
```

Reopen the native Windows Codex app and type `$caveman` in a new chat.

## Restore on Linux or WSL

With Git available, paste this block into a Linux terminal. If you run Codex inside WSL, use your WSL terminal so the skills go into your Linux home directory. For the native Windows app, follow the PowerShell instructions above.

```bash
repo="$HOME/codex-skills-wed"
git clone https://github.com/rfeynman/codex-skills-wed.git "$repo" &&
  skills_archive="$(mktemp)" &&
  git -C "$repo" archive --format=tar -o "$skills_archive" HEAD \
    .agents/skills .agents/.skill-lock.json .codex/skills &&
  tar -xkf "$skills_archive" -C "$HOME"
```

Start a new Codex session and type `$caveman` to check the installation.

## Apply later updates on Windows or Linux

Run `git pull --ff-only` inside the clone. To replace installed files with the new repository versions, run the archive command with `.agents/skills .codex/skills` as the only paths, then extract with `-xf` instead of `-xkf`. This preserves the destination’s Skills CLI source records and replaces only files present in the repository.

## Set up local dependencies

Graphify requires the [Graphify Python CLI](https://github.com/Graphify-Labs/graphify#install) on each machine. The Humanize skills use Bash and reference `/Users/wange/.codex/skills/humanize` in their instructions. Update that path when the destination uses a different home directory.
