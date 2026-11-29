# Stage 02 — audition pool
Date: 2026-11-29. Code: c27aaa98f000f06fbd75cd10d858a6f300ae2d9a.

Owner feedback on 01: highly natural, but perceived as elderly. Original 01 preserved. Generated 02–06 with OmniVoice 0.2.1, CPU, offline cached weights; actual process exited 0. All six files are local PCM mono WAV, 24 kHz, 5.2 seconds. Unit tests 5/5 PASS. Profiles 05 and 06 use very high pitch and different seeds; actual perceived age and voice quality must be judged by the owner. OmniVoice instruction tags cannot specify arbitrary acting styles; the freeform descriptions are reserved for VoxCPM, not interpreted by OmniVoice. No voice selected or events regenerated yet.

Local audition directory: D:\Clementine-Voice\project\local\auditions\omni. Play an individual sample with `py -3.11 voice_lab.py listen --engine omni --profile 05` from the project directory. Regenerate missing candidates with `voice_lab.py audition --engine omni --device cpu --missing-only` in the isolated AI environment. Generated audio and model weights remain uncommitted.
