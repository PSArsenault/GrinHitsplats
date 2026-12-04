# Release channels

GrinHitsplats targets WoW Forever 1.60.1. The public project uses GitHub Actions for packaging and CurseForge project 1850720 for distribution. Keep CurseForge’s separate packager off. Store the CurseForge author token only in the repository’s `CF_API_TOKEN` Actions secret.

1. Follow the moderation review in [AGENTS.md](AGENTS.md) before publishing. Update the newest entry in [CHANGELOG.md](CHANGELOG.md) with the changes players will receive.
2. Validate with `python -m pip install lupa==2.6`, `python test_hits.py`, and `python release.py --ref beta`. Inspect the built ZIP. The game folder inside it must be named `GrinHits`.
3. Push a reviewed addon change to `alpha` or `beta` to publish that channel. The prerelease suffix uses the number of commits touching the runtime. A retry of the same revision produces the same version. Check the publisher’s result and the portal before retrying any upload whose response was lost.
4. The `main` branch validates. To promote to stable, set the intended base version in the TOC, merge to main, then push its matching `vX.Y.Z` tag. GitHub prereleases use tags without the stable `v` prefix.
5. Check the uploaded file’s type, game version and moderation status on CurseForge. Public visibility may follow moderator approval.
