#!/usr/bin/env bash
# Release Hikvision Virtual Indoor Station: a GitHub release whose notes come
# from CHANGELOG.md. Publishing it runs .github/workflows/release.yml, which
# writes the version in the integration and attaches
# hikvision_virtual_indoor_station.zip, the file the Marketplace installs.
#
# Usage: ./release.sh VERSION [--dry-run] | list | next
#
#   ./release.sh 2026.11.0b1            beta: a GitHub pre-release
#   ./release.sh 2026.11.0              release
#   ./release.sh 2026.11.0 --dry-run    show the notes and run the checks, change nothing
#   ./release.sh 2026.11.0              the release exists: only update its notes
#   ./release.sh list                   the releases on GitHub, from the newest
#   ./release.sh next                   the next release and the next beta
#
# A beta (bN) is published as a pre-release with the notes of "## [Unreleased]":
# the Marketplace offers it only to those who turn on the Pre-release switch of
# Hikvision Virtual Indoor Station. A release turns "## [Unreleased]" into "## [VERSION] - <today>",
# updates the links at the end of the changelog, commits it to main and pushes
# it.
#
# The version is in the tag only: manifest.json and version.py stay as they
# are in the repository. The Tests and Validate workflows must have passed on
# the commit being released: while they run, the release waits for them. The
# aiohikvision range of Hikvision Bridge, on its main branch on GitHub, must
# accept the release pinned in manifest.json: both share one installed library.
# A range that already refused the pin of the latest stable release only warns:
# the release adds no conflict, and only Hikvision Bridge can end it. So does a
# beta whose pin the range refuses: the betas of this integration may pin a beta
# of the library before Hikvision Bridge accepts it (their changelog says so).
set -euo pipefail

readonly REPO=webysther/ha-hikvision-virtual-indoor-station
readonly CHANGELOG=CHANGELOG.md
readonly BRANCH=main
readonly ASSET=hikvision_virtual_indoor_station.zip
readonly REQUIRED_WORKFLOWS=(Tests Validate)
# How many releases "list" shows
readonly LIST_LIMIT=20
# How often to ask GitHub about the running workflows, how long to wait for
# them, and how long one may take to start after a push (seconds)
readonly WORKFLOW_POLL=10
readonly WORKFLOW_WAIT=1800
readonly WORKFLOW_START=120
# Hikvision Bridge, installable next to this integration, shares its one installed
# aiohikvision: its range must accept the release pinned here, or Home Assistant
# reinstalls the library over the other integration's at each start
readonly MANIFEST=custom_components/hikvision_virtual_indoor_station/manifest.json
# The repository the Marketplace installs Hikvision Bridge from
readonly BRIDGE_MANIFEST_URL=https://raw.githubusercontent.com/yannik2480/hikvision_bridge/main/custom_components/hikvision_bridge/manifest.json

usage() {
  awk 'NR == 1 { next } /^#/ { sub(/^# ?/, ""); print; next } { exit }' "$0"
  exit "${1:-0}"
}
die() {
  echo "error: $*" >&2
  exit 1
}
step() { printf '\n==> %s\n' "$*"; }

# In a dry run, report what would stop the release and go on.
problems=0
check() {
  if $dry_run; then
    echo "[dry-run] would stop: $*" >&2
    problems=$((problems + 1))
  else
    die "$*"
  fi
}
# In a dry run, print the commands that change something instead of running them.
run() {
  if $dry_run; then
    echo "[dry-run] $*"
  else
    "$@"
  fi
}

version=""
dry_run=false
for arg in "$@"; do
  case $arg in
    -n | --dry-run) dry_run=true ;;
    -h | --help) usage ;;
    -*)
      echo "Unknown option: $arg" >&2
      usage 2
      ;;
    *)
      [[ -z $version ]] || usage 2
      version=${arg#v}
      ;;
  esac
done
[[ -n $version ]] || usage 2
command=release
case $version in
  list | next) command=$version ;;
  *)
    [[ $version =~ ^[0-9]{4}\.(1[0-2]|[1-9])\.[0-9]+(b[0-9]+)?$ ]] ||
      die "invalid version '$version', expected YEAR.MONTH.PATCH, optionally with bN (e.g. 2026.11.0 or 2026.11.0b1)"
    ;;
