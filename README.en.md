# Cubase MCP

[简体中文](README.md) · **English**

Use a local MCP client to inspect MIDI and CPR files. On Windows, you can also read tracks from a running Cubase session, control transport and mixing, save a project under a new name, or export a WAV mixdown.

> **For a new installation, start in the [Cubase directory of the combined repository](https://github.com/S4kuzy0/cubase-piapro-mcp/tree/codex/piapro-split/cubase-mcp).** Development continues there. This repository preserves the source and history of standalone version 0.7.0. To edit Piapro vocal scores alongside Cubase projects, see the [two-service setup guide](https://github.com/S4kuzy0/cubase-piapro-mcp/tree/codex/piapro-split).

## Install from an existing standalone checkout

For the standard Windows x64 binary-dependency setup, use Python 3.12 and the commands below. The locked [python-rtmidi 1.5.8 distributions](https://pypi.org/project/python-rtmidi/1.5.8/#files) have a Windows x64 wheel for CPython 3.12, but not for CPython 3.13/3.14 (checked 2027-01-02). Newer Python versions may require a separately built native wheel or compiler; that installation path is not validated by the no-dependency package smoke. The package still declares Python >=3.12. The explicit binary-only policy for this dependency avoids silently falling back to a source build. All direct runtime dependencies (including lxml) are declared in the package.

```powershell
py -3.12 -m venv .venv
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $python -m pip install --only-binary=python-rtmidi .
codex mcp add cubase -- $python -I -B -X utf8 -m cubase_mcp.server
```

Start a new Codex session and call `get_capabilities` to check the version and supported formats. **You can inspect MIDI files with Cubase closed.** Give the client the path to a local MIDI file and ask it to call `inspect_project` with `include_notes=true` and `limit=10`. You should see the first ten notes and the SHA-256 hash of the source file.

## Connect to a running Cubase session

1. In loopMIDI, create `CP MCP To Cubase` and `CP MCP From Cubase`. Reserve both ports for control and use a separate input for playing instrument tracks.
2. Run `.\.venv\Scripts\python.exe scripts\install_midi_driver.py` from the repository root, then choose **Reload Scripts** in Cubase MIDI Remote. You can reuse an existing installation of the same driver and ports.
3. Call `daw_get_status` to check the windows and MIDI feedback. Then call `cubase_list_tracks` for track names, live IDs, and the list revision. The response covers the first 64 supported audio, instrument, sampler, and MIDI channels. A track index from a file cannot substitute for a live ID.

If you have multiple Cubase versions installed, set `CUBASE_PIAPRO_CUBASE_EXE` and `CUBASE_PIAPRO_CUBASE_PREFS` for the service to select the executable and preferences directory. `CUBASE_PIAPRO_STATE_DIR` points to the directory for registered templates, backups, and interprocess locks.

If you receive `NO_CUBASE_FEEDBACK`, check the ports and driver instances, try **Reload Scripts**, and read the status again. Reloading restored transport feedback in one LE 16 session. In another cold start, the ports were visible but the device instance count was zero. Confirm feedback before making changes.

## Choose a tool

| Task | Tools and usage |
| --- | --- |
| Edit standard MIDI files | Use `create_midi` for a new file. For an existing file, read its hash before using `edit_notes`, `transpose_notes`, `arrange_midi_notes`, or `set_midi_track_patch`. Write the result to a new path |
| Edit MIDI CC data | `read_midi_controller_points` and `edit_midi_controller_points` use absolute ticks. Editing points on VST parameter automation tracks in a project is currently unsupported |
| Work with live tracks | `cubase_control` operates the transport. Use `cubase_select_track` or `cubase_add_track` to select or add a track. Refresh the track list revision before writing |
| Inspect instruments and routing | `cubase_list_vst3_instruments` reads the local scan cache. `cubase_get_midi_routing` and `cubase_set_midi_routing` require explicit permission to use the UI fallback, validated on the English Cubase 14 layout |
| Mix channels | `cubase_mix_channels` adjusts volume, pan, mute, and solo in batches. `cubase_read_channel_meter` returns the latest reading and sample time |
| Manage plug-ins | `cubase_inspect_channel` reads EQ, sends, and plug-in parameters. `cubase_set_channel_parameter` rechecks the object identity and previous value before writing. Use `cubase_list_slot_plugins` and `cubase_load_slot_plugin` to browse and load plug-ins for a slot |

Available DirectAccess parameters depend on the objects exposed by the host and plug-in. The [project notes](docs/project-memory.md) distinguish the driver contract tests from checks performed with live plug-ins.

## Import MIDI into a project copy

- **Import and save a copy.** Get the MIDI file's SHA-256 with `inspect_project`. Pass the current project and a new CPR output path to `cubase_import_midi_native`. The tool reads back note starts, lengths, pitches, velocities, and channels from the new project. For Save As alone, use `cubase_save_project_as`. Native import and Save As were tested on project copies in Cubase LE 16 with the English UI. CPR readback is limited to recognized RIF2 layouts.
- **Export a mixdown.** Stop the transport and check that the export dialog shows Stereo Out, WAV, the project's Mixdown directory, and Always Ask. Explicitly enable the dialog fallback for `cubase_export_project_wav`. It changes the event selection, locators, and export filename, then exports from the project start to the right edge of all selected events. It checks the WAV header and frame count. Supply `expected_duration_seconds` to verify the duration as well.

## Find your way around the standalone source

| Task | Where to look |
| --- | --- |
| Trace an MCP call | The [source launcher](run_server.py) loads the [tool definitions](src/cubase_mcp/server.py). [pyproject.toml](pyproject.toml) defines the installed command |
| Troubleshoot host communication | The [installer](scripts/install_midi_driver.py) writes the [MIDI Remote driver](src/cubase_mcp/assets/LocalStudio_CubasePiaproMCP.js). The [Python bridge](src/cubase_mcp/live_midi.py) handles ports and feedback |
| Register a local CPR template | The [registration script](scripts/install_project_template.py) needs the source path, SHA-256, and a new template ID. Before specifying `--standalone-no-external-media`, verify in Cubase that the project has no external audio or video references |
| Create a MIDI Loop or review test results | [MIDI Loop workflow](docs/cubase-midi-loop-workflow.md) · [Track query regression notes](docs/crash-regression.md) · [Related projects](docs/comparison.md) |

The [test suite](tests/) covers file operations, project copies, host safeguards, and the driver. Activate a development virtual environment at the repository root, install the test dependencies from [requirements.lock](requirements.lock), and run the suite.

```powershell
python -m pip install --only-binary=python-rtmidi -r requirements.lock
python -m pytest -q tests
```

The [driver test](tests/test_driver_contract.py) runs a simulated host in Node.js and skips if it cannot find `node`. Check the actual connection in Cubase separately.

## License

Original code is licensed under [MIT + NO CLAUDE (MITNC-1.0)](LICENSE). The bundled CubaseTools parser components retain their MIT license. Other dependencies keep their own terms, as detailed in the [third-party notices](THIRD_PARTY_NOTICES.md). This repository does not distribute Cubase, commercial plug-ins, or user project templates.

## Offline maintenance smoke gate

Run `python -B tests/run_offline_smoke.py` from the checkout (or use its absolute path from another working directory). Python 3.12+ only; no dependency installation, DAW, live MIDI, music/media or user-library access. The suite creates plain synthetic byte records in isolated temporary recovery state, exercising historical backups beyond the 100-receipt display cap and rejecting wrong targets, stale hashes and tampered copies.

The smoke uses explicit process-local MCP exception shims; it is not a server/runtime or real DAW compatibility test. The single `.github/workflows/offline-smoke.yml` workflow runs the same command on Linux and Windows with read-only repository permissions. A nonzero status (including failed discovery or incorrect source imports) fails CI. The full project test suite still requires the dependencies specified in `pyproject.toml` and appropriate hardware/manual setup; this gate is deliberately separate and makes no live-operation claims.

The offline smoke also validates direct runtime imports against declared package dependencies, not just
the development lock file. A wheel produced and installed with `--no-deps` is only a package integrity
check; the real MCP launch and desktop tools require their declared runtime dependencies.

For an already-built local wheel, run the reusable artifact check:

    python -B tests/check_wheel_install.py path/to/cubase_mcp.whl

Use the declared Python 3.12+ and an existing pip. The verifier checks ZIP/RECORD integrity and
the dependency metadata, installs only the supplied wheel  into a fresh temporary target with
`--no-deps --no-index`, then validates the installed source and pure-function/console-entrypoint
metadata. The actual MCP server, DAW, device and audio operations remain untested here.
