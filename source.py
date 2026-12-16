"""Generate LiveContainer's AltStore-compatible catalog from public GitHub releases."""

import hashlib
import io
import json
import plistlib
import re
import subprocess
import zipfile
from pathlib import Path

REPO = "darknessest/hushwave-livecontainer"
ICON = f"https://raw.githubusercontent.com/{REPO}/main/icon.png"
BUNDLE = "local.hushwave.chat"


def release_version(release):
    assets = {item["name"]: item for item in release["assets"]}
    for name in ("Hushwave.ipa", "Hushwave-source.zip"):
        asset = assets.get(name)
        if not asset or asset["state"] != "uploaded" or not asset["size"]:
            raise ValueError(f"{release['tag_name']} needs a complete {name}")
    ipa = assets["Hushwave.ipa"]
    url = ipa["browser_download_url"]
    if not url.startswith(f"https://github.com/{REPO}/releases/download/"):
        raise ValueError("Unexpected IPA host or repository")

    # Use the same anonymous URL the phone will use. Never run or extract the app.
    data = subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
        "--retry", "3", "--max-time", "180", url,
    ])
    digest = hashlib.sha256(data).hexdigest()
    if len(data) != ipa["size"] or ipa["digest"] != f"sha256:{digest}":
        raise ValueError("IPA size or SHA-256 disagrees with GitHub")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        plist, = (item for item in archive.infolist()
                  if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", item.filename))
        if plist.file_size > 1024 * 1024:
            raise ValueError("Unexpected Info.plist size")
        info = plistlib.loads(archive.read(plist))
    if info["CFBundleIdentifier"] != BUNDLE:
        raise ValueError("Wrong app identifier")
    for key in ("CFBundleShortVersionString", "CFBundleVersion", "MinimumOSVersion"):
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,2}", info[key]):
            raise ValueError(f"Unexpected {key}")
    return {
        "version": info["CFBundleShortVersionString"],
        "buildNumber": info["CFBundleVersion"],
        "date": release["published_at"],
        "minOSVersion": info["MinimumOSVersion"],
        "size": len(data),
        "sha256": digest,
        "downloadURL": url,
    }


def main():
    endpoint = f"repos/{REPO}/releases"
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", endpoint + "?per_page=100"
    ]))
    releases = [item for page in pages for item in page]
    stable = [item for item in releases if not item["draft"] and not item["prerelease"]]
    latest = json.loads(subprocess.check_output(["gh", "api", endpoint + "/latest"]))
    stable.sort(key=lambda r: (r["id"] == latest["id"], r["published_at"]), reverse=True)
    if not stable or stable[0]["id"] != latest["id"]:
        raise ValueError("Stable releases changed during refresh. Retry the workflow.")
    versions = [release_version(item) for item in stable]
    current = versions[0]
    app = {
        "name": "Hushwave",
        "developerName": "darknessest",
        "bundleIdentifier": BUNDLE,
        "subtitle": "Private chat on your iPhone",
        "localizedDescription": "On-device chat with TensorFold and GGUF models. Choose and download a model in the app.",
        "iconURL": ICON,
        "tintColor": "61DFCE",
        "versions": versions,
        "version": current["version"],
        "versionDate": current["date"],
        "downloadURL": current["downloadURL"],
        "size": current["size"],
    }
    source = {"name": "Hushwave", "identifier": "local.hushwave.source",
              "iconURL": ICON, "tintColor": app["tintColor"], "apps": [app]}
    Path("source.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    print(f"{len(releases)} releases, {len(versions)} stable versions. Latest: {current['version']}")


if __name__ == "__main__":
    main()
