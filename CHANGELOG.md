# Changelog

## 1.1.8

- Build Apple Silicon packages on the documented macOS 26 ARM64 runner.

## 1.1.7

- Build Apple Silicon packages on the macOS 14 ARM64 runner.

## 1.1.6

- Use Inno Setup 6's supported output-directory switch for the Windows setup build.

## 1.1.5

- Force the Windows installer output directory and verify the setup executable is staged for release.

## 1.1.4

- Include the Windows setup executable in the public GitHub release assets.

## 1.1.3

- Resolve Windows installer inputs and output relative to the packaging script directory.

## 1.1.2

- Make Windows installer compiler discovery explicit and fail clearly if Inno Setup does not compile the setup package.

## 1.1.1

- Correctly render nested font sizes, text colors, backgrounds, and alignment without exposing formatting markers.
- Permit the editor's validated inline style attributes under its restrictive desktop Content Security Policy.
- Keep empty formatting selections out of saved `.note` text.
- Remove table insertion and table rendering from Note Editor documents.
- Improve portrait PDF output, retain print colors, and remove the preview focus ring from exported pages.
- Add branded application icons, Windows setup, macOS disk images for Apple Silicon and Intel, and Linux desktop registration.
- Add regression checks for formatting, safe rendering, Content Security Policy, and PDF print rules.

## 1.1.0

- Add text colors, backgrounds, font sizes, alignment, Save As, and English/French/Italian desktop UI.
- Build Windows, macOS Apple Silicon, and Linux application releases.
