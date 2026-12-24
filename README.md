# Personal Codex skills

This repository contains 58 personal skill definitions and their supporting files. It preserves both user skill locations and the Skills CLI source records. Install plugin skills through the Codex desktop app. Codex supplies its system skills separately.

## Restore on Windows

Clone the private repository with Git, then run these commands in PowerShell from the clone. The first command packages the tracked skill files. The second restores them under your user profile and keeps files that already exist.

```powershell
$skillsArchive = Join-Path $env:TEMP 'codex-skills-restore.tar'
git archive --format=tar -o $skillsArchive HEAD .agents/skills .agents/.skill-lock.json .codex/skills
if ($LASTEXITCODE -eq 0) {
    tar.exe -xkf $skillsArchive -C $env:USERPROFILE
}
```

Open or restart the native Windows Codex app. Type `$gsap` or `$diagram` in the composer to check that the skills appear.

## Restore on macOS or Linux

Run these commands from the clone. For Codex running inside WSL, run them in the WSL shell to restore to its Linux home directory.

```bash
skills_archive="$(mktemp)"
git archive --format=tar -o "$skills_archive" HEAD \
  .agents/skills .agents/.skill-lock.json .codex/skills &&
  tar -xkf "$skills_archive" -C "$HOME"
```

## Apply later updates

Run `git pull --ff-only` inside the clone. To replace installed files with the new repository versions, run the archive command with `.agents/skills .codex/skills` as the only paths, then extract with `-xf` instead of `-xkf`. This preserves the destination’s Skills CLI source records and replaces only files present in the repository.

## Set up local dependencies

Graphify requires the [Graphify Python CLI](https://github.com/Graphify-Labs/graphify#install) on each machine. The Humanize skills use Bash and reference `/Users/wange/.codex/skills/humanize` in their instructions. Update that path when the destination uses a different home directory.
