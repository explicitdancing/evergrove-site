#!/usr/bin/env bash
# Entry point of the checks (shared standard, repository-checks.md section 3).
# Checks the committed HEAD in a temporary worktree. No network, no secrets.
set -u

usage() {
	cat <<'USAGE'
Usage: scripts/ci.sh [--help]
Checks of the committed HEAD (not the working tree):
  standards   CLAUDE.md has a standards-version line
  site        scripts/check_site.py: page well-formed, no script, no external URL,
              exact text, public/_headers present with the required headers
  size        no file over 1 MB
  whitespace  no trailing whitespace outside Markdown
  links       relative links and #anchors in Markdown resolve (offline)
  secrets     gitleaks dir scan, default rules
  shellcheck  shellcheck on tracked *.sh files
  shfmt       shfmt -d on tracked *.sh files
Exit codes: 0 all passed, 1 a check failed, 2 the run itself is broken.
Tools: git, bash, python3 (3.8+), gitleaks 8.19+, shellcheck, shfmt.
USAGE
}

if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--help" ]; }; then
	echo "unknown argument" >&2
	exit 2
fi
if [ "${1:-}" = "--help" ]; then
	usage; exit 0
fi

for t in git python3 gitleaks shellcheck shfmt; do
	command -v "$t" >/dev/null 2>&1 || {
		echo "missing tool: $t" >&2; exit 2
	}
done

repo=$(git rev-parse --show-toplevel) || exit 2
sha=$(git -C "$repo" rev-parse HEAD) || exit 2
tmp=$(mktemp -d) || exit 2
trap 'cd "$repo"; git -C "$repo" worktree remove --force "$tmp/wt" >/dev/null 2>&1; rm -rf "$tmp"' EXIT
git -C "$repo" worktree add --detach "$tmp/wt" "$sha" >/dev/null 2>&1 || exit 2
cd "$tmp/wt" || exit 2

version=$(sed -n 's/^standards-version: *//p' CLAUDE.md 2>/dev/null | head -n 1)
echo "evergrove-site @ $sha standards-version ${version:-none}"
echo "git $(git --version | cut -d' ' -f3), python $(python3 -c 'import platform;print(platform.python_version())')," \
	"gitleaks $(gitleaks version)," \
	"shellcheck $(shellcheck --version | sed -n 's/^version: //p'), shfmt $(shfmt --version)"

rc=0
report() { # report <name> <status>
	if [ "$2" -eq 0 ]; then echo "OK $1"; else
		echo "FAIL $1"
		rc=1
	fi
}

if [ -n "$version" ]; then report standards 0; else report standards 1; fi
python3 -I scripts/check_site.py . | grep -v '^OK '
report site "${PIPESTATUS[0]}"
big=$(git ls-files -z | xargs -0 -r find -L . -maxdepth 0 -size +1048576c 2>/dev/null)
if [ -z "$big" ]; then report size 0; else report size 1; fi
ws=$(git ls-files -z -- ':!*.md' | xargs -0 -r grep -nIE '[[:space:]]+$' 2>/dev/null)
if [ -z "$ws" ]; then report whitespace 0; else report whitespace 1; fi
python3 -I scripts/check_links.py .
report links $?
rm -f .gitleaks.toml .gitleaksignore .shellcheckrc .editorconfig
gitleaks dir --redact --no-banner . >/dev/null 2>&1
report secrets $?
mapfile -t sh_files < <(git ls-files '*.sh')
shellcheck --norc -- "${sh_files[@]}"
report shellcheck $?
shfmt -d -- "${sh_files[@]}"
report shfmt $?
exit "$rc"
