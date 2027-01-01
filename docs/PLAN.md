# lipq project plan

**Working title · design draft** · [한국어](PLAN.ko.md)

**lipq is a local-first open-source tool for aligning music-video clips to vocals, correcting mouth motion in selected shots, and returning the results to a video editor.** Its first audience is independent creators assembling music videos from filmed or AI-generated clips. The CLI and desktop GUI use the same project file.

## Naming options

| Name | Fit |
| --- | --- |
| **`lipq`** | Signals mouth motion, follows `lyricq` and `reelq`, and is short enough to type repeatedly. |
| `mouthq` | Emphasizes edits to the mouth region. Its Korean pronunciation overlaps with the word for a computer mouse. |
| `vocalcutq` | Spells out the relationship between vocals and cuts, with a longer command name. |

The proposed display name is **lipq — Music Video Lip Sync**, with `lipq` for the repository and executable. An existing lip-care line also uses `LipQ`. Package availability and trademark clearance are pending. [Skin Shop LipQ](https://skinshop.co.uk/collections/skin-shop-lipq)

## Correction modes

| Mode | Use case | Behavior |
| --- | --- | --- |
| **Timing alignment** | A performance starts consistently early or late. | When the clip carries guide audio from the same version of the song, compare waveforms around the chosen placement and suggest an offset. Route silent clips, different takes, and ambiguous repeated choruses to manual anchor and frame review. Runs without a model. |
| **AI mouth correction** | The clip is silent or its mouth motion differs from the lyrics. | Recompose the selected subject's mouth region using the vocal segment, preferably from a vocal stem. Preserve source frames where the face track is lost or the mouth is obscured and flag those ranges for review. |

v0.1 handles fixed offsets. Drift correction based on two anchors is a later feature. The final mix stays fixed on the timeline. Changing placement moves the cut on the song timeline. Changing the source offset shifts both source boundaries while keeping placement and cut duration fixed. If the shifted range exceeds the available footage, prompt the user to adjust the start or duration. Use waveform confidence only for the audio alignment suggestion. Judge actual mouth motion separately against the final mix.

## Workflow for one shot

1. Load a final mix WAV, an optional vocal stem WAV, and one MP4 or MOV. Verify that the stem shares the mix's time origin or set a stem offset.
2. Select the chorus or verse on the waveform. In v0.3, import `lyricq` JSON for lyric-line markers.
3. Set source In/Out and timeline position. Review an alignment suggestion or adjust frame by frame. For a shot that needs mouth correction, process only the selected range with a supported model.
4. Compare the source and output at the same position while listening to the final mix. Check consonant attacks, sustained vowels, and vocal rests, then rerender the shot if needed.
5. Export silent corrected clips, the reference mix WAV, and a placement CSV. In an editor with an existing final mix, replace only the video. An optional review MP4 can include the corresponding mix excerpt.

Import clips from `reelq` or LTX Studio through the same media picker. `lyricq` supplies lyric positions, `reelq` supplies video, and `lipq` handles shot-level corrections. The initial integration uses local files. Review lyric timing when the markers were produced from a different mix. [lyricq](https://github.com/emotionq-labs/lyricq) · [reelq](https://github.com/emotionq-labs/reelq)

## CLI and GUI

`doctor` checks FFmpeg, encoders, and model availability. `analyze` reports a suggested offset, confidence, and warnings. `preview` renders a review clip, `approve` records a reviewed shot, and `export` packages the approved shots. The command syntax below is proposed. `--at` refers to song time and `--source-in` to clip time. A negative offset moves the source In to an earlier frame.

```bash
lipq init --mix song.wav --vocals lead.wav -o mv.lipq.json
lipq add mv.lipq.json chorus.mp4 --id chorus --at 00:01:12.400 --source-in 1.0 --duration 6.0
lipq analyze mv.lipq.json --clip chorus --json
lipq adjust mv.lipq.json --clip chorus --offset-frames -2
lipq preview mv.lipq.json --clip chorus --mode align -o review.mp4
lipq approve mv.lipq.json --clip chorus
lipq export mv.lipq.json --target capcut -o ./handoff
```

The desktop view combines a clip list, a video preview, and a selectable song waveform. Controls cover source/output comparison, frame stepping, numeric offsets, range playback, applying an alignment suggestion, and export. A supported AI backend adds subject selection, progress and cancellation, and visible tracking failures. The proposed UI languages are Korean and English.

The versioned `.lipq.json` stores relative media paths, source ranges, song positions, manual edits, applied modes, and model versions. Changing relevant media or settings after approval returns the shot to review. JSON results go to stdout and progress to stderr. Exit codes and status values distinguish environment errors, invalid inputs, and results requiring review. Inputs and existing outputs are protected by default. Rendering stages files in a job directory and moves completed files to the final destination.

## Editor handoff

| Editor | Proposed integration | Validation |
| --- | --- | --- |
| **CapCut Desktop** | v0.1 provides silent H.264 MP4 clips rendered to cut length, a reference WAV, and a placement CSV for the editor operator. Review MP4s can include the corresponding AAC audio excerpt. Use the silent render to replace a clip on an existing timeline. | Verify clip replacement on macOS first. Compare the first frame, cut duration, and final mix position before and after replacement. Check portrait rotation and duplicate audio. Add Windows to the compatibility table once verified. Evaluate automatic placement when a documented interface is available. [CapCut formats](https://www.capcut.com/resource/best-video-format-for-editing) |
| **DaVinci Resolve** | First timeline interchange target. Export `.otio` with references to rendered files, positions on the song timeline, In/Out in rendered media, and one reference audio track. | Verify import, media relinking, and cut placement in Resolve. [Blackmagic Design OTIO guide](https://documents.blackmagicdesign.com/SupportNotes/DaVinci_Resolve_18.5_New_Features_Guide.pdf#page=10) |
| **Final Cut Pro** | Add a `.fcpxml` adapter later. | Verify version, paths, and frame timing in Final Cut Pro. [Apple XML interchange guide](https://support.apple.com/guide/final-cut-pro/verdbd66ae/mac) |
| **Adobe Premiere** | Evaluate Final Cut Pro 7 XML (`xmeml`). | Test actual import into each Premiere version included in the compatibility table. [Adobe XML import](https://helpx.adobe.com/ca/premiere/desktop/organize-media/import-files/migrate-from-final-cut-pro-x.html) · [OpenTimelineIO FCP 7 adapter](https://github.com/OpenTimelineIO/otio-fcp-adapter) |

The placement CSV carries rendered filenames, **song timeline start and end**, **original source In/Out**, **rendered media In/Out**, output frame rate, and correction status. End boundaries are exclusive. A file rendered to cut length starts at frame zero in the editor, regardless of its original source In. The first timeline adapter covers basic cuts and one reference audio track. CapCut also offers built-in AI lip sync. lipq's focus is local multi-shot projects, repeatable command-line processing, and editor handoff. [CapCut AI Lip Sync](https://www.capcut.com/tools/lip-sync)

## Implementation and licensing

- `lipq-core` handles projects, timing, analysis, rendering, and export in Rust. `lipq-cli` and the Tauri 2 `lipq-gui` share this core. [Tauri prerequisites](https://v2.tauri.app/start/prerequisites/)
- Probe codecs, frame timestamps, rotation, and audio duration with `ffprobe`. Use FFmpeg for range rendering and muxing. Track source PTS, audio sample time, and output frames separately. Read VFR from frame timestamps and record the selected CFR and conversion for editor exports. Represent rates such as `24000/1001` as rationals and define frame rounding for range boundaries. Start with a system FFmpeg binary and review the chosen build and licenses before bundling. [FFmpeg licensing](https://ffmpeg.org/legal.html)
- Use a separate Python worker for model inference. The worker reports input requirements, progress, result frames, and failures to the core. Compare MuseTalk 1.5 and LatentSync first. MuseTalk directs users to review HDTF and third-party terms separately from the official code and weights. Check LatentSync's checkpoint and code terms individually. The public Wav2Lip model has commercial restrictions and is excluded from distribution candidates. Keep weights separate from the base app and offer only engines whose applicable terms have been verified. [MuseTalk commercial-use FAQ](https://github.com/TMElyralab/MuseTalk#commercial-use-faq) · [LatentSync](https://github.com/bytedance/LatentSync) · [Wav2Lip disclaimer](https://github.com/poweredbyGEN/Wav2Lip/blob/main/README.md#disclaimer)
- Propose `MIT OR Apache-2.0` for the app's own code, matching EmotionQ Labs' `lyricq` and `masterq`. Document versions, weight sources, use and redistribution terms, auxiliary models, and tested hardware in `MODELS.md`. Process user-supplied, authorized footage and audio locally. Public samples use redistributable original footage and vocals.

## Local file and process security

- Resolve project media references relative to the project directory. Media outside that directory requires direct selection or relinking by the user. Apply the same rule to the resolved target of a symlink. Keep remote URLs and playlists with external references outside the supported input scope, and limit FFmpeg and ffprobe input protocols to the local protocols required by the app. [FFmpeg protocol options](https://ffmpeg.org/ffmpeg-protocols.html#Protocol-Options)
- Have the core choose executables and arguments for FFmpeg, ffprobe, and the Python worker, then launch them directly without a shell. Prevent projects and media metadata from choosing executables or supplying arbitrary options. Limit Tauri commands exposed to the bundled UI to the operations it needs. [Rust process arguments](https://doc.rust-lang.org/std/process/struct.Command.html#method.arg) · [Tauri capabilities](https://v2.tauri.app/security/capabilities/)
- Render in a per-job temporary directory and clean up only that job's temporary files on cancellation or failure. Keep export paths within the output folder selected by the user. List verified model versions and sources, with installation as a separate user choice. Process media locally and omit full media paths from default logs.

## Milestones and acceptance criteria

| Milestone | Scope | Acceptance |
| --- | --- | --- |
| **Technical evaluation** | Before building the production CLI and GUI, correct one five- to ten-second AI-generated single-subject clip using a Korean vocal stem. Compare it against the final mix and replace one cut in CapCut. | Compare source and output at the same song position for consonants, sustained notes, and vocal rests. Record whether the cut start frame, duration, and mix position match after replacement. Check Apple Silicon and NVIDIA separately for model execution, runtime, and memory, and record the terms for code, weights, and auxiliary models. |
| **v0.1 alignment preview** | Start on Apple Silicon macOS with a shared project file, manual and assisted offsets, comparison playback, and CapCut handoff. Add Windows once media I/O and the GUI pass on-device tests. | Measure a residual error of at most one output frame on guides with known positive and negative offsets. Flag uncertain suggestions for silent and ambiguous repeated choruses. Verify rotation and duration at 24, 23.976, and 30 fps and with portrait VFR input. Test media references outside the project folder, remote URLs, output filename collisions, and cancellation cleanup. |
| **v0.2 mouth correction beta** | One validated local model for single-subject shots and selected-range rerendering. List supported platforms separately for the app and AI backend. | Compare source and output at the same position for ten representative clips in Korean and English. The proposed threshold is at least eight clips rated usable for both timing and facial naturalness by both reviewers. Record rapid rap, profiles, occlusions, and multiple subjects as separate failure cases. Complete the use and distribution review of weights and auxiliary models before releasing the engine. |
| **v0.3 timeline and batch** | Batch processing, `lyricq` JSON markers, Resolve OTIO, and subsequent XML adapters. | Imported cut positions and lengths match within one frame. Users can relink media after moving the folder. List the editor versions and platforms actually tested. |

Offer v0.1 as a timing alignment preview. Publish the first public demo of mouth correction after the v0.2 quality and licensing criteria are met, and identify the platform and model version used for the demo.

## Open-source release preparation

- The proposed repository is `emotionq-labs/lipq`. The proposed description is `Local-first music video lip sync with a CLI, desktop app, and editor handoff.` Candidate topics are `lip-sync`, `music-video`, `video-editing`, `ffmpeg`, and `tauri`.
- Follow EmotionQ Labs policy for paired English and Korean README, CONTRIBUTING, CHANGELOG, ROADMAP, and HISTORY documents. Provide CLI help and runtime messages in English. Set `develop` as the default branch and use `feature/*` pull requests with `branch-policy` and CI on supported platforms. Obtain approval for GitHub publication, repository settings, pushes, pull requests, tags, and releases.
- The first release package includes CLI and GUI downloads, Korean and English quickstarts, a short before/after demo, sample inputs, and an editor compatibility table. Publish bilingual release notes and use a release tag matching the application version.
