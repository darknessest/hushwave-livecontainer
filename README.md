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

Use a new release tag and increase the app version and build number. Attach the scanned IPA and matching source archive to a draft **in this repository**, then publish it as the latest stable release. For example, from a release folder with a new tag in `TAG`, run

```sh
gh release create "$TAG" --repo darknessest/hushwave-livecontainer --target main --latest \
  --title "Hushwave $TAG" --notes "Install Hushwave.ipa in LiveContainer." \
  Hushwave.ipa Hushwave-source.zip Install.md Verification.md SHA256SUMS
```

The publishing workflow reads every stable release, puts GitHub’s latest first and commits the feed to main. It checks each IPA’s size, SHA-256 and embedded app identifier and reads the version, build and iOS minimum directly from the IPA. Drafts and prereleases stay out. Use a new tag for each build so old links keep working.

Withdrawing all stable releases clears the listing and keeps the source icon. If a stable release is missing either required file or an IPA fails verification, the workflow leaves the previous feed in place. Correct the release, then run **Actions → LiveContainer source → Run workflow** on `main`. The workflow uses GitHub’s temporary repository token. A release uploaded elsewhere will not trigger it.

**Scheduled source refresh** checks every six hours for missed events. [GitHub can pause scheduled workflows](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows) after 60 days of inactivity. The release and manual triggers run independently. If you withdraw a release whose tag predates the workflow while the schedule is paused, run **LiveContainer source** manually on `main` to remove its link. Re-enable **Scheduled source refresh** in Actions to resume periodic checks.
