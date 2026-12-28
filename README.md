# Personal Codex skills

This repository contains 59 personal skill definitions and their supporting files. It preserves both user skill locations and the Skills CLI source records. Install plugin skills through the Codex desktop app. Codex supplies its system skills separately.

## One-time Mac install

If Codex is already installed and someone sent you `codex-skills-transfer.tar.gz`, you only need Terminal. You can install the skills without Git or a GitHub account.

1. Save the archive in **Downloads** and quit Codex.
2. Open **Terminal** and run this command.

```zsh
tar -xkf ~/Downloads/codex-skills-transfer.tar.gz -C "$HOME"
```

3. Reopen Codex and type `$caveman` in a new chat to check that the skill appears.

**Why use `$HOME`?** The archive already contains the paths `.agents/skills/` and `.codex/skills/`. Extracting it in your home folder puts the skills in `~/.agents/skills/` and `~/.codex/skills/`. The `-k` option keeps existing files. Missing files can still be added to existing skill folders.

This is a one-time copy. It receives no automatic updates. Some skills need [additional software](#set-up-local-dependencies).

### Create the archive on the sender’s Mac

From the repository folder, run this command to package the skills from the latest local commit. Send the resulting file from **Downloads**.

```zsh
git archive --format=tar.gz -o "$HOME/Downloads/codex-skills-transfer.tar.gz" HEAD .agents/skills .codex/skills
```

## Restore on Windows

Clone this repository with Git, then run these commands in PowerShell from the clone. The first command packages the tracked skill files. The second restores them under your user profile and keeps files that already exist.

```powershell
$skillsArchive = Join-Path $env:TEMP 'codex-skills-restore.tar'
git archive --format=tar -o $skillsArchive HEAD .agents/skills .agents/.skill-lock.json .codex/skills
if ($LASTEXITCODE -eq 0) {
    tar.exe -xkf $skillsArchive -C $env:USERPROFILE
}
```

Open or restart the native Windows Codex app. Type `$gsap` or `$diagram` in the composer to check that the skills appear.

## Restore on Linux or WSL

Run these commands from the clone. For Codex running inside WSL, run them in the WSL shell to restore to its Linux home directory.

```bash
skills_archive="$(mktemp)"
git archive --format=tar -o "$skills_archive" HEAD \
  .agents/skills .agents/.skill-lock.json .codex/skills &&
  tar -xkf "$skills_archive" -C "$HOME"
```

## Apply later updates on Windows or Linux

Run `git pull --ff-only` inside the clone. To replace installed files with the new repository versions, run the archive command with `.agents/skills .codex/skills` as the only paths, then extract with `-xf` instead of `-xkf`. This preserves the destination’s Skills CLI source records and replaces only files present in the repository.

## Set up local dependencies

Graphify requires the [Graphify Python CLI](https://github.com/Graphify-Labs/graphify#install) on each machine. The Humanize skills use Bash and reference `/Users/wange/.codex/skills/humanize` in their instructions. Update that path when the destination uses a different home directory.
