# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/).

## [v0.4] - 2026-12-05
### Fixes
- Ground transitions (e.g. between gravel and earth in caves) are blended softly again instead of ending in a hard, straight tile edge. The 14 ground masks are now 256x256 like the ground textures (#5).
- Russian textures were shown in the end sequence of the German and English version (#7).

### Added
- Dependency on the mod [EnginePatch](https://github.com/DigglesMods/EnginePatch). With the option for the ground textures, it lets the game blend the full 256x256 pixels of a ground tile. `Diggles.exe` is not changed.
- This changelog and a release workflow.

### Compatibility
- Needs the mod EnginePatch 1.0 or later.
- Needs DigglesModManager 1.4 or later. The config.json declares it (`modManagerVersion`), DigglesModManager 1.5 or later checks it.

## [v0.3] - 2020-12-15
### Fixes
- The icons in the gnome info screen were too big in the GOG and Steam version of the game.

## [v0.2] - 2020-10-06
### Added
- English textures.
- English as language option in the mod settings (preselected).

### Fixes
- The colors of the items in the inventory statistics of the gnomes were not set.

### Compatibility
- Only compatible with DigglesModManager 1.2.0 or later.

## [v0.1] - 2019-09-26
### Added
- All textures of the game are replaced with HD textures.

### Compatibility
- Only compatible with DigglesModManager 1.2.0 or later.
- Beta: the mod can cause game crashes or other errors.
