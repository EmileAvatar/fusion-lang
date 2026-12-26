# src/config/ - project settings

| File | What it does |
|---|---|
| `project_config.py` | Validates the project settings (every section - `[units] convert` 72.11, `[libraries] X = { folder, version }` and `[project] versionLibraries` 72.13 - see `files/fusionSettings.xml`); a missing file means all defaults (nothing written - D.227), a `Fusion.Settings` block instead of the file (58.2), a bad value is an error; `[project] fusionSettingFormat` changes the file's format |
| `settings_files.py` | The settings file in four formats (Task 31): finds it (TOML, YAML, JSON, INI), reads each into one dictionary, writes them, the master template `files/fusionSettings.xml` (`read_template` the built settings only; `not_built` / `not_built_error` - a setting decided but not built written in a file: an error naming its task, HP.8), changing format with a .bak backup |
| `settings_block.py` | A `Fusion.Settings { ... }` block first in a file (Task 58.2, D.224): read into the same dictionary a settings file gives (the name alone or `section.name`, from files/fusionSettings.xml), and blanked out of the source for the lexer |
| `settings_report.py` | `--settings` / `--diff` (Task 31.7, D.322): every template setting with the value read (or its default) and where it came from - the file, `Fusion.Settings in main.fusion`, or default; only those changed with their default; `[libraries]` as read |
| `__init__.py` | Exports `load_project_config` and the settings classes |
