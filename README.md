# Personal Codex skills

This repository contains 59 personal skill definitions and their supporting files. It preserves both user skill locations and the Skills CLI source records. Install plugin skills through the Codex desktop app. Codex supplies its system skills separately.

## Install on another Mac with Codex already installed

1. Quit Codex on the second Mac. Open **Terminal** and run `git --version`. If macOS offers to install the command line tools, finish that first.
2. Make sure Git can access [rfeynman/codex-skills-wed](https://github.com/rfeynman/codex-skills-wed). The commands use HTTPS. If you use GitHub SSH keys, set `url` below to `git@github.com:rfeynman/codex-skills-wed.git`. Signing in to Codex and signing in to GitHub are separate steps.
3. Paste the whole block into Terminal. It keeps the Git checkout in `~/Coding/AI/agent` and installs missing skill folders into `~/.agents/skills` and `~/.codex/skills`. It skips existing folders, including any local edits. It leaves Codex settings, system skills and existing Skills CLI records alone.

```zsh
(
  set -e
  repo="$HOME/Coding/AI/agent"
  url="https://github.com/rfeynman/codex-skills-wed.git"
  mkdir -p "$HOME/Coding/AI"
  if [ -d "$repo/.git" ]; then
    case "$(git -C "$repo" remote get-url origin)" in
      https://github.com/rfeynman/codex-skills-wed.git|git@github.com:rfeynman/codex-skills-wed.git) ;;
      *) echo "Another repository already occupies $repo"; exit 1 ;;
    esac
    git -C "$repo" pull --ff-only
  else
    git clone "$url" "$repo"
  fi

  for root in .agents .codex; do
    mkdir -p "$HOME/$root/skills"
    for src in "$repo/$root/skills/"*/; do
      name=$(basename "$src")
      dest="$HOME/$root/skills/$name"
      if [ -e "$dest" ] || [ -L "$dest" ]; then
        echo "Keeping $dest"
      else
        cp -Rp "${src%/}" "$dest"
        echo "Installed $dest"
      fi
    done
  done
)
```

4. Reopen Codex and start a new chat. Type `$bigfactorydesign` and `$diagram-design` one at a time to check one skill from each folder. If either is missing, check the installed files in Terminal.

```zsh
ls "$HOME/.agents/skills/bigfactorydesign/SKILL.md" "$HOME/.codex/skills/diagram-design/SKILL.md"
```

Run the install block again to pick up **new** skills. To update an **existing** skill, first save any local edits. Then copy the updated folder from the checkout. For example, this replaces matching files in `bigfactorydesign` and keeps extra local files.

```zsh
git -C "$HOME/Coding/AI/agent" pull --ff-only &&
  rsync -a "$HOME/Coding/AI/agent/.agents/skills/bigfactorydesign/" "$HOME/.agents/skills/bigfactorydesign/"
```

See [local dependencies](#set-up-local-dependencies) for Graphify and Humanize, especially if the second Mac uses a different username.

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
