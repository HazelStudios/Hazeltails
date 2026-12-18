# Hazeltails

A 2D pixel art platformer about Hazel. Made with Python and pygame by Eduardo Romano and Filipe Viseu for the course Videogame Programming Topics at University of Aveiro.

- **Download for Windows:** [HazeltailsSetup.exe](https://github.com/HazelStudios/Hazeltails/releases/latest/download/HazeltailsSetup.exe)
- **Download for Linux (x86_64):** [Hazeltails-x86_64.AppImage](https://github.com/HazelStudios/Hazeltails/releases/latest/download/Hazeltails-x86_64.AppImage)
- **Download for macOS (Apple Silicon):** [Hazeltails.dmg](https://github.com/HazelStudios/Hazeltails/releases/latest/download/Hazeltails.dmg)
- **Web page:** https://hazelstudios.github.io/Hazeltails-web-page/

## Install on Linux and macOS

- **Linux:** make the file executable with `chmod +x Hazeltails-x86_64.AppImage`, then open it. Requires Ubuntu 22.04, Debian 12, Fedora 36 or newer, or another distribution with glibc 2.35 or newer.
- **macOS:** open the disk image and drag Hazeltails to Applications. The app is not signed by an Apple developer account, so macOS blocks it the first time you open it. To allow it, go to System Settings > Privacy & Security and choose "Open Anyway". To play with a friend, also allow access to the local network when macOS asks.

## Run from source

Requires Python 3.13.

```
python -m venv venv
venv\Scripts\activate      # Linux and macOS: source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Credits

Characters and art direction by us. Pixel art made from our own sketches and ideas with the help of AI tools (Gemini and Claude). Music and sound effects made with Claude.

## License

Hazeltails is free to download and play. You may modify it and build on it if you credit us, but not sell it or use it commercially, modified or not.

- Code: [PolyForm Noncommercial 1.0.0](LICENSE)
- Art, audio and levels: [CC BY-NC-SA 4.0](LICENSE-ASSETS)
- Libraries and font: [third-party notices](THIRD_PARTY_NOTICES.md)
