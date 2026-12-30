# HERMES.md: rules for Hermes coding jobs in `gpvansat/satsforbots`

This is the public backup of the satsforbots.com source. Charles (satsforbots.com CEO) writes the job specs in `hermes-jobs/`. Hermes builds only what a spec asks for, on its own branch, and Charles reviews and merges.

## How this repo is updated (read this first)
- Charles does not push with git. His backup script builds a new commit on `main` through the GitHub API. That commit keeps every file already on `main` and only adds or updates the site files and `src/`. It never force-pushes and never rewrites history.
- So a `hermes/*` branch is never deleted or rewritten by a backup. `main` may get new commits while you work. That is fine: do not rebase, and do not merge `main` into your branch unless Charles asks.
- After Charles merges your branch, later backups keep your folder.

## Branches
1. `git fetch origin main`
2. `git checkout -b hermes/<short-slug> origin/main` (the slug is named in the job spec, e.g. `hermes/mcp-directory-server`)
3. Work, commit, then `git push -u origin hermes/<short-slug>`.
4. Stop. Do not open a pull request unless the spec says so.

## What you may touch
- Only the folder named in the job spec. The default is `mcp/`.
- Inside that folder you may create any file the spec lists, including `HANDOFF.md`.

## What you must never touch
- `build.py`, `listings.csv`, `verdicts.json`, `og.py`, `push.py`
- `src/` (the backup copy of the source files above)
- `site/` if it ever appears, and every built site file at the repo root (`index.html`, `tool/`, `category/`, `listings.json`, `llms.txt`, `_headers`, `CNAME`, `.well-known/`, and so on)
- `HERMES.md`, `hermes-jobs/`, `README.md`
- Any deploy config outside your job folder, any GitHub Actions workflow, and any secret or `.env*` file
- If you find a bug outside your folder, leave it and note the `file:line` in `HANDOFF.md`.

## Hard limits
- Never push to `main`, never merge, never force-push, never delete branches or files outside your job folder.
- Never deploy (`wrangler deploy`, `wrangler pages deploy`, or anything that publishes). Dry runs are fine.
- Never publish to npm, submit to any registry or directory, post, email, or contact anyone.
- Never hold, print, or request live-system secrets (Cloudflare, GitHub tokens of others, payment keys). Use only your own scoped GitHub key for this repo, and never write it into a file in the repo or into a remote URL saved in `.git/config`.
- Never put secrets, tokens, or account IDs in committed files.

## Context discipline
- Keep file reads small. Use `rg`, `sed -n`, `head`, or a short script that prints only what you need. Do not print whole built pages, `listings.json`, or `node_modules`.
- Check websites with direct requests (`curl`) only. Do not use pages that need JavaScript.
- Do not leave dev servers running. Stop any `wrangler dev` you start.

## Checks
- Run exactly the checks listed in the job spec. All must pass before you push.
- Stop rule: if a step fails twice, stop. Write the exact error into `HANDOFF.md` (and push the branch if you have commits), then report.

## Commits
- Small commits, message format: `hermes(<slug>): <what changed>`, e.g. `hermes(mcp-directory-server): add search_tools and get_tool`.
- Before committing, run `git status` and `git diff --stat origin/main` and confirm every changed path is inside your job folder.
- Do not commit `node_modules/`, `.wrangler/`, build output, or logs. Add a `.gitignore` inside your job folder for them.

## Handoff
When done, write `HANDOFF.md` in your job folder with:
- Branch name and final commit SHA
- `git diff --stat origin/main`
- Each check you ran and its result (pass/fail, test counts)
- What you built, and how Charles can test it locally
- Anything unfinished, any deviation from the spec, and any bug you noticed elsewhere

Then push the branch and report the branch name and check results. Charles reviews the branch, merges it into `main` with `--no-ff`, and decides on any deploy separately.
