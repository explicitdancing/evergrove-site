# evergrove-site

The public one-page showcase of Evergrove, served at `evergrove.nexus` and `www.evergrove.nexus`.
Plain static files, no build step, no JavaScript, no trackers, no forms, no third-party requests
(system fonts, one local CSS file).

## Layout

- `public/` is the whole published artifact (set it as the output directory of the host).
  - `index.html`: the page (`lang="en"`, light and dark by `prefers-color-scheme`).
  - `style.css`: styles.
  - `_headers`: response headers for Cloudflare Pages.
- `scripts/ci.sh`: local checks of the committed `HEAD` (`scripts/ci.sh --help`).
- `CLAUDE.md`: rules for agents and the shared-standard version.

The text is the approved public copy and changes only on the owner's decision. Everything in this
repository is public: no secrets, no private host names, no internal details.

## Headers (`public/_headers`) `[own]`

These values are the author's choice, not copied from a source, and not yet checked against the
Cloudflare Pages documentation for `_headers`:

- `Content-Security-Policy: default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none';
  form-action 'none'; frame-ancestors 'none'` (everything is denied except the local stylesheet;
  `base-uri` and `form-action` are extra denials).
- `X-Content-Type-Options: nosniff`.
- `Referrer-Policy: no-referrer`.

`Breaks:` a future script, font, image from another origin or inline style is blocked until the
policy is widened on purpose. The page uses no inline style for this reason.

## Checks

```
scripts/ci.sh
```

Needs `git`, `bash`, `python3` and `gitleaks`. It checks the committed `HEAD`: the page is
well-formed, has no `<script>`, no external URL and no form, contains the exact approved text, and
`public/_headers` has the required headers. Result line for a PR: see the PR template of the
shared standard. Nothing here runs a browser, so rendering is not covered.

## Deploy (owner steps, not done in this repository)

Cloudflare Pages Git integration with the app limited to this one repository, production branch
`main`, no build command, output directory `public`. No token, no Actions secret. Rollback: point
Pages at an earlier commit or tag.
