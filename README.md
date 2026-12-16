# Hushwave for LiveContainer

On-device chat for iPhone running iOS 17 or later. Choose a TensorFold or GGUF model inside Hushwave. Model weights download separately.

[Download the latest IPA](https://github.com/darknessest/hushwave-livecontainer/releases/latest/download/Hushwave.ipa) · [Releases and corresponding source](https://github.com/darknessest/hushwave-livecontainer/releases)

Hushwave is an independent build of [TensorFold for iPhone](https://github.com/ThinkOffApp/tensorfold-iphone). Each release includes the app and engine source in **Hushwave-source.zip**, with the AGPL-3.0-only app license, TensorFold notices, third-party acknowledgements and build instructions.

## Add the source once

In LiveContainer, open **Sources → +** and paste this URL.

```text
https://raw.githubusercontent.com/darknessest/hushwave-livecontainer/main/source.json
```

Open **Hushwave** and tap **Install**. If Hushwave is already installed, choose **Replace** and keep your existing data folder. Refresh Sources to see updates. LiveContainer asks you to install each update.

## Publish an update

The feed changes when the owner merges the generated `source.json` into `main`. Publishing a release alone leaves the feed unchanged. Keep your existing LiveContainer source URL.

1. From the owner account, publish the scanned IPA and matching source with a new tag, version and build number. Use the latest `main` for the tag. For example, from the release folder with `TAG` set to the new version tag, run

   ```sh
   gh release create "$TAG" --repo darknessest/hushwave-livecontainer --target main --latest \
     --title "Hushwave $TAG" --notes "Install Hushwave.ipa in LiveContainer." \
     Hushwave.ipa Hushwave-source.zip Install.md Verification.md SHA256SUMS
   ```

2. From a clean distribution checkout, prepare the catalog on a new branch. Use the same steps after a withdrawal, choosing a fresh branch name.

   ```sh
   git fetch origin main
   git switch -c "feed/$TAG" origin/main
   python3 source.py
   python3 source.py --check
   git diff -- source.json
   ```

3. Review the version, URL, size and SHA-256 against the intended build. Commit only `source.json`, push the branch to this repository, then open a pull request into `main` and merge it as **darknessest**. The merge publishes exactly the reviewed file.

The generator includes all stable releases with GitHub’s latest first. It verifies the owner of the release and both required uploads, the IPA size and digest, and the embedded app identifier. It reads version, build and minimum iOS from the IPA. Removing the last stable release produces an empty catalog with the same source icon. Fix incomplete releases before regenerating.

## Verification and cost controls

Only a same-repository pull request merged into `main` by the owner can start the verification job. GitHub may show a skipped entry for other closures. The check compares the merged catalog with public releases. It cannot change the feed or roll back a bad merge. If it fails, correct the release or merge a corrected catalog.

The workflow uses a standard Ubuntu runner in this public repository, a read-only token and a ten-minute timeout. It has no scheduled, release, push or manual trigger, external actions, caches or artifact uploads. [GitHub’s Actions billing guide](https://docs.github.com/en/billing/concepts/product-billing/github-actions) describes free public runners. Keep the repository public and review workflow changes carefully before merging.