esac
readonly command
readonly tag="v$version"
beta=false
[[ $version == *b* ]] && beta=true
readonly beta

cd "$(dirname "$0")"
command -v gh >/dev/null || die "the GitHub CLI (gh) is required"
command -v curl >/dev/null || die "curl is required"
command -v python3 >/dev/null || die "python3 is required"
gh auth status >/dev/null 2>&1 || die "gh is not logged in: run 'gh auth login'"
remote=$(git remote -v | awk -v repo="$REPO" 'index($2, repo) && / \(push\)$/ { print $1; exit }')
[[ -n $remote ]] || die "no git remote points to $REPO: add it with 'git remote add origin https://github.com/$REPO'"
readonly remote

# The versions of the tags on GitHub, from the newest; a beta before its
# release, which comes after all its betas.
published_versions() {
  git ls-remote --tags --refs "$remote" 'v*' |
    awk '{ sub(/^refs\/tags\/v/, "", $2); print $2 }' |
    { grep -E '^[0-9]{4}\.[0-9]+\.[0-9]+(b[0-9]+)?$' || true; } |
    awk -F '[.b]' '{ printf "%04d%02d%06d%06d\t%s\n", $1, $2, $3, (NF > 3 ? $4 : 999999), $0 }' |
    sort -r | cut -f2
}

# The next release and the next beta. A beta newer than the last release is
# a release to come: the next release is its version, the next beta its next
# beta. Otherwise the next release is the next patch of this month, or its
# first.
next_versions() {
  local versions latest last_release month base
  versions=$(published_versions)
  latest=$(head -n 1 <<<"$versions")
  if [[ $latest == *b* ]]; then
    base=${latest%b*}
    echo "release: $base"
    echo "beta:    ${base}b$((${latest##*b} + 1))"
    return
  fi
  last_release=$latest
  month=$(date +%Y.%-m)
  if [[ -n $last_release && ${last_release%.*} == "$month" ]]; then
    base=$month.$((${last_release##*.} + 1))
  else
    base=$month.0
  fi
  echo "release: $base"
  echo "beta:    ${base}b1"
}

case $command in
  list)
    gh release list --repo "$REPO" --limit "$LIST_LIMIT"
    exit 0
    ;;
  next)
    next_versions
    exit 0
    ;;
esac

# The section of a changelog under "## [TITLE]", without its heading.
section() {
  awk -v heading="## [$1]" '
    index($0, heading) == 1 { found = 1; next }
    /^## \[/ || /^\[[^]]+\]: / { found = 0 }
    found
  ' "$2" | sed '/./,$!d' | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}'
}

# The definitions, at the end of a changelog, of the reference links used in a
# notes file, so that links such as [#90] work in the release notes too.
link_definitions() {
  awk '
    NR == FNR {
      while (match($0, /\[[^]]+\]/)) {
        used[substr($0, RSTART, RLENGTH)] = 1
        $0 = substr($0, RSTART + RLENGTH)
      }
      next
    }
    /^\[[^]]+\]: / { label = $0; sub(/: .*/, "", label); if (label in used) print }
  ' "$1" "$2"
}

