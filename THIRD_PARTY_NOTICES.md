# Third-party notices

Hazeltails uses the work of others. Each item keeps its own license, and the licenses of Hazeltails do not apply to it.

| Component | License | Source |
|---|---|---|
| pygame 2.6.1 | LGPL-2.1, full text in `LGPL-2.1.txt` (next to this file, or `installer/` in the repository) | https://github.com/pygame/pygame |
| SDL2, SDL2_image, SDL2_mixer, SDL2_ttf | zlib | https://github.com/libsdl-org |
| Python | PSF License | https://docs.python.org/3/license.html |
| PyInstaller bootloader (downloaded versions only) | GPL-2.0 with an exception that allows any license for the bundled program | https://pyinstaller.org/en/stable/license.html |
| Press Start 2P font | SIL Open Font License 1.1, full text in `assets/fonts/OFL.txt` (inside `_internal` in the Windows and Linux versions, `Contents/Resources` in the macOS app) | https://fonts.google.com/specimen/Press+Start+2P |
| AppImage runtime (Linux version only) | MIT, and it includes other libraries under their own licenses | https://github.com/AppImage/type2-runtime |

The downloaded game also includes the libraries that come with Python, such as OpenSSL (Apache-2.0) and libffi (MIT). The pygame package also includes other libraries used by SDL2, such as FreeType, libjpeg, libpng, libtiff, libwebp, zlib, libogg, libopus, opusfile, libmodplug and PortMidi, each under its own license.

To use Hazeltails with a modified pygame, run it from source or build it again with the steps in `.github/workflows/release.yml`: https://github.com/HazelStudios/Hazeltails
