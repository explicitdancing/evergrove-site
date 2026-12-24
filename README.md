# evergrove-site

The public one-page showcase of Evergrove, served at `evergrove.nexus` and `www.evergrove.nexus`.
Plain static files, no build step, no JavaScript, no trackers, no forms, no third-party requests
(system fonts, one local CSS file).

## Layout

- `public/` is the whole published artifact (set it as the output directory of the host).
  - `index.html`: the page (`lang="en"`, light and dark by `prefers-color-scheme`).
  - `404.html`: the page for unknown addresses. Without it Cloudflare Pages answers them with
    `index.html` (`[official]`:
    [Serving Pages](https://developers.cloudflare.com/pages/configuration/serving-pages/)).
  - `style.css`: styles of both pages. `icon.svg`: the tab icon, the highlighted crown.
  - `_headers`: response headers for Cloudflare Pages.
- `scripts/canopy.py`: draws the canopy (tree crowns that grow close and never touch). Its output is
  pasted as inline SVG into both pages, so `style.css` can colour it for light and dark.
- `scripts/ci.sh`: local checks of the committed `HEAD` (`scripts/ci.sh --help`).
- `CLAUDE.md`: rules for agents and the shared-standard version.

The text is the approved public copy and changes only on the owner's decision. Everything in this
repository is public: no secrets, no private host names, no internal details.

## Headers (`public/_headers`) `[own]`

The file format is `[official]`: [Cloudflare Pages, Headers](https://developers.cloudflare.com/pages/configuration/headers/)
(read 2026-12-23). A block is a URL pattern on its own line followed by indented `Name: value`
lines; `/*` matches every path; the file is parsed by Pages and is not itself served; the rules
apply to static asset responses; limits are 100 rules and 2,000 characters per line, spaces
included. The header values below are the author's choice, `[own]`, not copied from a source:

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

## Run description

What a host needs to run and check the site. Build command, output directory and production branch are in the Deploy section above.

- **Version:** the commit of `main` that the host has deployed (its full SHA). No release tag exists yet.
- **Data class and audience:** `Public`; anyone on the internet.
- **Tools:** none to publish, the files are served as they are. The checks were last run with bash 5.2.21, git 2.43.0, Python 3.13.18 and gitleaks 8.30.1.
- **Runtime inputs:** none. No configuration keys, secrets or outbound requests.
- **Persistent state:** the application has none. The content is backed up by this repository; the host's project and domain settings are not in it.
- **Smoke checks**, for both `https://evergrove.nexus` and `https://www.evergrove.nexus`:
  - `/` answers 200 and contains `<title>Evergrove</title>`.
  - `/style.css` and `/icon.svg` answer 200.
  - An address that does not exist, such as `/no-such-page`, answers 404 and contains `Page not found`.
  - The response of `/` carries the three headers of `public/_headers`, with the values written there.
- **Rollback:** the last earlier deployment that passed the smoke checks, selected in the host's panel.
- **Owner of the content, and who to ask when a check fails:** the owner of this repository (GitHub account `explicitdancing`).