# The changelog of a release: "## [Unreleased]" becomes the version, dated
# today, under a new empty "## [Unreleased]", and the comparison links follow.
# The first release has no previous version: its link is to its tag.
dated_changelog() {
  awk -v version="$version" -v today="$(date +%F)" '
    $0 == "## [Unreleased]" { print; print ""; print "## [" version "] - " today; next }
    /^\[Unreleased\]: .*\/compare\/.*\.\.\.HEAD$/ {
      url = $0; sub(/^\[Unreleased\]: /, "", url)
      base = url; sub(/\/compare\/.*/, "", base)
      previous = url; sub(/.*\/compare\//, "", previous); sub(/\.\.\.HEAD$/, "", previous)
      print "[Unreleased]: " base "/compare/v" version "...HEAD"
      print "[" version "]: " base "/compare/" previous "...v" version
      next
    }
    /^\[Unreleased\]: .*\/commits\/main$/ {
      url = $0; sub(/^\[Unreleased\]: /, "", url)
      base = url; sub(/\/commits\/main$/, "", base)
      print "[Unreleased]: " base "/compare/v" version "...HEAD"
      print "[" version "]: " base "/releases/tag/v" version
      next
    }
    { print }
  ' "$CHANGELOG"
}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
notes_file=$work/notes.md
changelog_file=$CHANGELOG

if $beta; then
  {
    echo "Beta of ${version%%b*}, for testing. To install it, turn on the"
    echo "**Pre-release** switch of Hikvision Virtual Indoor Station in **Settings → Devices &"
    echo "services → Marketplace** (the switch is disabled by default: enable it"
    echo "first)."
    echo
    section Unreleased "$CHANGELOG"
  } >"$notes_file"
elif ! grep -q "^## \[$version\] - " "$CHANGELOG"; then
  changelog_file=$work/CHANGELOG.md
  dated_changelog >"$changelog_file"
  grep -q "^\[$version\]: " "$changelog_file" ||
    die "$CHANGELOG has no '[Unreleased]: ...' link at the end"
  section "$version" "$changelog_file" >"$notes_file"
else
  # Already dated, e.g. to update the notes of a published release
  section "$version" "$CHANGELOG" >"$notes_file"
fi
[[ -n $(tr -d '[:space:]' <"$notes_file") ]] ||
  die "$CHANGELOG has no notes for $version: describe the changes under '## [Unreleased]'"
if links=$(link_definitions "$notes_file" "$changelog_file") && [[ -n $links ]]; then
  printf '\n%s\n' "$links" >>"$notes_file"
fi

step "Notes of $tag"
cat "$notes_file"

# An existing release only gets its notes updated.
if gh release view "$tag" --repo "$REPO" >/dev/null 2>&1; then
  step "$tag is already published: updating its notes"
  run gh release edit "$tag" --repo "$REPO" --notes-file "$notes_file"
  $dry_run || echo "Done: $(gh release view "$tag" --repo "$REPO" --json url --jq .url)"
  exit 0
fi

step "Checking the repository"
[[ -z $(git status --porcelain) ]] ||
  check "uncommitted changes: commit or stash them first"
git fetch --quiet "$remote" "$BRANCH"
if [[ $(git branch --show-current) != "$BRANCH" ]]; then
  check "not on the $BRANCH branch"
elif ! git merge-base --is-ancestor "$remote/$BRANCH" HEAD; then
  check "$BRANCH is behind $remote/$BRANCH: pull first"
elif [[ $(git rev-parse HEAD) != $(git rev-parse "$remote/$BRANCH") ]]; then
  check "$BRANCH has commits not on GitHub: push them and wait for the checks"
fi
git ls-remote --exit-code --tags "$remote" "refs/tags/$tag" >/dev/null &&
  check "the tag $tag already exists on GitHub"

# Whether the aiohikvision range of Hikvision Bridge's manifest ($2) accepts the
# release this one ($1) pins, and why. Python's standard library only: releases
# (N.N.N, with a pre-release aN, bN or rcN) and the operators ==, !=, <, <=, >, >=
# are enough for both, compared as PEP 440 does (0.3.0b8 < 0.3.0 < 0.4).
library_shared() {
  python3 - "$1" "$2" <<'PY'
import json
import re
import sys

LIBRARY = "aiohikvision"
SPEC = re.compile(r"(==|!=|<=|>=|<|>)\s*(\d+(?:\.\d+)*(?:(?:a|b|rc)\d+)?)")
RELEASE = re.compile(r"(\d+(?:\.\d+)*)(?:(a|b|rc)(\d+))?")
# The order of the pre-release phases; a final release comes after all of them
PHASES = {"a": 0, "b": 1, "rc": 2}
FINAL = (len(PHASES), 0)


def specifiers(path):
    """The (operator, release) of the aiohikvision requirement of a manifest."""
    with open(path, encoding="utf-8") as manifest:
        lines = json.load(manifest)["requirements"]
    for line in lines:
        found = re.fullmatch(rf"\s*{LIBRARY}\s*(?:\[[^]]*\])?\s*(.*)", line)
        if found:
            parts = [part.strip() for part in found[1].split(",")]
            matches = [SPEC.fullmatch(part) for part in parts]
            if not all(matches):
                sys.exit(f"cannot read the {LIBRARY} requirement '{line}' of {path}")
            return line, [(match[1], release(match[2])) for match in matches]
    sys.exit(f"{path} requires no {LIBRARY}")


def release(text):
    """A release as a tuple to compare: (its numbers, 0.3 equal to 0.3.0; its phase)."""
    found = RELEASE.fullmatch(text)
    parts = [int(part) for part in found[1].split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    phase = (PHASES[found[2]], int(found[3])) if found[2] else FINAL
    return tuple(parts), phase


def before(have, want):
    """Whether have < want; as PEP 440 says, <0.4 refuses the pre-releases of 0.4."""
    if want[1] == FINAL and have[0] == want[0]:
        return False
    return have < want


ACCEPTS = {
    "==": lambda have, want: have == want,
    "!=": lambda have, want: have != want,
    "<": before,
    "<=": lambda have, want: have <= want,
    ">": lambda have, want: have > want,
    ">=": lambda have, want: have >= want,
}
own_line, own = specifiers(sys.argv[1])
if len(own) != 1 or own[0][0] != "==":
    sys.exit(f"{own_line} of {sys.argv[1]} is not pinned (==)")
pinned = own[0][1]
bridge_line, bridge = specifiers(sys.argv[2])
if not all(ACCEPTS[operator](pinned, want) for operator, want in bridge):
    sys.exit(f"Hikvision Bridge requires {bridge_line}, which refuses the {own_line} pinned here")
print(f"Hikvision Bridge requires {bridge_line}, which accepts the {own_line} pinned here")
PY
}

step "Checking aiohikvision against Hikvision Bridge"
if ! curl -fsSL --max-time 30 -o "$work/bridge-manifest.json" "$BRIDGE_MANIFEST_URL"; then
  check "could not read Hikvision Bridge's manifest.json at $BRIDGE_MANIFEST_URL"
elif ! library_shared "$MANIFEST" "$work/bridge-manifest.json"; then
  # Refused: a conflict this release brings, or one the latest stable release
  # already had (then only Hikvision Bridge can end it, and blocking helps no one)
  previous=$(git tag --list 'v*' --sort=-v:refname | grep -v 'b[0-9]*$' | grep -vx "$tag" | head -n 1 || true)
  if [[ -n $previous ]] &&
    git show "$previous:$MANIFEST" >"$work/previous-manifest.json" 2>/dev/null &&
    ! library_shared "$work/previous-manifest.json" "$work/bridge-manifest.json" >/dev/null 2>&1; then
    echo "warning: $previous already pinned a release Hikvision Bridge refuses: $tag adds no conflict" >&2
  elif $beta; then
    # A beta may pin a beta of the library ahead of Hikvision Bridge: its
    # changelog must say that the two cannot share the library yet
    echo "warning: $tag is a beta whose pin Hikvision Bridge refuses: its notes must say so" >&2
  else
    check "aiohikvision: change the pin in $MANIFEST or Hikvision Bridge's range first"
  fi
fi

step "Checking the workflows of $(git rev-parse --short HEAD)"
# The state of each required workflow on HEAD: passed, failed (conclusion),
# running, or missing (not started yet: it can take a while after a push).
workflow_states() {
  local runs
  runs=$(gh run list --repo "$REPO" --commit "$(git rev-parse HEAD)" \
    --json workflowName,status,conclusion \
    --jq '.[] | "\(.workflowName)\t\(.status)\t\(.conclusion)"')
  for workflow in "${REQUIRED_WORKFLOWS[@]}"; do
    awk -F '\t' -v name="$workflow" '
      $1 == name { print name "\t" ($2 == "completed" ? ($3 == "success" ? "passed" : "failed " $3) : "running"); found = 1; exit }
      END { if (!found) print name "\tmissing" }
    ' <<<"$runs"
  done
}
# A real release waits for the running workflows, asking again every
# WORKFLOW_POLL seconds; a dry run only reports them.
started=$SECONDS
last=""
while :; do
  states=$(workflow_states)
  pending=$(awk -F '\t' '$2 == "running" || $2 == "missing"' <<<"$states")
  waited=$((SECONDS - started))
  if [[ -z $pending ]] || $dry_run || ((waited >= WORKFLOW_WAIT)); then
    break
  fi
  # One failed already: the release would stop anyway
  grep -q $'\tfailed' <<<"$states" && break
  # A workflow that has not started after WORKFLOW_START seconds will not
  if ! grep -q $'\trunning$' <<<"$pending" && ((waited >= WORKFLOW_START)); then
    break
  fi
  waiting=$(cut -f1 <<<"$pending" | paste -sd, - | sed 's/,/, /g')
  if [[ $waiting != "$last" ]]; then
    echo "Waiting for $waiting (asking every ${WORKFLOW_POLL} s, Ctrl-C to stop)"
    last=$waiting
  fi
  sleep "$WORKFLOW_POLL"
done
while IFS=$'\t' read -r workflow state; do
  case $state in
    passed) echo "$workflow: passed" ;;
    missing) check "the $workflow workflow did not run on this commit" ;;
    failed*) check "the $workflow workflow failed (${state#failed }): fix it first" ;;
    running)
      if $dry_run; then
        check "the $workflow workflow is still running (a release waits for it)"
      else
        check "the $workflow workflow is still running after $((WORKFLOW_WAIT / 60)) min: try again later"
      fi
      ;;
  esac
