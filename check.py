#!/usr/bin/env python3
"""Checks apps.yaml: the shape of the file, and that each entry names a
public repository on github.com that is not archived. Checks features.yaml:
the shape of each entry."""

import json
import os
import re
import sys
import urllib.error
import urllib.request

import yaml

REPO = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?/[A-Za-z0-9._-]{1,100}$")


def lookup(repo):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "cpecontainers-index"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


FEATURE = re.compile(r"^[a-z][a-z0-9-]{0,62}$")
KINDS = ("network", "data-model", "host", "firmware", "service")
STANDARD = ("yes", "partial", "no")
FIELDS = {"name", "kind", "standard", "title", "description", "provide"}


def check_features():
    with open("features.yaml", encoding="utf-8") as handle:
        document = yaml.safe_load(handle)
    errors = []
    if not isinstance(document, dict) or set(document) != {"apiVersion", "kind", "features"}:
        return ["features.yaml must hold apiVersion, kind and features, and nothing else"]
    if document["apiVersion"] != "cpecontainers.io/v1alpha1" or document["kind"] != "Features":
        errors.append("features.yaml: apiVersion must be cpecontainers.io/v1alpha1 and kind must be Features")
    seen = set()
    for position, entry in enumerate(document["features"] or [], start=1):
        if not isinstance(entry, dict) or set(entry) != FIELDS:
            errors.append(f"features.yaml entry {position}: must have exactly {', '.join(sorted(FIELDS))}")
            continue
        name = entry["name"]
        if not isinstance(name, str) or not FEATURE.match(name):
            errors.append(f"features.yaml entry {position}: {name!r} is not lower case with hyphens")
        elif name in seen:
            errors.append(f"features.yaml: {name} is defined twice")
        seen.add(name)
        if entry["kind"] not in KINDS:
            errors.append(f"features.yaml {name}: kind is one of {', '.join(KINDS)}")
        if entry["standard"] not in STANDARD:
            errors.append(f"features.yaml {name}: standard is one of {', '.join(STANDARD)}")
        for field, limit in (("title", 60), ("description", 400), ("provide", 400)):
            value = entry[field]
            if not isinstance(value, str) or not value.strip() or len(value) > limit or "\n" in value.strip():
                errors.append(f"features.yaml {name}: {field} is one line of at most {limit} characters")
    return errors


def main():
    feature_errors = check_features()
    for error in feature_errors:
        print(f"::error file=features.yaml::{error}")
    with open("apps.yaml", encoding="utf-8") as handle:
        document = yaml.safe_load(handle)

    errors = []
    if not isinstance(document, dict) or set(document) != {"apiVersion", "kind", "apps"}:
        sys.exit("apps.yaml must hold apiVersion, kind and apps, and nothing else")
    if document["apiVersion"] != "cpecontainers.io/v1alpha1" or document["kind"] != "Index":
        errors.append("apiVersion must be cpecontainers.io/v1alpha1 and kind must be Index")

    apps = document["apps"]
    if not isinstance(apps, list):
        sys.exit("apps must be a list")

    repos = []
    for position, entry in enumerate(apps, start=1):
        if not isinstance(entry, dict) or set(entry) != {"repo"} or not isinstance(entry["repo"], str):
            errors.append(f"entry {position}: must be exactly 'repo: owner/name'")
            continue
        repo = entry["repo"]
        if not REPO.match(repo) or repo.endswith(("/.", "/..")):
            errors.append(
                f"entry {position}: {repo!r} is not owner/name. "
                "Entries are repositories on github.com, written without the host."
            )
            continue
        repos.append(repo)

    lowered = [repo.lower() for repo in repos]
    for repo in sorted({r for r in lowered if lowered.count(r) > 1}):
        errors.append(f"{repo} is listed more than once")
    if lowered != sorted(lowered):
        errors.append("entries must be in alphabetical order")

    if not errors:
        for repo in repos:
            found = lookup(repo)
            if found is None or found.get("private"):
                errors.append(f"{repo}: no public repository of that name on github.com")
            elif found.get("archived"):
                errors.append(f"{repo}: the repository is archived")
            elif found.get("full_name") != repo:
                errors.append(f"{repo}: the repository is now {found.get('full_name')}; list it by that name")

    for error in errors:
        print(f"::error file=apps.yaml::{error}")
    if errors or feature_errors:
        sys.exit(1)
    print(f"Entries checked: {len(repos)}. All are public repositories on github.com. Features checked.")


if __name__ == "__main__":
    main()
