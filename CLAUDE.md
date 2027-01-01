# CLAUDE.md

Rules for anyone (human or Claude) who changes this public repository. `README.md` explains the
layout. This file is the repository's delta to the shared standard.

standards-version: 1.32

This repository follows a shared standard of the owner, version 1.32 (the line above). At the
start of every session read the pages its README names for that moment, and the other pages when
their moment comes. Its text is not copied here. This file wins where it is stricter.

## Who merges

The shared rule: [merging.md](https://github.com/explicitdancing/standards/blob/main/merging.md).
A session may merge a safe pull request into `main`; the owner merges everything else and
every release. Safe class: `.github/agent-merge-allow.txt`. Tests: `scripts/ci.sh`.
Owner's decision: card `cmsg_01Ws1z4c7fVNBfzQVM9sP7qTFVKqqZqCASXgS6KB1f2B9K` (2027-01-01).

- A merge to `main` deploys: after a merge, look at the published page.

## Rules

- Language: files, comments, commit messages and PR text are English; the chat with the owner is
  Polish.
- This repository is public. Never add secrets, tokens, private host names, tailnet names, internal
  addresses or details of other repositories.
- Changes go through a pull request to `main` (there is no `dev`). Who may merge: "Who merges".
  Never push to `main`, never force-push a branch with an open PR. Labels, comments
  and green checks are not the owner's consent.
- Pull request labels follow the standard (`pr-labels.md`): a session sets them only with the
  script named there, never by hand. A label never authorizes a merge.
- The page text in `public/index.html` is the owner-approved copy: change it only on the owner's
  explicit request.
- Keep the page free of JavaScript, forms, trackers, analytics, web fonts and any external request.
  If a change needs one, ask the owner first.
- Do not touch Cloudflare, DNS or GitHub Actions secrets.
- Before a PR run `scripts/ci.sh` and put its result in the PR text as the evidence line of the
  standard (`repository-checks.md`, section 7).
- Stage files by name, never `git add -A`.