done <<<"$states"

if ((problems)); then
  echo >&2
  die "dry run: $problems problem(s) would stop the release"
fi

if [[ $changelog_file != "$CHANGELOG" ]]; then
  step "Dating the $version section of $CHANGELOG"
  if $dry_run; then
    diff -u "$CHANGELOG" "$changelog_file" || true
  else
    cp "$changelog_file" "$CHANGELOG"
    git commit --quiet -m "Release $version" -- "$CHANGELOG"
  fi
  run git push --quiet "$remote" "$BRANCH"
fi

step "Publishing $tag"
release_flags=()
$beta && release_flags+=(--prerelease)
run gh release create "$tag" --repo "$REPO" --title "$version" \
  --notes-file "$notes_file" --target "$(git rev-parse HEAD)" "${release_flags[@]}"
if $dry_run; then
  echo
  echo "Dry run: nothing was changed."
  exit 0
fi

step "Waiting for $ASSET"
run_id=""
for _ in {1..20}; do
  run_id=$(gh run list --repo "$REPO" --workflow release.yml --branch "$tag" \
    --limit 1 --json databaseId --jq '.[0].databaseId // empty')
  [[ -n $run_id ]] && break
  sleep 3
done
[[ -n $run_id ]] || die "the Release workflow did not start: check GitHub Actions"
gh run watch "$run_id" --repo "$REPO" --exit-status ||
  die "the Release workflow failed: fix it, then 'gh run rerun $run_id --repo $REPO --failed'"
gh release view "$tag" --repo "$REPO" --json assets --jq '.assets[].name' | grep -qx "$ASSET" ||
  die "$tag has no $ASSET: the Marketplace cannot install it"

echo
echo "Published: $(gh release view "$tag" --repo "$REPO" --json url --jq .url)"
if $beta; then
  echo "The Marketplace offers it to those who turn on the Pre-release switch of Hikvision Virtual Indoor Station."
else
  echo "The Marketplace offers it as an update at its next check, within 48 hours."
fi
