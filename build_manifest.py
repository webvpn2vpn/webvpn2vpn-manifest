#!/usr/bin/env python3
"""Aggregate the latest GitHub Releases of the three WebVPN2VPN repos into an XML index.

Reads REPOS from env (JSON list of {id, repo}), uses GITHUB_TOKEN for API calls,
writes manifest.xml to OUTPUT (default: manifest.xml). No third-party deps.
"""
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

API = "https://api.github.com"


def fetch(url):
    token = os.environ.get("GITHUB_TOKEN", "")
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "webvpn2vpn-manifest-builder",
        **({"Authorization": f"Bearer {token}"} if token else {}),
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    repos = json.loads(os.environ.get("REPOS", "[]"))
    if not repos:
        print("REPOS empty", file=sys.stderr)
        sys.exit(1)

    root = ET.Element("manifest", {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "schema": "1",
    })
    for item in repos:
        repo = item["repo"]
        try:
            rel = fetch(f"{API}/repos/webvpn2vpn/{repo}/releases/latest")
        except Exception as e:
            print(f"skip {repo}: {e}", file=sys.stderr)
            continue
        node = ET.SubElement(root, "product", {
            "id": item["id"],
            "repo": repo,
            "tag": rel.get("tag_name", ""),
            "published": rel.get("published_at", ""),
        })
        for asset in rel.get("assets", []):
            ET.SubElement(node, "asset", {
                "name": asset["name"],
                "size": str(asset["size"]),
                "download": asset["browser_download_url"],
                "sha256": "",
            })
        # SHA256SUMS.txt contents, if present, become sha256 attributes.
        sums = next((a for a in rel.get("assets", []) if a["name"] == "SHA256SUMS.txt"), None)
        if sums:
            try:
                req = urllib.request.Request(sums["browser_download_url"], headers={"User-Agent": "webvpn2vpn-manifest-builder"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    for line in r.read().decode("utf-8").splitlines():
                        parts = line.split(None, 1)
                        if len(parts) != 2:
                            continue
                        digest, name = parts[0].strip(), parts[1].strip().lstrip("*")
                        for child in node.findall("asset"):
                            if child.get("name") == name:
                                child.set("sha256", digest)
            except Exception as e:
                print(f"sha256 fetch failed for {repo}: {e}", file=sys.stderr)

    ET.indent(root, space="  ")
    out = os.environ.get("OUTPUT", "manifest.xml")
    tree = ET.ElementTree(root)
    tree.write(out, encoding="utf-8", xml_declaration=True)
    print(f"wrote {out} with {len(root.findall('product'))} products")


if __name__ == "__main__":
    main()
