# Digital packs (X4) - wallpapers + phone icon packs: Ranta, Plink, Gloamrun
Status: READY v1.0.0 (assets only). Nothing uploaded, no account made: the OWNER uploads on launch day (itch B1, BOOTH B3).
Overview image: contact_sheet_digital.jpg. Per IP check: <ip>/check_<ip>.jpg (UI safe zones, icons at real 60 px, home-screen mock).

| per IP | files | spec |
|---|---|---|
| phone wallpapers x3 | <ip>/wallpapers/*_phone_*_1170x2532.png | iPhone 12-16 size; lock-screen clock zone 8-27 % and bottom 12 % kept clear |
| story wallpaper x1 | *_story_*_1080x1920.png | top 14 % / bottom 20 % kept clear |
| desktop wallpapers x2 | *_desktop_*_1920x1080.png | taskbar + icon column kept quiet |
| app icons x13 + avatar | <ip>/icons/*.png | 1024x1024 full-bleed square (OS masks the corners); glyph + character inside the central 80 % |
| store downloads | dist/<ip>_wallpaper_icon_pack_v1.0.0.zip, dist/lanternfold_3_pack_bundle_v1.0.0.zip | include README_how_to_use.txt (EN/JA how-to + personal-use licence) |
| store texts | <ip>/STORE.md (copies: launch_kit/itch/, launch_kit/booth/ <ip>_DIGITAL_STORE.md) | title, EN/JA description, tags, price |

Build (updatable product, CONTENT_VERSIONING.md): see product.json. `--preset max` adds 1290x2796 phone + 2560x1440 / 3840x2160 desktop.
Code: digilib.py (gradients, glows, stars, paper-lantern easter egg, 13 cairo icon glyphs, safe-zone overlay, contact sheets),
<ip>/make_digital.py (each IP's canonical drawing code only; Gloamrun needs TheHush cloned next to TremenVR), check.py, package.py.
Gloamrun: the train and the Long Back are engine-canvas drawings scaled by k (crisp up to k=1; slight upscale only on the max 4K desktop).
