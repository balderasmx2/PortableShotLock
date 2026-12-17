# Portable ShotLock

Can we cut these shots together? Investigate a disappearing costume detail and a partly hidden prop with Perplexity Portable Computer Local. The desk shows the evidence behind each recommendation. Frame zero is the first decoded image.

## Set up on Linux

Use Python 3.11–3.13 with venv, FFmpeg 6+ including ffprobe and signalstats, Chromium and Perplexity Portable Computer Local. The GB10 test used ARM64, Python 3.13.12, OpenCV 4.13, NumPy 2.4.4 and FFmpeg 6.1.1. Install packages before going offline. Run from the repository root.

    python3 -m venv .venv
    .venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
    chmod +x go
    .venv/bin/python -B -m unittest -q
    .venv/bin/python -B demo.py

For a prepared offline Python with compatible packages, replace the first two commands with
`python3 -m venv --system-site-packages --without-pip .venv`. This is the tested installation path. Fresh package downloads were not tested.

## Run the investigation

1. In Perplexity Local, use the on-device vision-capable 27B model. Keep cloud models, connectors and search disabled for the investigation. The CLI checks the loopback OpenAI-compatible service at http://127.0.0.1:18080/v1/models for `qwen38-27b-dflash2-20260824`. For another compatible local ID set SHOTLOCK_MODEL in the CLI environment. There is no remote fallback. The desk and unit tests work without the model.
2. Open the printed file URI in Chromium if it did not open automatically. Drag **Drag brief to Local** into a new Portable Computer Local task and send it. Alternatively expand the task instructions. Grant access only to the intended local checkout if prompted. The browser never auto-submits a task.
3. The agent chooses tools and follow-ups. Expand **Investigation log** to watch. The final recommendation appears there automatically. One review locks the case. Run demo.py again for a fresh investigation. A failed comparison can be retried and remains in the trace.
4. Click a thumbnail, step through the neighboring frames, compare pins and label the evidence. Export review downloads operator labels. Agent events are saved separately in runs/CASE/events.jsonl. No tool can grant production clearance.

## Tool reference

Replace CASE with the printed continuity ID. These are options for the local agent, not a required sequence.

    ./go CASE
    ./go CASE timing swatches
    ./go CASE wardrobe prop
    ./go CASE wardrobe-wide prop-wide
    ./go CASE custom-V01:17-V01:18-V01:31
    ./go CASE review needs_review "Source IDs, intervals, uncertainty and next steps"

Use hold only for a demonstrated blocker. The exercise requires at least one successful visual call per subject. Generic cases require a successful custom comparison. The checker validates successful calls, not the truth of a written report. Vision descriptions are fallible. Full and cropped views use the same model.

## Check the fixture after the review

Two 48-frame illustrated takes at 24 fps are generated locally. V01 loses its star from F18 through F30, returning at F31 on the same side. A sign hides the neck F33–45. The red cap returns at F46. Compare V01 F47 with V02 F0 before deciding whether continuous action is plausible. Both repeat F12. The preview color test counts at least 100 pixels within fixed exercise regions. It cannot identify an object or prove its removal.

## Your own material

    .venv/bin/python -B demo.py /absolute/path/take1.mov /absolute/path/take2.mp4

Use trusted local MP4, MOV or MKV clips with three or more frames each. Use short clips under ten minutes and 24,000 frames. Local previews use space for every frame. No audio analysis. Pin your own references, then ask Local to use custom views with valid source IDs and frame numbers. The two named subjects and color regions only apply to the built-in demo. No automatic identity tracking or inference of edit intent. Exact repeats use decoded frame hashes. Near repeats and cuts are screening heuristics.

## Privacy and reproducibility

Each run has a trace.json with source hashes and commands, metrics.json, preview hashes, review.json, local JPEGs and an event feed after the first agent command. Integrity checks detect accidental changes, not malicious rewriting of the entire folder. Only open locally generated trusted desks. Never publish runs, private media, transcripts or generated output. The included demonstration uses original drawing code and no downloaded footage. No keys required. License in LICENSE.

## Desktop workflow

After setup run `/usr/bin/python3 -I -B launch.py --install` once on Linux with Zenity. This writes a user application shortcut only. Open **Portable ShotLock** from Applications. Choose **Open footage** for your own files, **Try demo** for a fresh exercise or **Recent cases** to reopen a review. You can also launch with `/usr/bin/python3 -I -B launch.py`.

Place Perplexity Local next to the desk. Optionally pin up to three frames in edit order. Drag the mint button to the Local input and send. This transfers task text, including local project path, case ID and optional frame references. It does not send media or submit a message automatically. If the input does not accept drops, expand the task instructions. Each live comparison adds a clickable frame group. Open it to inspect adjacent frames. Once reviewed, use Read production recommendation. A review is not a release.

The ingest stage uses the project environment and computes the exercise color spans. The agent CLI now runs /usr/bin/python3 -I -S and /usr/bin/ffmpeg without Conda, NumPy or OpenCV. It reads the prepared swatches and builds vision panels on request. Portable Computer may still request permission. Use newly prepared cases for new investigations. Never edit a locked case to rerun it.

The desk flags some conflicting English descriptions of bottle visibility in the exercise. Select Inspect to see the exact frame and its neighbors. This compares caption wording only. It cannot establish object state, and no warning does not mean the views agree.
