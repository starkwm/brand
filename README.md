# brand

Logos and brand assets for Stark Software.

This repository holds the pixel-art mascots, README banners and colour palette for Stark and its projects.

## Requirements

- [Git LFS](https://git-lfs.com/) to download the PNG and GIF files
- Python 3 to regenerate the assets. The scripts use only the standard library.

After installing Git LFS, fetch the images in your checkout:

```sh
git lfs install
git lfs pull
```

## Mascots

Each mascot has an animated GIF and still PNGs. The avatars are 512 × 512 pixels, drawn on a 32 × 32 grid.

| Preview | Mascot | Animated | Still | Happy | Loop |
| --- | --- | --- | --- | --- | --- |
| <img src="assets/stark-blob-avatar.gif" width="48" alt="Stark blob"> | Stark blob | [GIF](assets/stark-blob-avatar.gif) · [transparent](assets/stark-blob-transparent.gif) | [PNG](assets/stark-blob-avatar.png) · [transparent](assets/stark-blob-transparent.png) | [PNG](assets/stark-blob-happy.png) | Bob, hop and land |
| <img src="assets/swm-avatar.gif" width="48" alt="swm"> | swm | [GIF](assets/swm-avatar.gif) · [transparent](assets/swm-transparent.gif) | [PNG](assets/swm-avatar.png) · [transparent](assets/swm-transparent.png) | [PNG](assets/swm-happy.png) | Tiles burst apart and snap back |
| <img src="assets/stags-avatar.gif" width="48" alt="stags"> | stags | [GIF](assets/stags-avatar.gif) · [transparent](assets/stags-transparent.gif) | [PNG](assets/stags-avatar.png) · [transparent](assets/stags-transparent.png) | [PNG](assets/stags-happy.png) | Tag wag |
| <img src="assets/skbd-avatar.gif" width="48" alt="skbd"> | skbd | [GIF](assets/skbd-avatar.gif) · [transparent](assets/skbd-transparent.gif) | [PNG](assets/skbd-avatar.png) · [transparent](assets/skbd-transparent.png) | [PNG](assets/skbd-happy.png) | Double key press |
| <img src="assets/sbar-avatar.gif" width="48" alt="sbar"> | sbar | [GIF](assets/sbar-avatar.gif) · [transparent](assets/sbar-transparent.gif) | [PNG](assets/sbar-avatar.png) · [transparent](assets/sbar-transparent.png) | [PNG](assets/sbar-happy.png) | Stretch and spring back |
| <img src="assets/sborders-avatar.gif" width="48" alt="sborders"> | sborders | [GIF](assets/sborders-avatar.gif) · [transparent](assets/sborders-transparent.gif) | [PNG](assets/sborders-avatar.png) · [transparent](assets/sborders-transparent.png) | [PNG](assets/sborders-happy.png) | Border focus flash |

Every loop also blinks and glances left and right, and lasts about 5 seconds. The `-avatar` files have a dark background; the `-transparent` files do not. Use the still PNGs where GIFs do not animate.

The shapes come from the Stark logo (`static/favicon.svg`) and the project avatars (`layouts/_partials/project-avatar-shape.html`) in [starkwm/website](https://github.com/starkwm/website).

### GitHub organisation picture

[stark-blob-github-avatar.png](assets/stark-blob-github-avatar.png) is a 1024 × 1024 still of the Stark blob on the dark background. It has no ground shadow, and the blob is centred so that a circular crop does not cut it off.

## README banners

Each 1200 × 520 PNG pairs a project mascot with a pixel illustration of what the project does.

| Project | Banner |
| --- | --- |
| [swm](assets/swm-banner.png) | <img src="assets/swm-banner.png" width="400" alt="swm tiling overlapping windows"> |
| [stags](assets/stags-banner.png) | <img src="assets/stags-banner.png" width="400" alt="stags selecting the second of three tags"> |
| [skbd](assets/skbd-banner.png) | <img src="assets/skbd-banner.png" width="400" alt="skbd with the Command, Shift and K keys"> |
| [sbar](assets/sbar-banner.png) | <img src="assets/sbar-banner.png" width="400" alt="sbar showing system activity, Wi-Fi and battery level"> |
| [sborders](assets/sborders-banner.png) | <img src="assets/sborders-banner.png" width="400" alt="sborders highlighting the focused window in lime"> |
| [stark-configuration](assets/stark-configuration-banner.png) | <img src="assets/stark-configuration-banner.png" width="400" alt="stark-configuration with three adjustable sliders"> |
| [stark-ipc](assets/stark-ipc-banner.png) | <img src="assets/stark-ipc-banner.png" width="400" alt="stark-ipc with two speech bubbles exchanging messages"> |
| [stark-skylight](assets/stark-skylight-banner.png) | <img src="assets/stark-skylight-banner.png" width="400" alt="stark-skylight with three desktop Spaces with the middle one selected"> |

Copy the banner into the project's `docs/` directory. This markup centres the swm banner above the README heading at half its native width:

```html
<p align="center">
    <img src="docs/swm-banner.png" alt="swm" width="600">
</p>
```

## Blood README banners

The Blood project banners are the same size, with red mascots and dripping letters.

| Project | Banner |
| --- | --- |
| [stags-blood](assets/stags-blood-banner.png) | <img src="assets/stags-blood-banner.png" width="400" alt="stags-blood with a red tag mascot, dripping letters and the second of three tags selected"> |
| [skbd-blood](assets/skbd-blood-banner.png) | <img src="assets/skbd-blood-banner.png" width="400" alt="skbd-blood with a red keyboard mascot, dripping letters and the Command, Shift and K keys"> |
| [sbar-blood](assets/sbar-blood-banner.png) | <img src="assets/sbar-blood-banner.png" width="400" alt="sbar-blood with a red bar mascot, dripping letters and a status bar showing system activity, Wi-Fi and battery level"> |
| [sborders-blood](assets/sborders-blood-banner.png) | <img src="assets/sborders-blood-banner.png" width="400" alt="sborders-blood with a red frame mascot, dripping letters and the focused window outlined in red"> |
| [stark-blood](assets/stark-blood-banner.png) | <img src="assets/stark-blood-banner.png" width="400" alt="stark-blood with a red blob, dripping letters and a blood drop between two pulse lines"> |

## Regenerating

Run the scripts from the repository root:

```sh
python3 scripts/stark_blob.py assets
python3 scripts/project_mascots.py assets
python3 scripts/readme_banners.py assets
```

- [scripts/stark_blob.py](scripts/stark_blob.py) draws the Stark blob from a hand-tuned pixel grid. It also holds the colour palette and the GIF and PNG encoders.
- [scripts/project_mascots.py](scripts/project_mascots.py) rasterises each project avatar's SVG paths for every frame, then adds hand-drawn eyes, mouths and holes. Pass project names after the output folder to render only those, for example `python3 scripts/project_mascots.py assets swm`.
- [scripts/readme_banners.py](scripts/readme_banners.py) draws the mascots, lettering and illustrations on a 300 × 130 grid. Pass any names from the two banner tables to render only those, for example `python3 scripts/readme_banners.py assets skbd stark-blood`.

To change the images, edit the grids, colours or frame sequences (`SEQ` and `seq`) in the scripts and run them again.

## Colours

| Colour | Hex |
| --- | --- |
| Lime | `#B0D953` |
| Lime highlight | `#CFEE7C` |
| Lime shadow | `#98C440` |
| Lime rim | `#749E2C` |
| Ink | `#0D1110` |
| Background | `#161C1A` |
