# GrinSplats

GrinSplats displays damage, healing, and avoided attacks as pixel-art hitsplats in World of Warcraft: Forever. Open **Settings → AddOns → GrinSplats** or type **/grinhits**.

| Your character | Friendly unit | Enemy |
| --- | --- | --- |
| ![Incoming hits on the player portrait](media/player-portrait.png) | ![A critical hit on a friendly unit](media/critical-hit.png) | ![Damage and an avoided attack on an enemy](media/enemy-hits.png) |

Choose a style, adjust normal and critical sizes independently, and pick colors for each spell school and the critical border. Four overlapping hits form a compact cluster. Critical hits draw in front. Avoided hits can display the outcome or a blue zero.

| Shaded (default) | Stepped | Starburst | Round |
| --- | --- | --- | --- |
| ![Shaded](media/style-shaded.png) | ![Stepped](media/style-stepped.png) | ![Starburst](media/style-starburst.png) | ![Round](media/style-round.png) |

## Visibility

Enemy and friendly hits follow visible nameplates. Incoming hits and heals can appear on your portrait or personal nameplate. Choose solo, party and raid independently, and optionally keep Blizzard or addon scrolling combat text alongside hitsplats. New installations enable solo play. Use **Replay sample** in settings to compare styles, or **Test once** to preview your current settings on nearby units.

**Only my outgoing damage** is experimental. Forever reports the recipient of a hit. The addon matches swings, harmful casts, and Shadow Word: Pain ticks to your actions. Simultaneous attacks on shared targets can be missed or misattributed. Final hits can finish fading at the last readable nameplate position when the client allows it.

## Installation and feedback

Install via CurseForge or extract the release ZIP into the Forever client's `Interface/AddOns` directory. The folder is named `GrinHits` for compatibility with previous settings. Use `/grinsplats` or `/grinhits` to open the controls.

Include the addon version, group mode, and experimental-filter setting in a bug report. [Report an issue](https://github.com/PSArsenault/GrinSplats/issues) · [Full changelog](CHANGELOG.md) · [CurseForge project](https://www.curseforge.com/wow/addons/grinsplats)

## Report a problem or request help

Use the [issue forms](https://github.com/PSArsenault/GrinSplats/issues/new/choose) for bugs, feature requests and questions. See [support guidance](.github/SUPPORT.md) for details and privacy precautions. CurseForge comments are for casual feedback.

## Name and command compatibility

Formerly GrinHitsplats. Use `/grinsplats` to open settings. `/grinhitsplats` and `/grinhits` remain aliases. The internal `GrinHits` folder and saved settings identifiers are retained for upgrades.
