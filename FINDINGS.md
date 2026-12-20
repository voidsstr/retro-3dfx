# retro-3dfx — Running Findings Log

Living log of important, hard-won findings for the 3dfx Voodoo3 (.124) driver work.
Append new findings as they're uncovered; keep newest-first within each section.
Detailed narratives live in `D3D-DRIVER-PLAN.md`; this file is the quick index of
"things that cost us time and we must not forget."

Target box: **.124** = "ADMIN", XP SP3, active Windows on **D:**, C: is a Win98
FAT volume. Autologs in as voidsstr/password.
**As of 2026-08-11 .124 holds an NVIDIA GeForce2 GTS, NOT a Voodoo3** — see the
top entry. The Voodoo3 (`PCI\VEN_121A&DEV_0005&SUBSYS_1037121A&REV_01`) was
physically removed and its whole stack purged; this lane has no hardware behind
it until a Voodoo card goes back in.

---

### 2026-12-20 (08:45) - V5 6000 (clean-room lane): h5 Glide TRILIST passes the first half of its gate; a DOOM 3 frame "beyond the spread" was a reference run that caught another moment

- **The gate** (retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1220/trilist/README.md`, part 1):
  candidate `63ef9874` (fork `retro3dfx-094g-trilist` `4fcb241`) staged beside each game, one clean
  cfg 5 boot, ICD 0.1.100. DOOM 3 640x480x32 12.1 / 12.1 off against 12.3 / 12.2 on; Quake II
  1024x768x32 173.5 / 173.3 / 173.5 against 172.2 / 173.5 / 173.9. Neither title is bound by the
  triangle path, so neither gains RtCW's 2.3 %, and neither loses. Quake II's pictures: no pixel
  above the threshold in any pair.
- **Look before calling a frame changed.** `cmp_tl.py` flagged DOOM 3 frames 3 and 4: the largest
  off-against-on difference (12.4 %, 15.3 %) exceeded the largest off-against-off one (9.9 %,
  14.2 %). The contact sheets (`gate/look_d3_f*.png`, `gate/tl_sheet.py`) show frame 4's outlier is
  a REFERENCE run that captured a different moment (12.5-15.3 % from every run, while the other five
  agree within 1.3-4.4 %), and frame 3's lit-door flicker varies alike in both arms. With DOOM 3's
  run-to-run spread of 10-14 %, a few tenths of a percent past it is no signal; list all the pairs,
  and see which run is the odd one.
- **Still to gate:** Counter-Strike 1.6 (our ICD) and System Shock 2 through ddglide, which sends
  `GR_TRIANGLES` arrays in window coordinates too (`ddg_dev.c`). TRILIST stays a candidate until
  they pass.

### 2026-12-20 (08:00) - V5 6000 (clean-room lane): ICD strips and the ICD cull leave RtCW where it was; strips can change pixels by rounding

- **What a triangle costs to send** (glidelab tris, `.124`, our h5 Glide 094 C). With RtCW's vertex
  (9 words), one `grDrawTriangle` a call and a 256-triangle `GR_TRIANGLES` list both write about
  230 MB/s into the FIFO, 0.486 us a triangle: the per-call work hides under the bus. Strips of 2
  send 74 bytes a triangle at the same 230 MB/s. From strips of 4 up the rate stops at the chip's
  setup, 3.78 M triangles/s, on one chip and on four (in SLI every chip sets up every triangle).
- **But in the game neither lever pays.** ICD 0.1.102-strips1 (`RETROGL_STRIPS`) sent 30 % of
  RtCW's listed triangles as strips, about 17 % fewer bytes, and RtCW stayed at 100.1 against 100.2
  fps (Quake III -0.7 %). The earlier ICD cull dropped 29.6 % of the triangles and changed nothing
  either, because Glide's own cull test was already cheap. So in RtCW the bytes are not the whole
  cost. The strips split the lists into many short calls (378,095 Glide calls for those
  triangles), and that is the likeliest place their saving went. The h5 Glide TRILIST candidate,
  which packs five list triangles to a packet with the same calls, did gain +2.3 %. Price the
  work per call before sending fewer of anything.
- **A strip changes the setup's rounding.** Every triangle in a strip is a rotation of the one
  the list sent (same vertices, same winding), and 3 pixels of a 1024x768x32 frame came out 2 LSB
  apart in one channel. "The table is installed only at smooth shading, so a rotation cannot show"
  was wrong. It is true for which vertex colours a flat-shaded triangle, and false for rounding.
  Judge a strips change with a rounding tolerance, not pixel identity.
- **A frozen demo still flips.** Two `fbshot --clut` captures of one frozen Quake III frame differ
  in 13-18 rows, so a whole-frame md5 can never match between two runs. Compare only the rows each
  label's own two captures agree on (`perf_1220/trilist/framecmp.py`).
- **No AGP command FIFO on the 6000.** The h5 Glide can put its command FIFO in host memory (`FX_GLIDE_BUMP`
  -> `hwcInitAGPFifo` -> `HWCEXT_GETAGPINFO`), which would stop the CPU stalling on bus writes. 3dfx
  never shipped it on Windows 2000/XP (`AFIFO=0` in the H5 sources), and the 6000's chips sit
  behind a PCI-PCI bridge. Not worth a box hang to try.
- Tables: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1220/{tris,strips}/README.md`.

### 2026-12-20 (07:30) - V5 6000 (clean-room lane): our Glide 2 translator beats AmigaMerlin's in Unreal Gold and ties it in Deus Ex; Deus Ex's intro timedemo varies by +-4 % on one boot

- **Result (queue H8).** One clean cfg 5 boot on `.124` (4 chips, 16 bpp, no AA), timed by each
  engine's own TimeDemo. The arms alternated ours, AmigaMerlin, ours, AmigaMerlin, with
  `glide2x.dll` staged beside each game, and every cell's log names the DLL that ran.
  - **Unreal Gold 226, castle flyby.** Our g2on3 ran 180.25 fps at 1024x768 against AmigaMerlin's
    translator at 175.6 (+2.6 %), and 207.25 against 200.2 at 640x480 (+3.5 %). The arms never
    overlap: our slowest run is 4.3 fps above AmigaMerlin's fastest.
  - **Deus Ex 1.112fm, intro.** Ours 134.2, AmigaMerlin 134.4: a tie. AmigaMerlin peaks higher in
    the lightest frames (366-375 fps against 334-339), which barely moves a 130 s average.
- **Deus Ex needs four runs an arm.** Both arms spread 129.5-140.3 fps on the same boot, ten
  times the difference between them, so one Deus Ex cell cannot resolve a change under about
  8 %. Unreal Gold's flyby repeats within 0.3 fps.
- **The flyby cycle's real time is not fixed.** Under Wine it was 51.9 s. On the V5 6000 it was
  48.1-48.9 s at 175-182 fps and 42.7-44.1 s at 200-211 fps, and a faster arm drew more frames a
  cycle. Size waits from the hardware figures. Each cycle's fps is the engine's own frame count
  over its own clock, so the comparison stands.
- Tables: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1220/ue1_timedemo/README.md`.

### 2026-12-20 (06:00) - Unreal engine 1 saves its ini as UTF-16 once one character is non-ASCII; tools that edit it as latin-1 bytes break the game (fleet favourites agent + V5 bench)

- **What happened.** H8's first Unreal Gold cell on `.124` sat at the game's first-run "Video
  Configuration" wizard. The game had saved `Unreal.ini` as UTF-16LE with a BOM. The favourites
  agent had put latin-1 internet server names in it (`\xff Tom's \xff Sniper Deathmatch`), and
  the UTF-16 save held no other non-ASCII character, so one latin-1 character is enough. The
  engine behaviour is MEASURED. The cause is INFERRED: its round-trip test casts each character
  through a signed `char`.
- **The damage.** The agent then read the file as latin-1 and split it with `str.splitlines()`,
  which breaks `0D 00 0A 00` twice. It re-joined the pieces with CR LF (`0D 0A 00 0D 0A 00`) and
  appended its own section in ASCII. Windows' profile API (GAMERES, `FLEETRES.EXE -ini`) then read
  the damaged file as ANSI and appended another ASCII section. On a CLEAN UTF-16 file the same API
  edits it as UTF-16; that was measured on `.124`/XP with a scratch ini.
- **Proof.** The fingerprint the agent staged for FAVAPPLY, `21458:57fa17a2`, is exactly the clean
  UTF-16 save reconstructed from the damaged file.
- **Fixed** in retro-agent `scripts/gameindex/cfgtext.py`:
  - the BOM picks the codec, and the file is written back in that codec;
  - a damaged ("mixed") file is refused loudly;
  - UE1 favourites labels are ASCII-only.
  The V5 bench uses the same codec for its UE1 ini and `User.ini` edits. Tests:
  `tests/python/test_ue1_utf16_ini.py`.
- **Rule.** Treat any Unreal-engine ini as possibly UTF-16. Look at the first two bytes before
  editing it as text, and never write one back through `splitlines()` on latin-1.

### 2026-12-20 (05:00) - V5 6000 (clean-room lane): our Glide 2 translator holds under 2x/4x/8x AA; UE1's own timedemos give Unreal Gold and Deus Ex a benchmark

**g2on3 under plain multi-chip AA (queue H7, `.124`, one AA setting per clean boot)**
(`retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1219/g2on3_gates/aa/README.md`):
- UT 436 GlideDrv 1024x768x16, four chips: **2x 59.0-59.2, 4x 43.0, 8x 24.4-24.5 fps.** Repeats agree to 0.2 fps.
  No wedge, and SliAA was disarmed after every round.
- Against 2026-09-30 (AmigaMerlin's glide2x over that day's h5 Glide): 4x identical, 8x 0.6 fps lower. Not like
  for like: the Glide builds and kernel both differ, and the 8x row was one run.
- **UT's own screenshot works under live AA.** With `RETRO_GLIDE_AA_LFB_READ=1` (our h5 Glide allows a READ lock
  under AA only then), `Shot` returned a whole, correct 1024x768 frame at every level, with no wedge.
  - UT's `TimeDemoCalc` drops any frame over 0.5 s, so the shot cell counts 2936 frames, not 2937, and its fps
    matches the timed cells.
  - It proves the stack renders correctly under AA and that the read is safe. It does not prove the AA: which
    buffer or sample a READ lock returns under AA is not known.

**UE1 `-benchmark` never exits, but the engine ships its own timedemos** (Wine, software renderer;
`.../perf_1220/ue1_timedemo/`):
- **Unreal Gold: `Unreal.exe Unreal.unr -nosound -EXEC=<file>` with `timedemo 1 0 <n>` in the file.**
  - `Engine.TimeDemo.DoSetup` splices a TimeDemoInterpolationPoint into the intro flyby's `Path`, at Position 0.
  - Each pass logs `Cycle #k: F FPS (N frames, S seconds)`, and the game runs `exit` after cycle n.
  - No keypress is needed.
- **Name the map.** Started bare, Unreal Gold opened Return to Na Pali's `UPack.unr` on the second try, although
  the ini says `LocalMap=Unreal.unr`. That flyby has no `Path` point, so TimeDemo never logs a cycle and the game
  never exits.
- **Deus Ex ignores a map on its command line** (it always starts at `DX.dx`). From an `-EXEC=` file only engine
  commands act: `ShowIntro` did nothing, while `open 00_Intro` loaded the intro.
  - The console's TimeDemo logs `N frames rendered in S seconds ... Avg F fps` at each level change, so the intro's
    summary appears when it hands over to `dxonly`.
  - F10 bound to `Exit` quits the game cleanly.
- **The run's length is real time below 200 fps.** Above 200 fps the engine advances game time by 5.0 ms a frame
  (inferred, matching to three figures in both titles):
  - Unreal Gold: 10381 frames x 5.0 ms = 51.9 s, the cycle measured at 124 fps.
  - Deus Ex: 26717 x 5.0 ms = 133.6 s, the intro measured at 139 fps.
  - So Wine's 500+ fps runs take 19-49 s, while on a Voodoo the flyby cycle is about 52 s and the intro about 134 s.
    Size any wait from the slow figure.
### 2026-12-20 (03:20) - V5 6000 (clean-room lane): our splash photographed on the card; Unreal Gold's "ignores WM_CLOSE" is GlideDrv failing to go windowed

- **Our vcrsplash on the card, for the first time.** The splash plays for about 1.6 s straight
  after the board opens, and every earlier capture came too late. A batch on the box ran plain
  `vcrctl fbshot` reads back to back while Carmageddon 2 started.
  - Plain reads only: with an overlay up, a read without `--clut` reads no colour table, so it
    cannot race Glide's gamma load at open.
  - The frame read during the open stopped with "the SLI units changed during the read".
  - The next frame spans 8 flips and shows the animation's opening phase: the amber and green
    squares coming in from the lower corners.
  - One frame per launch is what this gets. Method: `splash_loop.py`.
- **Unreal Gold does not ignore WM_CLOSE.** Every run since 2026-12-18 logs `WM_DisplayChange`,
  `WM_KILLFOCUS`, `EndFullscreen`, then a Glide close and reopen. That includes AmigaMerlin's
  translator. INFERRED: the harness's WM_CLOSE sets this off.
  - Read after the game ended, the log shows the reopen at the windowed viewport's 800x600.
  - Then `3d hardware initialization failed`, `Assertion failed: RenDev` (`WinViewport.cpp`
    1938), a critical error and `appExit`.
  - UE1's GlideDrv cannot render windowed, and Unreal Gold has no software fallback.
  - So **quit a UE1 Glide title through the game**: its menu, `exit` at the console, or UT's F10
    `Exit` bind. Never use WM_CLOSE, and expect alt-tab to take the same path. It is not a g2on3
    fault.
- **Library fix B3 holds on `.124`.** Carmageddon 2 and Unreal Gold were purged and resynced
  (state done, 227/227, failed_files 0). Both run from their launchers on g2on3, our h5 Glide and
  our splash, with no AmigaMerlin plugin loaded.
- **GAMESYNC never deletes, so the fix's leftovers stay.** Five other boxes had the fixed launchers
  and still the old live plugin copies; those were deleted.
- **Glide 2 has no "32 bpp" arm to test.** GlideDrv renders 16-bit whatever is asked, and `.124`'s
  desktop is already 32-bit. Every g2on3 measurement so far already ran in that configuration.
- Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1219/library_b3/`.

### 2026-12-20 (02:55) - V5 6000 (clean-room lane): AmigaMerlin's `3dfxSpl2.dll` retired on `.124`; nothing loaded it, and four Glide 2 titles are unchanged without it

- **Every AmigaMerlin file still on `.124` is byte-for-byte AmigaMerlin 3.1-R11.** That covers the three
  whose md5 was never read before: `3dfxSpl2.dll`, `3dfxSpl3_am31.dll` and `glide3x_am31.dll`.
  So the R11 package on the share (`Utility\Drivers\AmigaMerlin-3.1-R11-xp-x86\`) is a complete
  rollback for every one of them.
- **`3dfxSpl2.dll` is now `3dfxSpl2_am31.dll`.** Then came one clean boot. UT 436, Unreal Gold,
  Deus Ex and Carmageddon 2 each ran from its own launcher.
  - Each loaded g2on3, our h5 Glide and our splash (`tasklist /m` while it ran), with no AmigaMerlin
    DLL.
  - Each rendered through the real colour table (`fbshot --clut`, kind `ramp`).
- **Unreal Gold's and Deus Ex's intros ignore WM_CLOSE**, with or without the file (2026-12-18 had
  the same result). A launcher harness that waits for them to close must end them, or it will
  wait forever.
- Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1219/am_cleanup/`. Rollback is one
  FILECOPY back (`h9_spl2.py rollback`).

### 2026-12-20 (02:30) - Voodoo 2 (clean-room lane, bench tooling): "Quake II hangs on exit after a timedemo" was the bench never asking it to quit

- **Retail Quake II 3.20's `SV_Map` sets `nextserver` to "" for any map name without a `+`, and
  `demomap` goes through `SV_Map`.** So a `set nextserver "quit"` written BEFORE `demomap` is gone
  when the demo ends. The server runs `killserver` ("Server was killed." in `qconsole.log`), and
  the game sits at its console with no server.
- **Both Win9x bench tools wrote it first** (`glquake_win9x_bench.py`, `voodoo2/v2run.py`). On
  `.243` that read for weeks as an engine hang "with stock Glide and ours".
  - The bench killed Quake II on every run, and every kill degraded DirectSound until a reboot
    (fps 25 to 16.6, then a hang at "Initializing DirectSound").
  - So the V2 lane rebooted between batches for a bug in its own config.
- **The fallback made it worse.** It pressed TILDE first, and on a disconnected client
  `Con_ToggleConsole_f` runs `d1` (the demo loop) rather than opening the console. The `quit`
  typed next went to a demo.
- **The V5 lane had found the same thing on 2026-09-25** (`v56k_bench.Quake2.bench_cfg`'s
  comment). The Win9x tools were written later, from the old order.
- **Fix:** both tools set `nextserver` after `demomap`, and both fallbacks type `quit` before any
  TILDE. Measured in the W98BUILD VM: the log ends `==== ShutdownGame ====` and `quake2.exe`
  exits by itself, sound off and at 22 kHz. `.243` is not yet measured.
  - Test: `retro-agent/tests/python/test_q2_bench_nextserver.py`. A model of
    `SV_Map`/`SV_Nextserver` must turn the old order into `killserver`, and every Quake II
    `bench.cfg` writer in the repo must end with its own command.
- **When a game "hangs" only after a scripted run, read the last lines of its own log first.**
  "Server was killed." was in every `qconsole.log`.

### 2026-12-20 (02:00) - V5 6000 (clean-room lane): the ICD's "trilinear dither" drew the nearest mip until it switched Glide's LOD dither on; culling in the ICD gains nothing; batching triangle lists in h5 Glide gains 2.3% in RtCW

**Measured on `.124`, cfg 5 (4 chips, no AA), each against its own reference in the same boot**
(`retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1219/{cull,trilin}/README.md`,
`.../perf_1220/trilist/README.md`).
- **`RETROGL_TRILINEAR=dither` was inert in candidate 0.1.101-cull2.** Its frames were bit-identical
  to the nearest-mip frames in Quake III and RtCW, at 16 and 32 bpp. Selecting
  `GR_MIPMAP_NEAREST_DITHER` is not enough. h5 Glide sets the chip's `SST_TLODDITHER` only while
  `allowLODdither` is on, and `grSstWinOpen` turns it off (gsst.c). The ICD's own
  `grEnable(GR_ALLOW_MIPMAP_DITHER)` sits under `#if 0` in fxdd.c, as 3dfx and Mesa left it.
  - Candidate **cull3** calls `grEnable` only in dither mode. Now 151,395 pixels differ in Quake III at
    32 bpp: the hard line where the floor changes mip level becomes a band of stipple.
  - It costs **1.5%** (Quake III 32 bpp), **2.4%** (RtCW 16 bpp) and **8.6%** (RtCW 32 bpp, the
    fill-bound cell). It stays opt-in, and the default is the user's decision.
  - **A speed A/B of a picture setting must first prove the pictures differ.** The cull2 round's
    "free trilinear" was the bench's own spread.
- **`RETROGL_CULL=1` (the ICD drops back faces before Glide sees them) is rejected.** It dropped 29.6%
  of RtCW's triangles, and no cell moved: RtCW 1024x768x16 read 100.3-100.8 against 100.7-101.0, and
  Quake III 152.1-152.6 against 152.3-152.5. Glide's own cull of those triangles was already cheap. So
  the 1.4 ms a frame to Wicked3D is not the triangles Glide receives only to throw away.
- **h5 Glide TRILIST (`FX_GLIDE_TRILIST`, fork branch `retro3dfx-094g-trilist` `4fcb241`) sends a
  `GR_TRIANGLES` vertex array as 15-vertex packets, not one `grDrawTriangle` per triangle.**
  - Speed: RtCW 1024x768x16 **+2.3%** (103.1/103.4 against 101.2/100.7). Quake III 32 bpp and RtCW
    32 bpp are within the spread.
  - Checked off the box: the list's cull arithmetic compiles to the same SSE instructions as the
    setup's, and it writes the same words.
  - Pictures: no difference that TRILIST makes. The frozen Quake III frame (32 bpp) differs from a
    reference run by one to three rows in 3 of 9 runs with it on, and in 3 of 8 with it off, the
    deployed path. Every 16 bpp pair is identical.
  - **One pixel run per arm proves nothing on that frame.** Two early single-row differences with the
    list on looked like a defect until the off arm showed the same rate. Interleave several runs per
    arm and compare the rates.
  - Not deployed. The gate is the other titles that reach `grDrawVertexArray` through this Glide.

### 2026-12-19 (23:30) - V5 6000 (clean-room lane): Wicked3D's RtCW lead is our ICD's CPU work, and its corner picture is its own request

**Measured on `.124`, one clean cfg 5 boot, five rounds** (`retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1219/rtcw/README.md`).
- **Like-for-like (bilinear + compressed), 1024x768x16: ours 101.4, Wicked3D 118.0.**
  - Wicked3D over OUR h5 Glide reads 117.6-118.2, so neither Glide nor vcr-kmd is the gap.
  - Counted by one Glide build, the FIFO traffic is the same (700 vs 708 KB of vertices) and ours waits
    0.1 ms a frame on it. The ~1.4 ms a frame is our ICD's CPU path.
  - Wicked3D culls backfaces on the CPU and sends 7356 front faces through `grDrawTriangle`. We send
    9693 through vertex arrays and Glide discards 2302. That is the next optimisation to try.
- **32 bpp is a tie (65-69), card-bound.** `r_texturebits 16` at 32-bit colour gives 81.4, so the cost is
  texel reads. The 32-bit textures load once (118 MB, last download on frame 91); "they thrash in the demo"
  was menu frames counted after the demo ended.
- **Trilinear: our ICD gives bilinear on the V5.** `fxddtex.c` drops `GL_LINEAR_MIPMAP_LINEAR` to
  `GL_LINEAR_MIPMAP_NEAREST` whenever the combine extension is present. That is why it is free for us and
  costs Wicked3D 10 %. `.124`'s own RtCW config asks for trilinear.
- **The old "Wicked3D renders 16-bit at every depth" holds only over AmigaMerlin's Glide.** On ours it
  opens a real 32-bit buffer: the counters read `bpp 32`, the game log `color(32-bits) Z(24-bit)`.
- **Wicked3D's picture on vcr-kmd is the game in the lower-left of a 1152x864 @ 60 Hz screen**
  (`vcrctl fbshot --clut`), and that is what it asks for:
  - Its size-to-resolution table has no 1024x768, 1280x1024, 1600x1200 or 400x300.
  - A miss searches upward for the first size it does have.
  - It passes `GR_REFRESH_60Hz` in its own call.
  The ring shows RtCW's `1024x768x16@100`, then Wicked3D's `1152x864x16@60`.
- **Provenance:** a driver a game loads BY NAME is now recorded as the file `LoadLibrary` finds. Seven
  Wicked3D rows had carried our ICD's md5 (`round_rtcw_w3d`; their logs are the evidence).

### 2026-12-19 (22:20) - V5 6000 bench (fleet tooling): retro-autodeploy synced `.124` in the middle of a benchmark round, and nothing on the rows said so

- **At 20:45:19 `retro-autodeploy` answered three new library titles (Crysis, HalfLife2,
  UnrealTournament3) with a GAMESYNC on `.124` - right after the DOOM 3 light-split round's own
  `safe-reboot.py` had brought the box back - and the sync ran until 20:56:41 (48 titles done,
  177 gated, 8 files written).** Two cells (`d3_on_b`, `d3_off_1024`) ran entirely inside it. Their
  numbers equal the same arms outside it (10.6 and 9.5), so revision 4's table stands, but the rows
  could not have shown that: a GAMESYNC is CPU, disk and SMB traffic on a single-core box, the
  bench never looked, and autodeploy had no way to be told to stay away. A library write by another
  session (here, new titles staged for other boxes) reaches a benchmark box within one 90 s pass.
- **Fix, both sides.** `scripts/fleet/deployhold.py` holds a box off autodeploy (a file per box in
  `~/.retro-fleet/autodeploy-holds/`, written atomically; a hold always expires - 12 h at most - so
  a killed job cannot strand a box; an expired, unreadable or malformed one holds nothing and is
  SAID; one holder never overwrites or releases another's). `autodeploy.handle_box` asks first and
  leaves a held box alone entirely. `v56k_aa_round.py` holds its box BEFORE the reboot, refreshes the
  hold before every cell and shots launch, releases it on every exit, records it in round.json, and
  waits for a GAMESYNC already sizing/copying before its first cell (exit 11 if it never ends).
  `v56k_bench.py` reads GAMESYNC STATUS around every cell and notes an overlap on the row.
- **Reading GAMESYNC STATUS for an overlap: `elapsed_s` counts from the START of the last run and
  keeps counting after it ends.** So a run that began during a cell is one whose `elapsed_s` after the
  cell is shorter than the cell - even when it also finished inside it, where `state` reads `done` at
  both ends. An agent restarted mid-cell resets it to 0, which is not a sync.
- Tests: `tests/python/test_deployhold.py` (autodeploy end to end), four `test_v56k_aa_round.py`
  cases, `test_v56k_bench.py::test_a_gamesync_during_a_cell_is_said_on_the_row`; mutation-checked.
  Ground rule 12 in `retro-agent/docs/v56k-benchmark-plan.md`.

---

### 2026-12-19 (21:45) - V5 6000 (clean-room lane): revision 4 measured no gain, so ICD 0.1.100 releases the light split OPT-IN; a profile written at exit was lost to the bench's 10 s close, unseen

- **Revision 4 (build `1cb0d68b`) on `.124`: DOOM 3 12.0 -> 10.6 fps at 640x480 (A-B-A-B) and 9.5 ->
  9.0 at 1024x768, the same as revisions 2 and 3.** The edge set's probe misses it removed were
  7.8 % of the time the switch added in revision 3's profile, ~0.1 fps at most. Same cuts (within
  0.04 % in the picture run, which is not frame-locked) and the same picture: frames 300, 600, 1800
  and 2100 identical to revision 3's, and frame 900's difference is a flickering light.
- **ICD 0.1.100 = the light split, opt-in** (fork `retro3dfx-0100-lightsplit`: `d9b2ed2`,
  `4488b57`, `0faa1de`; built `aa5b20e2`). `RETROGL_LIGHTSPLIT=1` is a quality switch; unset, an
  off word or an unknown word is 0.1.99's draw (`fxdm_offon`, the opt-in reader: an opt-in switch
  never turns on by accident, `RETROGL_COLOR16`'s rule). 5,955 of revision 4's 5,958 functions are
  instruction-identical in the release. Its on-box round is
  `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1219/icd0100/` (not yet run).
- **A file a game writes AS IT EXITS is lost to a forced close, and the bench did not say so.**
  Neither of revision 4's two DOOM 3 profiles was written: `RETROGL_PROF` is written by the ICD's
  atexit handler, and that handler never ran. The build itself exits cleanly: its screenshot run
  logged `PROCESS_DETACH` and `grGlideShutdown returned` like revision 3's. `graceful_kill`
  force-kills a game 10 s after WM_CLOSE, and nothing recorded whether it did. So the cause is most
  likely a slow DOOM 3 close, unproven. The V5 bench now waits 60 s when a cell sets `RETROGL_PROF`
  or `FX_GLIDE_STATS`, and notes a forced close on the row.
- **The main tree's fork clone sat two releases behind (0.1.97) while 0.1.99's pins landed**, so
  three ICD tests failed in every checkout that reads it (the caps pin, the panel-defaults check,
  the `fxdoom3` pin). The checkpoint suite never showed it: it runs in a worktree with its own clone.
  `PENDING_ICD_PIN_REF` now names `retro3dfx-0100-lightsplit`, and a clone strictly behind it is
  judged at that branch (`fork_source_support.pending_icd_ref`).
- **Every row a CANDIDATE ICD build drew was filed `driver-mismatch`**, and the same reader could
  have filed one as AmigaMerlin. The bench's tag readers took only `[voodoo-cleanroom 0.1.N]`, so a
  suffixed candidate (`0.1.100-lsplit4`, the TEXREVAL builds) read as "not our ICD". RtCW's
  AmigaMerlin check accepts a Mesa log that names no build of ours, so an RtCW row drawn by a
  candidate would have passed as AmigaMerlin's. Tonight's numbers stand: every row kept its fps, and
  every revision 3 and 4 log names the candidate that was staged (`-lsplit3`, `-lsplit4`). The bench
  now reads the suffix, and the V5 dataset refuses a candidate's rows by name instead of filing
  them under the release.

### 2026-12-19 (20:40) - V5 6000 (clean-room lane): RETROGL_LIGHTSPLIT revision 3 kept the picture AND the cost - the profile puts the loss on the edge set's cache misses, not the decision

- **Revision 3 (build `4178176f`) on `.124`: DOOM 3 12.0 -> 10.6 fps at 640x480 (A-B-A-B) and 9.5 ->
  9.0 at 1024x768, both the same as revision 2.** The pictures match revision 2's within the
  capture drift. Quake III and Quake II, which the switch cannot reach, are unchanged.
- **The ICD's sampling profiler, off arm against on:** +9,070 recorded samples. Of these, +6,227
  are in the ICD, +3,033 in ntdll and -29 in Glide. The 38 % more triangles cost Glide's CPU side
  nothing. The light split's own functions take 7,014 samples (gather 2,665, split 2,144, decide
  1,750), and **1,235 of those sit on four instructions, all the same edge-set probe load.** The
  set was 4,096 slots of 16 bytes (64 KB), and a DOOM 3 draw gathers ~22 triangles. So each draw
  scattered ~45 probes over a table the rest of the frame had already evicted, and each probe
  went to memory (~70 ns at the busiest site). **A hash table sized for the worst case is cold on
  every small draw.** Revision 4 (fork `f2d7ec2`, build `1cb0d68b`) sizes each set to the draw and
  grows it with every edge kept, so it cuts exactly what revision 3 cuts. The native test runs it
  from the smallest range against revision 3: 0 triangles differ.
- **An ntdll profile spike at `KiFastSystemCallRet` (XP SP3 `0x7C90E4F4`) means "inside a system
  call"**, not ntdll code. Here it is not attributable to the change: the light split makes no
  system call, and an earlier DOOM 3 profile without it recorded 8,523 ntdll samples against this
  off arm's 5,611. Check the count's run-to-run spread before blaming the switch.
- **fxprof's `samples` are already the busy samples.** A sample skipped because no swap ran for
  100 ms counts only in `idle`. The first compare script subtracted idle again and reported +3.7 %
  where the truth was +9.7 %. At DOOM 3's ~10 fps a long frame sheds its tail into `idle`, so the
  recorded difference is only a lower bound.
- **A bench round leaves its candidate ICD beside the last Quake game it ran.** `restore_icd.py`
  now puts the release back game-locally too (`--local`, read back). Without it, `.124`'s Quake II
  kept the revision-3 test build after the gate.

### 2026-12-19 (20:20) - V5 6000 (clean-room lane): 16-bit textures are worth +7 % (1024x768x32) and +12 % (1280x1024x32) in Quake III - texel reads are half the 32-bit cost

- Quake III with ICD 0.1.99 over Glide 094 C, cfg 5 (4 chips, no AA), uncompressed textures, one
  clean boot. At 1024x768x32, `r_texturebits 32` gave 121.4 and 121.0 fps, and `16` gave 129.5 and
  130.4. At 1280x1024x32 the figures were 79.8 against 89.7. Every row's own log names the depth
  it ran with: the bench reads `texture bits:` since retro-agent 593be5df and refuses a row whose
  log disagrees.
- 1280x1024 with 16-bit textures reaches 117.6 M frame pixels/s, against the ~104 M our 32-bit
  texture runs flatten at and the 120-136 M of the published 32-bit rows. So the 32-bit gap is
  largely **texture memory bandwidth** (SDRAM timing, the TMUs' texel cache). The next experiments
  belong there, not in the ICD.
- **The published rows' `r_texturebits` is not recorded, and Quake III's default (0) lets the driver
  choose.** Do not compare a pinned-32 row against one whose texture depth is unknown and call the
  difference a driver gap. The bench keeps pinning the depth to the colour depth, the
  like-for-like setting.

### 2026-12-19 (19:30) - V5 6000 (clean-room lane): RETROGL_LIGHTSPLIT revision 2 fixes DOOM 3's picture and costs 11.7 %, the per-triangle DECISION, not the pieces; a provable bound lets revision 3 skip most of it

- **Revision 2 (fork `b102002`, build `725ed4b5`) gives a better picture.** It cuts 4,051,156 of
  demo1's 26,266,504 vertex-mode DOT3 triangles into 14,011,542 pieces and refuses no draw.
  Against the llvmpipe reference it is closer on every frame that does not drift between runs:
  the lit area goes 0.706 -> 0.798 at frame 300 and 0.738 -> 0.812 at frame 2100, with no seams
  and no specks.
- **It costs DOOM 3 11.7 % at 640x480** (12.0 -> 10.6 fps, A-B-A-B in one clean boot) and 5.3 % at
  1024x768. That is about 0.9 us for each of the 12,200 DOT3 triangles in a frame. On the host,
  revision 2's decision costs 8-37 ns a triangle against 0.2-0.5 ns for 0.1.99's pointer loop.
  **Corrected 20:40:** this entry said the decision was "likely most of the loss" on "a Pentium
  III". `.124` is an Athlon XP 2400+, and revision 3 cut the decision's host cost 2-5x without
  moving the box. The profile puts the cost in memory, not arithmetic (entry above). A host
  micro-benchmark on a modern CPU with large caches cannot price the cache misses an Athlon XP
  takes; profile on the box before you believe it.
- **The bound that lets most edges skip the test.** Along an edge the light vector stays a positive
  mix of its two ends, and the normalised term max(0, z/|L|) moves no faster than the direction
  turns. So the midpoint's term lies within theta/2 of the ends' mean (+1/510 for the bytes), where
  theta is the angle between the ends' light vectors. Revision 2 cuts only when the midpoint is
  0.05 off the mean (or the ends differ by 0.25, which needs theta > 0.246). So an edge whose light
  vectors part by less than 0.09604 rad can never be cut. Revision 3 (fork `0b1b4e1`, build
  `4178176f`) tests that with one dot product and no square root (`fxls_edge_cand`). It reads
  positions first and light vectors only for a long edge, and sends a triangle with no candidate
  edge straight to the batch. On the host 48 % of triangles go that way.
- **To prove an optimisation changes nothing, keep the old revision IN THE TEST.** The native test
  carries revision 2's filing and decisions as a reference. Over 600 random meshes, including
  folds, doubled faces, empty and thin triangles, and perspective, revision 3's pieces must equal
  them byte for byte. A filter written next to the code it filters is very easy to make
  "almost right". Mutation testing then found a check that could never change an answer: revision
  2's spread test is implied by the bound, and a mutation of it survived. It was dropped rather
  than kept as dead weight.

### 2026-12-19 (18:20) - V5 6000 (clean-room lane): DOOM 3's bump pass MULTIPLIES the destination alpha, so ICD candidate RETROGL_LIGHTSPLIT revision 1 cut nothing; Mesa 6.2's clipper reuses its clip slots for every primitive

- **DOOM 3's ARB bump pass is `GL_DST_ALPHA, GL_ZERO`, into the alpha alone.** In
  `RB_ARB_DrawInteraction` the falloff pass stores the attenuation in the destination alpha (`ONE,
  ZERO`, depth `EQUAL`), the bump pass multiplies it by the DOT3 term (`DST_ALPHA, ZERO`, colour
  mask alpha only) and the diffuse pass reads it (`DST_ALPHA, ONE`). Revision 1 of the light split
  (`0.1.100-lsplit1`, build `684ac267`) drew each cut triangle whole and its pieces over it, which is
  right only for a draw that overwrites; it therefore refused any blend that reads the destination,
  and its comment assumed the bump pass was `ONE, ZERO`. On `.124` it refused all 905,207 DOT3 draws
  of demo1: 12.0 / 12.0 fps at 640x480 and 9.5 / 9.5 at 1024x768, the frames identical except for
  the light flicker. **Read a pass's blend from the engine's source (id's GPL release,
  `draw_arb.cpp`) or a GL trace OF THAT PATH before designing around it** - the r14 trace in
  retro-agent (`docs/research/doom3-v5/r14-doom3-frame-gltrace.md`) is a no-bump frame and has no
  bump pass in it at all.
- **Revision 2 (fork `b102002`, test build `725ed4b5`) draws every pixel once, so any blend is
  right.** An edge is cut only when exactly one triangle of the draw runs it each way round, both
  facing the same way and both at least 2 px high over their longest edge. The two triangles round
  the same midpoint, so the pixels between it and the edge's line only change hands. Outline and
  silhouette edges, an edge two triangles run the same way (a fin, a doubled face) and a thin
  triangle's edges stay whole, and nothing is drawn under the pieces. A host model of the chip's
  rasterizer (1/16 px vertices, top-left rule; `tests/native/test_icd_lightsplit.c`) over 189 lights
  counts 0 pixels covered differently, against 219 for revision 1's rule, 7 when the facing is
  ignored and 78 when a doubled face is not counted. The `.124` gate's result is the entry above.
- **Mesa 6.2's clipper rebuilds every clipped primitive's new vertices from `VB->Count`**
  (`t_vb_cliptmp.h`, `LastClipped = Count`). A driver that keeps a clipped polygon's vertex indices
  after the call, in a batch drawn later, draws the next clipped primitive's vertices. Revision 1
  did that and never showed it, because it cut nothing; revision 2 copies the new vertices out as
  the polygon arrives. The face binner (`fxcube.c`) copies its vertices into its bins and was safe.

### 2026-12-19 (16:00) - clean-room lane: a splash plugin beside the game beats ours in system32; DOOM 3's launcher never asked for paletted normal maps; a validation skip with nothing to skip; why vertex mode darkens a lit wall

- **Glide finds its splash plugin with LoadLibrary, so the game's own folder wins over system32.**
  The library shipped AmigaMerlin's `3dfxspl*.dll` beside Carmageddon 2 (all three) and Unreal Gold
  (`System\3DfxSpl2.dll`, the exe's folder). Those titles showed AmigaMerlin's splash while our
  `vcrsplash` sat in system32. Since 2026-12-19 the library ships them only as `<name>.game`
  (md5-pinned, `stage-fleetres.py` `SPLASH_MD5`), every launcher deletes a live copy, and the
  validator fails a live `3dfxspl*.dll` in any title. Published; the hardware check is pending.
- **DOOM 3's machine-spec default (`image_useNormalCompression 2`) builds the bump maps as RXGB DXT5.**
  Our ICD lights only a PALETTED normal map per pixel (`fxd3_classify`). An RXGB one goes to the
  untextured per-vertex path (`fxd3_vonly`), so a lit wall keeps its colour and loses its relief.
  Every V5 bump row ran with `image_useNormalCompression 1`; the staged launcher never set it, so a
  game started from the desktop lost the relief. It now does, as a `+set`, only where `vcrmp` runs
  and `retroicd` is the system ICD. `+set` survives the first run: id Tech 4's `InitGame` re-applies
  the command line after the machine-spec pass and the config files. Published; the hardware check
  is pending.
- **`RETROGL_TEXREVAL` (ICD candidate, rejected on `.124`).** It skipped `fxCheckIsInHardware`,
  `fxDDChooseRenderState` and `fxChooseVertexState` when a texture-state update changed nothing they
  read. Measured: DOOM 3 640x480 bump 11.8 / 11.8 fps either way, Quake III and Quake II within 0.1 %.
  The ICD's own counters say why: over 2,148 frames of demo1 only 6,749 of 3.3 million hardware
  checks could be skipped (0.2 %). DOOM 3's texture updates nearly always change something those
  validations read. Do not retry this idea. Fork branch `retro3dfx-texgen` (`c4bbd9e`, `db9b3d2`);
  evidence `voodoo-cleanroom/vcr-kmd/evidence/perf_1219/icd100/` in retro-agent.
- **In vertex mode a big lit triangle is darker in the middle (a model; no driver change yet).**
  Vertex mode puts the DOT3 term computed at each vertex in the iterated alpha, which Glide
  interpolates linearly; the reference renormalises the light vector per pixel. A host model
  (`tests/native/test_d3_lightterm_split.c` in retro-agent) gives a lit-area ratio of 0.73 with the
  light half a quad above the middle (the worst pixel 0.58), and pixels up to 1.40 times too bright
  with the light close to one vertex. Splitting a triangle into four at its edge midpoints, at most
  twice, with the light vector at each midpoint taken from its endpoints, brings the lit-area ratio
  within 3.5 % at every tested light (0.98 and 0.99 for those two). The ICD change is next.

### 2026-12-19 (15:10) - Voodoo 2 (clean-room lane): why our Glide 3 trailed 3dfx's under 3dfx's own OpenGL ICD - a packet 86Box sizes differently, and COMMAND_TRANSPORT

- **Packed colour with alpha but no RGB.** Glide 3's `_grRebuildDataList` set the packed-colour bit
  for a vertex layout with alpha and no `SST_SETUP_RGB`. The chip reads one colour word per vertex
  for that packet; 86Box reads none. So 86Box read every vertex one word early, and Quake II
  through `3dfxvgl` stopped at its first triangle ("Bad CMDFIFO packet 437fffff"). 3dfx's shipped
  glide3x never sends that combination (none in 64 FIFO snapshots). Fix: set RGB too (fork
  `voodoo2-g3` `be6b321`). Found by reading the frozen emulator's FIFO with
  `voodoo-cleanroom/voodoo2/tools/vmsup.py`.
- **COMMAND_TRANSPORT.** `3dfxvgl.dll` (3.02.02 kit) writes its own 4-vertex strips into the FIFO
  only when `grGetProcAddress("grCommandTransportInfoExt2")` answers. 3dfx's glide3x 3.03.00 has
  it; the GPL source does not, so the ICD fell back to one `grDrawTriangle` per triangle, 7%
  slower.
  - The ABI is the first eleven fields of `struct cmdTransportInfo`, in the order the H5 Glide 3
    header marks as exposed.
  - MakeRoomExt2 is `__stdcall`.
  - The ICD calls InfoExt2 again after each batch of state changes and ignores the result. That
    call is where Glide must flush its lazily-held state.
  - Fork `26547be`, in the Win98 86Box VM: Quake II through `3dfxvgl` went from 33.2 to 35.4 fps,
    against 3dfx's 35.7. With `FX_V2_CMD_TRANSPORT=0` it ran 32.9. The FIFO now holds the same
    kinds of packet as under 3dfx's Glide.
- **Trap:** in the VM, an `FX_V2_SHOT` swap number is not a demo frame. Loading swaps vary between
  runs, and Quake II's timedemo interpolates by real time, so comparing pixels across runs
  compares different frames.
- Neither change has been run on `.243` yet.

### 2026-12-18 (11:30) - V5 6000 (clean-room lane): ICD 0.1.99 makes face mode DOOM 3's default at no cost; our own Glide splash replaces AmigaMerlin's 3dfxSpl3.dll

- **ICD 0.1.99:** fork master `7018a68`, built `b28e5e02`, `.124`'s system ICD since 11:05.
  - In one boot against 0.1.98, with `RETROGL_CUBEMAP` unset in both: DOOM 3 640x480x32 with bump
    mapping 12.1 = 12.1 fps; Quake III 1024x768x32 compressed 133.4 vs 133.5.
  - DOOM 3's own ICD log reads `RETROGL_CUBEMAP=doom3 (face: in RETROGL_EMULATE's scope)` and
    4,510 cube draws face by face.
  - **Trap:** `C:\retrogl.log` belongs to the LAST GL process. A bench round with shots runs Quake II
    and Quake III afterwards, so read the log after a DOOM 3-only cell.
- **vcrsplash** (fork `retro3dfx-splash` `b75f3e7`, `3dfxspl3.dll` `ea54675a`, original art, 8 KB,
  kernel32 imports only) replaced AmigaMerlin's 1.1 MB plugin. AmigaMerlin's is kept as
  `3dfxSpl3_am31.dll`.
  - It loads into UT 436 (`tasklist /m`), and the game's frames afterwards match AmigaMerlin's arm.
  - The 1.6 s animation itself has not been photographed on the card: fbshot is too slow to land
    inside it.

### 2026-12-18 (09:55) - V5 6000 (clean-room lane): our Glide 2 (g2on3) is `.124`'s system32 glide2x.dll; never take the focus from a fullscreen UE1 game

- **Swap.** g2on3 `2902ff25` replaced AmigaMerlin's `glide2x.dll` in system32. AmigaMerlin's is kept
  as `glide2x_am31.dll` (`a0d0841a`), so rollback is one FILECOPY and needs no reboot.
- **Launcher runs.** UT 436, Unreal Gold and Deus Ex each ran from its own desktop launcher. Each
  game's log names `g2on3 0.1`, and each frame was checked with `fbshot --clut` on four chips.
  Unreal Gold's 320x200 open, shutdown and re-open passes on BOTH translators in the same session:
  the AmigaMerlin hang recorded 2026-09-28 does not reproduce on vcr-kmd + Glide 094 C.
- **Trap.** `Assertion failed: RenDev` from `UWindowsViewport::EndFullscreen <- WM_KILLFOCUS` was
  our own test starting the next launcher's console while Unreal was still up. Any window that
  takes the focus kills a fullscreen UE1 game. Wait for the previous title's process to be gone
  before starting the next.
- **Evidence:** retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1218/g2on3_sys32/`.

### 2026-12-17 (12:51) - V5 6000 (clean-room lane): ICD 0.1.98 ships the new FXT1 encoder - same fps, same load time, glass bias gone

- **The encoder costs nothing visible on the box.** It is 12.6x slower on the host, but in one boot
  against 0.1.97, cell wall time minus demo time was 102-111 s against 96-114 s for DOOM 3, and
  32 against 31 s for Quake III with `r_ext_compressed_textures 1`.
  - DOOM 3 12.2 fps on both; Quake III 134 against 133.5.
  - Do not size a texture-encoder change from host encode times; measure the load on the box.
- **Picture:** the glass t bias went from -0.026 to 0.000 on the card. Ordinary frames show no
  artefacts.
- **Build:** fork master `c52be77`, built `c5816ebb`; `.124`'s system ICD since 12:51. Evidence:
  `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1217/icd098/`.
- **A `git format-patch` header carries the author's email.** That address is a vaulted value
  (`fleet-lanparty-admin-emails`), and `test_no_committed_secrets` caught it in the committed g2on3
  patch. Rewrite the `From:` line to the noreply address before committing a patch.

### 2026-12-17 (11:15) - V5 6000 (clean-room lane): our own Glide 2 (g2on3) beats AmigaMerlin's translator in UT99; the glass offset is ALL FXT1

- **The glass offset is settled.** With `RETROGL_TEXCOMPRESS=0`, face mode's t bias drops from
  -0.026 to 0.000, and the x 448-455 error from -0.157 to -0.006. Face mode's coordinates are right.
  The whole error came from Mesa 6.2's FXT1 MIXED0 encoder.
  - Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1217/d3ref/out/st_nocomp_1700_097.txt`.
  - A replacement encoder is on fork branch `retro3dfx-098-fxt1` `5dbd112`. On the host it takes
    uvid's G bias from -5.35 to +0.08 and adds +3.86 dB on real textures, but encodes 12.6x slower.
    The on-box A/B is next.
- **g2on3 runs UT99 436 GlideDrv on the V5 6000, 2.5-3.1 % faster than AmigaMerlin's
  `glide2x.dll`.** g2on3 is our Glide 2 → Glide 3 layer over our h5 glide3x (fork branch
  `retro3dfx-g2on3` `79983c9`).
  - Speeds: 65.4/66.0 vs 63.8/64.0 fps at 1024x768x16, and 67.2 vs 65.3 at 800x600x16. Same boot,
    cfg 5.
  - Both arms load the same DAC ramp, and the menu pictures show the same scene in the same colours.
- **Trap:** the bench's `versions.json` lists only the system32 `glide2x.dll`, so a game-local
  shadow is invisible in it. UT's own log line `Found Glide: <version string>` names the DLL that
  actually loaded. Evidence: `.../perf_1217/g2on3/README.md`.

### 2026-12-17 (10:30) - V5 6000 (clean-room lane): DOOM 3's glass "t offset" is mostly the FXT1 texture store, not coordinates - Mesa 6.2's FXT1 encoder chooses block endpoints along ONE channel and loses the others' detail

- **Swap the channels before you blame the coordinates.** With a uvid cube set (R = s, G = t) the
  V5 read t about 0.026 low across the frame. The same set with R and G swapped
  (`retro-agent .../perf_1217/d3ref/`, `uvidsw`) moved the error to s: it follows the GREEN
  CHANNEL, not the axis. One extra capture separated "texture storage" from "texture coordinates".
- **Cause, reproduced on the host** (Mesa's own encoder + decoder, mingw build under Wine): DOOM 3
  uploads its images with S3TC internal formats; the ICD stores them as FXT1
  (`RETROGL_TEXCOMPRESS=game`). `texcompress_fxt1.c` MIXED0 picks each microtile's endpoints as the
  min/max texel along the single max-variance channel (ties go to R), truncates them to 5 bits and
  projects every texel onto that line. On the test face green within a 4-texel column came back
  constant (0/4/8/12 -> 0/0/0/0), mean -5.35/255 against R's -0.45. On real textures the loss falls
  on whichever channel is not the dominant one in a block. Every FXT1-compressed texture is affected,
  including every game under the panel's forced-FXT1 preset.
- **The large error at x 448-455 in frame 1700 does follow the t axis** (-0.156 vs -0.028 swapped):
  a real coordinate error near that face's edge, still open.
- Next: a principal-axis FXT1 encoder with rounded endpoints and decoded-space index fitting, in a
  fork branch, measured on the host before it reaches the box.

### 2026-12-17 (08:20) - V5 6000 (clean-room lane): face mode's holes in DOOM 3's glass were DEPTH, twice over - fixed in ICD 0.1.96 + 0.1.97; and a full-OpenGL reference needs two traps avoided
- **Cause 1 (0.1.96): GL_LEQUAL with depth writes.** DOOM 3's glass draws `makealpha` (LEQUAL, depth
  writes) and then its cube reflection LEQUAL **with depth writes on** (post-process stages keep
  them). `RETROGL_CUBEMAP=face` splits triangles that span faces; a piece's z comes from new vertices
  and fails an exact test against the surface's own depth. 0.1.94/0.1.95 relaxed pieces only under
  GL_EQUAL without writes. Now: relaxed under GL_EQUAL and GL_LEQUAL-without-writes; under
  GL_LEQUAL-with-writes (no alpha test, no stencil writes) each split triangle is drawn whole, depth
  only, first. Proven by replaying draws 3894/3895 through the TRUE binner on the host (275 px lost ->
  0).
- **Cause 2 (0.1.97): the chip, not float.** The host replay passed at bias 16 and `.124` still had
  holes. The V5 sets up a thin sliver's z plane in its own fixed point, so across the sliver it misses
  the whole triangle's depth by far more than rounding. Bracketed on hardware: frame 1700 -X 1,014 /
  2,303 / 2,487 of the reference's 2,506 at bias 16 / 64 / 256. **A host model that rasterises
  exactly cannot see a setup-precision fault - bracket a depth margin on the hardware.**
- **llvmpipe divides a cube-map lookup by q** (the spec says ignore q). DOOM 3's ARB reflection stage
  loads the TRANSPOSED modelview as the texture matrix, so q = 1 + t.r is negative over much of a
  reflection, and llvmpipe then reads the opposite face. A reference render needs the q row zeroed
  for cube draws (`d3noq.dll`). Check a reference implementation's own conformance before trusting
  it as ground truth.
- **`r_glDriver` does not route DOOM 3's GL calls.** DOOM3.exe imports all 352 `gl*`/`wgl*` functions
  statically from OPENGL32.dll; `r_glDriver` only LoadLibrary's the named DLL. A shim must hook the
  EXE's import slot (IAT) in its DllMain, before QGL_Init copies it.
- Evidence: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1217/d3ref/README.md` (sections 4-5);
  versions `voodoo-cleanroom/CHANGELOG.md` 0.1.96/0.1.97.

### 2026-12-17 (04:40) - V5 6000 (clean-room lane): ICD 0.1.95 is FASTER in DOOM 3 (12.1-12.2 fps against 0.1.94's 11.7) because DOOM 3 no longer uses vertex buffers - released; a test pin that lands before its fork release fails every checkout but the one that landed it
- **Timed against 0.1.94 in one boot** (cfg 5; retro-agent
  `voodoo-cleanroom/vcr-kmd/evidence/perf_1217/d3sky/round_095/`, `round_095_ref094/`): DOOM 3 demo1,
  640x480x32 with bump mapping, 12.1 (warm) / 12.1 / 12.2 fps against 11.7; with `RETROGL_VBO=1`
  (vertex buffers offered again) 11.7 - exactly 0.1.94. 1024x768 9.6 (0.1.94: 9.5 on 12-16). Quake III
  1024x768x32 121.9 / 122.0 against 121.9 / 121.9.
- **On this CPU-T&L stack DOOM 3 is faster WITHOUT vertex buffers** - about 3.5 %, and with the right
  colours. The cost is the buffer path itself, not the guard: 0.1.94 (no guard) with buffers read the
  same 11.7 as 0.1.95 with them. WHY is not measured (the ICD transforms on the CPU, so a buffer object
  is only memory to it; Mesa 6.2's buffer-object import is the likely place, unproven). Withholding the
  extension was chosen for correctness; it is also the speed answer. Side effect: transformed-vertex
  reuse (`RETROGL_TNL_REUSE`, keyed on buffer objects only) has nothing left to key in DOOM 3.
- **Released 2026-12-17:** fork `retro3dfx-gl` master fast-forwarded `867a435` -> `d966fc8`, the main
  tree's clone moved with it. `.124`'s system ICD stays 0.1.94 until the box's queue ends.
- **A test pin copied from an unreleased fork branch breaks every checkout that reads the MAIN clone.**
  ICD 0.1.95's tests landed with `tests/native/fxcaps_pin.h` copied from the 0.1.95 branch while the main
  tree's `retro3dfx-gl` clone was still on 0.1.94; the landing's own suite ran in a worktree whose clone
  WAS the branch, so it passed there and failed everywhere else
  (`test_the_pin_is_the_forks_fxcaps_byte_for_byte`). **Run the suite in a clean worktree of
  `origin/master`** - with no clone of its own - before calling a fork-dependent landing green.
  `fork_source_support.PENDING_ICD_PIN_REF` now lets a pin name its pending branch, and a test fails once
  the main clone is past it.
- **3dfx Control Panel 2.4.4** (built, NOT published): a Vertex buffers row for `RETROGL_VBO`, and the
  Reuse, Cube maps and On-screen statistics helps say what ran on `.124`. The Reuse help became the
  longest (1,008 of the 1,023 characters Wine's tooltip shows), so the on-box XP tooltip check moved to
  it - and a test now ties DEPLOY.md's check to whichever help is longest.

### 2026-12-17 (03:55) - V5 6000 (clean-room lane): ICD 0.1.95 on `.124` - no crash at either of 0.1.94's viewpoints, the guard catches DOOM 3's colour slip on its first draw but a guard alone cannot give DOOM 3 its right colours; DOOM 3 ended by itself at `delta1` once (unexplained); DIRLIST times are UTC
- **0.1.95 (`67f20412`, fork branch `retro3dfx-095-vboguard` `d966fc8`) ran both crash viewpoints with no
  crash** (cfg 5, 4 chips, no AA). Face mode took all five sky viewpoints - `delta1`'s sky through the
  glass for the first time - and quit cleanly. Evidence: retro-agent
  `voodoo-cleanroom/vcr-kmd/evidence/perf_1217/d3sky/README.md` section 6.
- **The guard's first event IS the bug, measured:** `the colour array of a draw reading vertices
  0..166 needed 10020 bytes of buffer object 827, which holds 2004` - 167 vertices at the ambient
  cache's stride of 60, read from the lighting cache's 12 bytes a vertex. With `RETROGL_VBO=1`
  (vertex buffers offered as in 0.1.94) 10,850 draws read the current colour, none were dropped, and
  DOOM 3 lived.
- **A guard keeps a program alive; it cannot give it the data it never bound.** Those draws get one
  constant colour where DOOM 3 meant per-vertex ambient colours, so the terrain's blend borders are
  still wrong - 0.1.94's rainbow rims become blotches (3.3 % of the `commoutside` frame, 2.5 % of
  `mc_underground`, against vertex buffers withheld). Withholding the extension (`RETROGL_VBO`
  default `doom3`) is the fix for DOOM 3; the guard is the safety net for every other process.
- **DOOM 3 ended by itself once, right after `delta1` loaded, in the `skip` arm** - no fault, no
  Dr. Watson entry, none of the lines a quit prints in `qconsole.log`, and our ICD saw an ordinary
  teardown (context deleted, board closed, `PROCESS_DETACH: process exit`). Not the agent's watchdog
  (it never kills `DOOM3.exe`, and logs what it kills), not the screensaver (kept off). The `face` arm
  ran the same five maps and went on. Open: `.124` has 255 MB of RAM and a 619 MB commit limit, and
  DOOM 3 alone was at 255 MB private on `hell1`; `run_delta1.sh` reruns it with memory logged.
- **`DIRLIST` reports file times in UTC, not the box's local time.** Dr. Watson files stamped 06:22 by
  DIRLIST were written at 01:22 local (the 0.1.94 crashes); reading them as local time looked like a
  clock five hours fast and nearly placed an old crash in a new run.
- **`C:\retrogl.log` APPENDS across processes** (every program that loads the ICD). Find the process's
  own section (its `PROCESS_ATTACH` line and pid) before reading a line from it: a grep of the whole
  file once "showed" that `RETROGL_VBO=1` had not taken effect, from an earlier process's lines.
- **Watching DOOM 3 through GDI on this stack is useless:** `SCREENSHOT` of its full-screen surface
  returns noise. Judge a DOOM 3 run by its own `screenshot` command, `qconsole.log` and the process list.
- **Measuring memory on an XP box:** `EXEC cmd /c typeperf "<counters>" -si N -sc M` returns CSV on
  stdout (XP Pro). A counter for a process that is not running reads `-1` in the data rows and is left
  out of the HEADER, so parse columns by position, not by name. `SYSINFO` costs about 5 s a call on
  `.124` (it asks every drive for its free space, the floppy and the CD included) - too slow to poll.

### 2026-12-17 (02:50) - V5 6000 (clean-room lane): DOOM 3 died in our ICD 0.1.94 because its ARB path reads vertex colours from the WRONG vertex buffer - past the end of the store in our software T&L; Mesa 6.2 calls a NULL function for every edge-flag array; XP's screensaver stalls an unattended capture (ICD 0.1.95)
- **The crash.** Capturing DOOM 3's cube-mapped skies on `.124` (viewpoints found from the map data),
  ICD 0.1.94 (`679f8c11`) died at the first outdoor Mars viewpoints (`commoutside`, `mc_underground`),
  in both cube-map arms: `retroicd+0x94555` (the compaction's `TNLC_GATHER(4)`) and `retroicd+0x8b9fa`
  (`_trans_4_GLubyte_4f_raw`, Mesa's colour import). Dumps, Dr. Watson logs, screenshots:
  retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1217/d3sky/README.md`.
- **The cause is DOOM 3's own code** (GPL `draw_arb.cpp` `RB_ARB_DrawInteraction`): it binds the
  light's LIGHTING cache (12 bytes a vertex) for its texcoord pointer, then sets the colour pointer to
  `&ac->color` - offset 56 at stride 60, the AMBIENT cache's layout - without binding that cache. With
  `GL_ARB_vertex_buffer_object` the pointer is an offset into the lighting cache's buffer: wrong data
  (the rainbow-tinted sand/rock blends in every 0.1.94 DOOM 3 capture are light vectors read as
  colours) and, from vertex 48000 / 60 = 800, beyond the store. A hardware-T&L driver reads that
  garbage silently; our software T&L copies the bytes, so it faults. **`r_useVertexBuffers 0` runs both
  viewpoints with no crash and the right colours** - DOOM 3 then passes real pointers.
- **Mesa's own bound cannot catch it:** `_MaxElement` is set when the pointer is (not when the buffer
  is sized), wraps to ~4 billion for an offset already past the end, and is read only under
  `CheckArrayBounds`. 0.1.95 checks every enabled array in a buffer object against the buffer's size,
  in 64 bits, before each draw (an array past its end reads its current value; positions past theirs
  drop the draw), and `RETROGL_VBO` (default `doom3`) withholds the extension from DOOM 3.
- **Mesa 6.2 calls a NULL translate function for edge-flag arrays.** `glEdgeFlagPointer` stores
  Mesa's private type `GL_BOOLEAN` = `0x9999`; `_ac_import_edgeflag` converts it through
  `_math_trans_1ub_tab[TYPE_IDX(0x9999) = 9]`, which `init_translate_raw` zeroes and never fills. Every
  edge-flag array drawn while polygons are not `GL_FILL` (only then is the edge flag a render input)
  called NULL - in every build of our ICD through 0.1.94, and in upstream Mesa 6.2. Found by the 0.1.95
  review, proven by compiling the true `ac_import.c` natively (0.1.94's faults, 0.1.95's gives each
  vertex its flag). DOOM 3 draws no edge flags; a wireframe modeller would.
- **`glDrawRangeElements`' range path imports `[0, end]` whatever the indices are**, so a guard
  that checks `max(end, largest index)` drops a legal draw whose `end` runs past a buffer its indices
  stay inside. With an array in a buffer object, 0.1.95 reads `[0, the largest index]` instead.
- **`RETROGL_CUBEMAP=face` draws DOOM 3's sky** (vertex buffers off, four viewpoints, `face` against
  `skip`): every sky pixel at `commoutside` and `mc_underground` (luminance 0 -> 36.5 / 37.6), 99.7-100 %
  of the changed pixels inside the predicted sky class. demo1 never goes outdoors, so this was the first
  look at it.
- **XP's Starfield screensaver stalls an unattended DOOM 3 capture.** `ssstars.scr` (10-minute timeout)
  came up over DOOM 3 while a map loaded, ten minutes after the last input, and DOOM 3 never finished
  its `wait`. A capture tool must keep the box awake (a SHIFT every 4 minutes, as `gpu_ab.py`'s `wake()`
  does) and end a screensaver it finds - checking only before the launch is not enough.
- **A queued box script must find its files from its OWN path, not the caller's.** `run_d3vbo_ab.sh`
  did `cd "$(git rev-parse --show-toplevel)"`, was started from another worktree, found no DLL there and
  ran nothing (`!!! not 679f8c11`). It now changes to its own directory first.

### 2026-12-17 (01:02) - V5 6000 (clean-room lane): Glide 094's overlay costs about 0.4 % in Quake II as a frame counter (nothing measurable in Quake III) and 1.4-2.1 % as the full panel, and draws every frame; DOOM 3 dies at startup with more than 32 `+` arguments and can outlive a 10 s wait after WM_CLOSE

- **The overlay (`FX_GLIDE_OSD`) passed its round on `.124`, unattended** (Glide 094 C `d2c099dc`,
  ICD 0.1.94, cfg 5, no AA, one clean boot). The frame counter (`fps`) cost nothing measurable in
  Quake III and 0.39 % in Quake II (three cells, 0.3 to 0.5 % each). The six-line panel (`full`) cost
  1.4 % in Quake III and 2.1 % in Quake II, about 0.12 ms a frame in both; in DOOM 3 at 12 fps that is
  too small for one run to show (0.1 fps is 0.8 % there). Every overlay process
  drew the panel on every frame (map log: `drawn` = `swaps`, every skip reason 0).
- **Measure an overlay's cost in one boot, interleaved.** The round's own Quake II `full` cell against
  round 1's off cells read 3.2 %, across two boots and two ICD builds; interleaved cells in one boot
  read 2.1 %.
- **The panel is in the engines' own screenshots** (Quake II, Quake III, DOOM 3). Turn it off for
  any capture that will be compared pixel by pixel.
- **DOOM 3 (id Tech 4) takes at most 32 `+` arguments.** `ParseCommandLine` stores each `+` argument
  as a console line in `com_consoleLines[MAX_CONSOLE_LINES]` (32), and id's GPL source has no bounds
  check. A capture command line with 55 (`+wait N +screenshot` 21 times, plus 13 setup lines) killed
  the game at startup with nothing in any log, not even a `qconsole.log`. The same waits written to
  `base\facesky.cfg` and run with `+exec facesky.cfg` worked. Put any long sequence in a cfg.
- **DOOM 3 can outlive a 10 s wait after WM_CLOSE.** The next launch then failed while the old process
  held on, and that run's cleanup deleted its screenshots on the box (already downloaded, so nothing
  was lost). Poll the process list until the image is gone (`wait_gone.py`, up to 240 s), and refuse
  to launch while it still runs.
- **DOOM 3 opens Glide three times a run**: at 640x480 and 1024x768 with no frames drawn, then the
  game. A per-process log shows three sessions; the one with frames is the game.
- **demo1 never goes outdoors**, so it cannot test DOOM 3's sky. Across every 100th frame, face mode's
  only visible change is glass (frames 1400, 1500 and 1700); in those 21-screenshot runs face mode
  took 202.7 s against the default's 201.5 (10.6 against 10.7 fps).
- Quake II's panel reads `1024X768X32` in an "x16" cell, as the 2026-12-15 entry below explains.
- Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1216/glide094/` (README, "Round 2")
  and `.../perf_1216/facesky/`.

### 2026-12-16 (21:30) - V5 6000 (clean-room lane): ICD 0.1.94 ran on `.124` at parity with r10 in the same boot; the DOT3 palette is no longer where DOOM 3's frame goes; face mode drew its cube draws with nothing dropped, but the plan's capture frames hold no sky
- **The release (fork master `867a435`, DLL `679f8c11`) against r10 `def82204`, one boot**, cfg 5 (4 chips,
  no AA), 32-bit, all ours, the ICD as the system ICD, stock DOOM 3 1.3 `demo1`: bump mapping 11.6 = 11.6
  fps at 640x480 (A-B-A-B `RETROGL_DOT3PAL` `fast`/`0`: 11.6/11.5/11.6/11.5), 9.5 against 9.4 at 1024x768,
  default normal maps 12.4 = 12.4, bump pass skipped 13.5 against 13.3; Quake III 1024x768x32 121.6
  against 122.1. Every cell ran, every DOOM 3 context was destroyed cleanly, and every counter the plan
  reads came out as predicted (0 DOT3 states dropped by the vertex-mode gate, 0 point/line runs - the
  final review's fix - 0 offsets left to the per-triangle path, one 47-marker `caps:` line).
  Evidence: `retro-agent voodoo-cleanroom/vcr-kmd/evidence/perf_1216/icd094/README.md`.
- **The palette speed-up is real and small: 5.6 % fewer palette downloads (747,427 against 791,379 per
  demo run) for +0.1 fps** - and `RETROGL_DOT3PAL=nodl`, which sends 188 downloads in the whole demo
  (a deliberately wrong picture; the palettes are still built), reads only 11.8. So on this Athlon XP the
  downloads that remain cost at most ~0.2 fps of DOOM 3's 11.6, and the cheaper builds plus the fewer
  downloads gave 0.1: look elsewhere for the next gain.
- **`RETROGL_CUBEMAP=face` costs nothing at 640x480** (four 11.6s, A-B-A-B; 9.4 against 9.5 at 1024x768)
  and drew 4,512 cube draws (320,114 triangles, 99,172 split along face edges into 209,754 pieces) with
  every drop counter 0. **Do not compare its count with `skip`'s 4,752 dropped one for one**: `skip`
  counts a draw before T&L, face mode at its render start, so a cube draw T&L clips away entirely is
  only in `skip`'s count (the likely 240; not checked).
- **The plan's matched-frame captures (demo1 frames 300 / 900 / 1500) hold no sky**, so they cannot show
  whether face mode's skies are right - only that nothing else changed: `face` is within 4 levels of the
  defaults at 900, and at 1500 within 7 everywhere outside one window at the right edge, where it adds a
  sheen the defaults lack - most likely the first cube-mapped glass reflection on screen, not yet
  judged. Judging the sky needs a capture at frames that look at it. The captures also DRIFT: `def` and
  `reuse`, which draw the same picture, caught the player's hand a few frames apart at 1500; and at 300
  `face` and `reuse` (pixel-identical to each other) are both brighter than `def` and `pal0` on 22 % of
  the pixels, every one brighter and none darker - two switches with nothing in common giving one
  picture, so most likely a light caught at another moment, not what they draw. Compare a pair pixel
  for pixel only where the two runs reached the same frame, and check a difference against a third
  capture before reading it as the switch's.
- **Landing the ICD needed the panel in the same push**: the 47 markers overflow panel 2.3.0's 1,536-byte
  list (it then offers no gated choice), so panel 2.4.2 (8,192) landed with it, its pinned `fxcaps.h`
  copy re-pinned to `867a435`. The SHARE still holds 2.3.0 and the agent's `fxpanel_ensure` copies the
  share's panel onto every 3dfx box: do not open the panel on a box running 0.1.94 until 2.4.2 is
  deployed there (`push_3dfxctl.py --deploy --hold`) or published.


### 2026-12-16 (night) - V5 6000 (clean-room lane, the h5 Glide 094g final review; no hardware): a rollback that reads clean writes no banner, a kill switch stored as a string failed OPEN, and the overlay's TEX line counted backwards
- **A tool that waits for the banner misses a clean rollback.** Our AA filter writes a feeder's
  scaler and reads every chip back; on a mismatch it rolls back, re-reads, and writes `BOARD STATE
  CHANGED` only if the re-read still differs. A clean rollback says `NOT active - rolled back`.
  `v56k_aa_round.py` stopped on the banner alone, so a mismatch, a close-time restore the chip did
  not take or a failed resume went on to the next cell (a new process: the same writes) and the
  round could exit 0. It now stops on every failure line the DLL writes (`AAF_FAIL_RE`).
- **A whole-log substring is not a per-chip proof.** `close_proof` was "`still the resolve filter`
  and `ok (stock scaler)` appear somewhere": in Q4 smoother (chips 1 and 3) chip 1's lines covered
  chip 3's failed restore. The close must now prove each filtered chip the open names.
- **`reg add ... /v AaFilter /d 0` stores the STRING "0".** Our Glide counted the kill switch only
  as a 4-byte REG_DWORD, so a REG_SZ, REG_BINARY, QWORD or failed open read as absent: the filter
  ran and the log said `Diag\AaFilter=(absent)0`. A safety switch that is set but unreadable now
  fails closed and says `UNREADABLE (type, bytes, errors)` (fork `af8d5ce`).
- **Upstream Glide's partial-ROW download counted negative bytes.** `(max_s-min_s)*rows*4`, with
  min_s already in bytes and max_s in dwords, is negative for any row past a quarter of its level -
  our ICD's lightmap rows - and the overlay reads a counter that went backwards as a reset: TEX 219,
  175, 131, 87, then ~135,000 KB a frame for 4 (fork `57fed0a` counts the dwords sent).
- **tbext sets `curBuffer = 0xffffffff`,** so "is the back buffer" is false in every texture-buffer
  frame: test the texture buffer first. And `|| num_buffers < 2` (true in any single-buffered
  session) let the overlay draw right after a texture render, into texture memory (fork `db99bd6`).
- **A screenshot phase is a launch too.** Each capture of a filter round opened Glide with the filter
  on (640x480 in no cell) and nothing read its log. An `--aaf` round now takes none unless asked, and
  then judges each one like a cell.
- **A diff that read nothing reports "identical".** A per-function objdump diff matched no instruction
  lines (they start at column 0) and called all 595 functions equal; it now refuses a run with no
  instructions. The real answer: three functions differ, as the fixes predict. retro-agent
  `vcr-kmd/evidence/perf_1216/glide094/final_review_094g.txt`, `docs/research/doom3-v5/impl-glide094.md`
  section 2a; fork `retro3dfx-094g` `cc72588`.

### 2026-12-16 (night) - ICD 0.1.94 final review (clean-room lane, off-box): a deferred drawer under a per-primitive state, an edge order by index, a render-start decision that sees the previous draw, and two guards that could not fail
- **A binner that draws LATER draws under whatever raster state is current THEN.** `RETROGL_CUBEMAP=face`
  bins a draw's triangles and drew them at the render finish; the auditfix group made the cull mode and
  depth bias per raster primitive (culling and the bias for triangles only). Mesa batches consecutive
  glBegin/glEnd pairs - and display lists - into ONE vertex buffer, so `[GL_TRIANGLES, GL_LINES]` drew
  every binned triangle unculled at bias 0, and under GL_EQUAL a split piece after the line lost its
  relax. The integration note had called the pair "sound" on the premise that the finish follows the
  triangle level - nothing had drawn a mixed buffer through it. Fix: draw the bins when the raster
  primitive LEAVES GL_TRIANGLES (`fxcube.c fxcfLeaveTriangles`, counted). Lesson: anything deferred
  must be flushed at every state change that its contents depend on, not only at the end - and a
  "found sound" needs a run, not an argument (the host harness that ran it showed the defect at once).
- **An order picked by element index is not a property of the geometry.** The binner cut a shared edge
  from its lower-INDEX end so two triangles agreed bit for bit - true only when both index the same
  vertices; glDrawArrays, immediate mode, the compaction's gather chunks and two draws give separate
  copies (t against 1 - t: 146,072 mismatched points over 49,270 in the test). Order by the VALUES
  (`fxcube.h fxcf_first`: the bits as unsigned - no float compare, so -0, NaN and -ffast-math are safe).
- **A decision taken at `Render.Start` sees the PREVIOUS draw's raster class.** Mesa calls Render.Start
  before the first PrimitiveNotify, so `fxs2Begin` programmed (and counted) the class the last draw
  ended with: a triangles-only split after lines counted a point/line run that never happened - the
  auditfix probe read 8 for 4, in the very log the .124 plan's "0 point/line run(s)" criterion reads.
  Read the buffer's first primitive (`fxs2_first_class`); `GL_NONE` is `GL_POINTS` (0), so "none" is -1.
- **Two guards that could not fail.** The merge guard checked distinct codes, distinct counters and
  conversions = arguments - two counters trading places passed it (pin each label to its argument);
  and it decided whether to run by finding the name its first check guards, else read the SHARED clone
  - a tree that lost the fix passed by reading another tree (gate on git history, choose the tree by
  existence). Both shown by running the old test on mutated trees. Details: `retro-agent
  voodoo-cleanroom/docs/research/doom3-v5/impl-icd094.md` section 3b; build `679f8c11` (fork
  `retro3dfx-094` `867a435`), NOT yet on hardware.


### 2026-12-16 (evening) - V5 6000 (clean-room lane, the h5 Glide 094g integration; no hardware): three tracks' tests against one merged bench tool, and a switch stored for one Glide feature lands in another feature's rounds
- **A clean git merge of a shared tool says nothing about each track's tests.** The OSD, Quincunx
  and asm tracks each changed retro-agent's `v56k_aa_round.py` against their own copy. Merged
  without a conflict, the round's preflight now reads every glide and environment key through the
  agent (Quincunx's `--aaf` leftover check). The asm track's stop-test harness makes every agent call
  raise, so on the merged tool every key read as UNREADABLE and the preflight refused: all 11 of its
  tests failed. The integrator has to run every track's tests against the merged tool. retro-agent
  `tests/python/test_v56k_aa_round_stop.py` now answers that read as a clean box.
- **One Glide DLL, three features, one `hwcGetenv`: a switch stored for one feature lands in
  another feature's benchmark rounds.** The round tool refused a stored `FX_GLIDE_AA_*` only. On the
  094g Glide a stored `FX_GLIDE_OSD` would draw the panel in every cell of the "off = old" round (on
  the new DLL and not the old), and `FX_GLIDE_NO_CPU_EXTENSIONS` would turn the asm arm's 3DNow! off,
  on no row. The preflight now refuses those too (`GLIDE_SWITCHES_NOT_STORED`), and never deletes one.
- **A command printed for a person to run later must carry the environment the script ran under.**
  The asm A/B prints `python3 .../ab_check.py post ...` after a stopped round. Run by hand after
  `run_ab_094g.sh` (whose C arm is the 094g build, `AB_C_MD5`), it compared `system32` with the
  deployed `0fa2da0a` and reported the right DLL as a finding. It is now prefixed `AB_C_MD5=...`.
- **LFB-DSTALIGN costs the C build nothing, measured:** after merging `b11235b` the 094g C variant
  is the earlier build in every section (`glide_dll_check.py --same-code`: 0 differing bytes); the
  asm variant differs in exactly the two `test` immediates of `__grLfbWriteRegion` (its `%edi`
  tests read `2 4 2 4 4 4`, were `2 4 2 4 1 1`). Fork `retro3dfx-094g` `dd7bd26`; retro-agent
  `vcr-kmd/evidence/perf_1216/glide094/`, `docs/research/doom3-v5/impl-glide094.md`.

### 2026-12-16 (evening) - ICD 0.1.94 integration (clean-room lane, off-box): four tracks merge textually cleanly and still break three ways only the merge can; the Wine probes must draw DOOM 3's bump pass as DOOM 3 does
- **Two tracks took the same drop-reason code.** The auditfix group (a DOT3 state `fxd3_state_served`
  refuses) and the cube track (`FXD3_WHY_CF_NOTREADY`) both set `d3why` 4; merged, the first branch of
  `fxRunPipeline`'s skip block that tested 4 counted one reason as the other in the totals line the
  hardware plan reads. Auditfix's reason is now `FXD3_WHY_D3_UNSERVED` (7);
  `retro-agent tests/python/test_icd094_merge_source.py` checks every reason has its own value and
  counter, and fails on git's textual merge. Lesson: a per-track "next free code" is not free after a
  merge - name the codes and test them as a set.
- **A 22-argument log line nobody type-checks.** Three tracks added counters to the same `doom3 totals`
  `rgl_log` call. `rgl_log` / `rgl_sync` (`fxrlog.h`) and the `rgl_log_x` / `rgl_sync_x` declarations are
  now `format(printf, 1, 2)` - mingw maps it to msvcrt's `ms_printf` - so `-Wall` checks every call; the
  merged tree had no mismatch, the object code is identical with and without the attribute (`objdump -d`
  of the seven files), and a dropped argument is reported.
- **A harness that links with `--unresolved-symbols=ignore-all` turns a new global into SIGSEGV.** The
  cube track's real-driver harness compiles the true `fxddtex.c`/`fxdd.c`/`fxtris.c` and ignores what it
  does not define; the merged files reference the palette track's `fxd3p_gen` and the auditfix counters
  (defined in `fxsetup.c`, not compiled), so each was address 0 and the first `fxDDTexDel` died - 38 of 39
  checks never ran. The test caught it only because it requires every check's own line; a harness that
  counted failures alone would have passed. The harness now defines them.
- **The vertex-mode DOT3 gate drops the Wine probes' bump passes.** After the merge, `d3pal_wine.sh` and
  `tnlreuse_wine.sh` failed: every vertex-mode DOT3 draw of both probes was dropped ("24 dropped (a
  unit-0 env, colour mask or lighting the emulation does not reproduce)"). Correct: the vertex mode is
  right only with no R, G or B written (the palette holds half a ratio only the alpha combine doubles),
  and the probes wrote RGBA. DOOM 3's ARB-path bump pass writes alpha alone (`GLS_COLORMASK`) under a
  white colour; the probes now do too, and all three harnesses PASS on the merged build `be8b587e`
  against r10. A probe of a gated path must state the gate's inputs.
- **Panel 2.3.0 cannot carry 0.1.94's capability list**: 47 markers, 1,561 bytes, against its 1,536 - it
  then offers no gated choice at all. Panel 2.4.x (8,192) first. Details: `retro-agent
  voodoo-cleanroom/docs/research/doom3-v5/impl-icd094.md`.


### 2026-12-16 (evening) - V5 6000 (clean-room lane): no framebuffer read shows the 4-chip AA picture - at cfg 7/8 glReadPixels is chip 0's RAW sample, cfg 6's read is the one hardware merge a read sees, and Glide's only software combine zeroes READ_EN (retro-agent `voodoo-cleanroom/docs/research/doom3-v5/impl-aafscan.md`, glide fork `retro3dfx-aafscan`)
- **"Glide's AA read-back combines the samples in software" is WRONG for our stack.** Our ICD's
  glReadPixels (`fxDDReadPixels8888`) takes `grLfbLock(READ_ONLY, BACK, ANY, UPPER_LEFT)` and copies;
  neither the ICD nor `grLfbLock`/`grLfbReadRegion` combines anything. Under vcr-kmd's vendor recipe the
  depth aperture covers every tiled buffer at cfg 7/8, so the read returns chip 0's primary sample, raw
  (3dfx's NT miniport `SLIAA.C:2384-2390`: "we just punt and only return aliased data"); at cfg 6 (base =
  tile mark, DIV4) it IS the owning SLI pair's merge, `(2A + 2B) >> 2`. A cfg 7 "read-back" compared with
  a cfg 7 reconstruction compares an output with one of its inputs.
- **Glide's only per-chip read is forbidden**: `hwcAAReadRegion16` (reached only via
  `FX_GLIDE_SCREENSHOT_KEY`) remaps every chip's memBase1, turns snooping off and writes 0 into
  `cfgSliLfbCtrl`/`cfgAALfbCtrl`/`cfgAADepthBufferAperture` on every chip; on vcr-kmd the zeros pass -
  READ_EN off mid-session, the state of every September AA freeze. vcr-kmd maps all slaves' memBase1 at
  one address: a slave's frame is not addressable at all.
- **So the scan-out picture is rebuilt, not captured**: chips 1-3 by permutation (one process per sample,
  `FX_GLIDE_AA4_OFFSET_X0/_Y0` = chip c's string - at 32 bpp the aaCtrl offset is the only per-chip
  difference), each frame read only through the proven lock and only while every chip's
  `cfgAALfbCtrl`/`cfgAADepthBufferAperture` equal the traced vendor values (cfg 7 `0xdf1ee000` /
  `0xcf1ee000` + `0x400031ee`; cfg 6 `0xdf8f6000` + `0x4f7647f6`; cfg 8 `0xde3dc000` / `0xce3dc000`); the
  stock merge is checkable only as cfg 6's read merge against the model of it (V4).
- **Stock 4x at 32 bpp in OUR fork runs the 2x2/4x1 dither-subtract overlay filters** (minihwc.c's
  32-bpp POINT branch excludes 4 chips with >= 4 samples; 3dfx's `MINIHWC.C:4176-4179` forced POINT):
  traced `vidProcCfg` `0x026e0181` at 1280x960 = mode 10. Whether they change a 32-bpp picture is
  unmeasured; `SSTH3_OVERLAYMODE=-1` removes them for an A/B.
- Not yet run on silicon (dump + model built 2026-12-16; `v56k_aa_round.py --aa-dump`, attended first).


### 2026-12-16 (evening) - V5 6000 (clean-room lane): a test that decides whether to run by looking for its OWN fix skips when the fix is reverted - gate on history; the 3dfx Control Panel's 1536-byte marker list overflows when three 0.1.94 ICD tracks merge; a vertex-only recorder cannot see a stale state
- **A guard must not decide whether to run by looking for the fix it guards.** The 0.1.94 audit-fix
  tests ran only where `t_array_api.c` contained `tnlc_realloc(` (so that they skipped on the 0.1.93
  clone): with the fix reverted - the use-after-free back on the default path of every OpenGL process -
  four test files gave 31 passed, 46 skipped, 0 failed. Gate on WHICH RELEASE the clone is instead:
  `retro-agent/tests/python/icd_fork_history.py` asks the fork clone's git history (HEAD descends
  from the fix commit, or a commit carries its subject line - a cherry-pick, a rebase, git's squash
  message), so the same revert FAILS (3 failed + 38 errors). A squash given a NEW message is the one
  landing it cannot recognise: add the landed commit to the helper. The same shape fits every
  "skip on an older clone" gate in this suite.
- **The 3dfx Control Panel keeps NO capability marker when its list overflows** (panel 2.3.0, the
  published one: `CTL_CAPS_MAX` 1536 bytes, fail-closed) - every gated choice disappears with nothing
  said. ICD tables, measured with the panel's own collector: 0.1.93 r10 1259 bytes (38 markers), the
  0.1.94 reuse branch 1395, palette 1392, cube 1292; reuse + palette + cube MERGED 1561 - over;
  compactfix + palette + cube 1425. Panel 2.4.0+ (`worktree-panel24`) holds 8192 and keeps what fit, but
  is not published. Rule: land compactfix, or publish panel 2.4.x before an ICD with the union reaches a
  box. `retro-agent/tests/python/test_icd_caps_fit_panel.py` runs the TRUE collector over the clone's
  TRUE table (at a landing, the merged one) and fails the overflow.
- **A recorder that hashes only vertices cannot prove a state change harmless.** The afternoon entry's
  "0.1.94 sends the r10 release's stream with `RETROGL_DOT3=skip`" was the VERTEX stream: the fake
  glide3x took every state call as a no-op, so a stale state left by a dropped draw could not show.
  `glide3rec_gen.py` now also hashes the effective Glide state per draw (state calls per TMU, enables,
  texture sources by format and LODs - not address -, palettes and fog by content). Result against r10:
  the same everywhere except, with `RETROGL_DOT3=skip`, the palette at 170 of 2095 draws (r10 still
  downloads the DROPPED paletted normal map's palette), none of which samples a palette - checked draw
  by draw. Look at paletted surfaces after dropped bump passes in the `.124` captures.
- **Rehearse a three-way landing before the lead does it**: merging reuse + palette + cube in a scratch
  `git clone --shared` (the shared clone untouched) checked the merge notes and found the Wine runner
  could not parse the cube track's longer `doom3 totals` line - fixed before it failed a real run.


### 2026-12-16 (afternoon) - V5 6000 (clean-room lane, the asm h5 Glide A/B; no hardware): the A/B round ran on after THE BOARD IS WEDGED, and the GCC LFB row copies never aligned their 8-byte stores
- **`v56k_aa_round.py` never read a cell's exit status.** After `v56k_bench` printed `THE BOARD IS
  WEDGED - Glide will not initialise at all ... Reboot the box` and exited 4, the round launched
  every remaining cell - each a fullscreen mode switch and a `grGlideInit` on that board - and
  returned 0 (shown offline on the A/B's own cells: 15 more cells, 8 on the asm DLL). A wedge one
  safe-reboot clears can become a box that needs its power cut. Now a wedge always stops the round
  (exit 10) and `--stop-on-cell-failure` stops it after any failed cell (non-zero exit, timeout, no
  fps). retro-agent `scripts/benchmarks/v56k_aa_round.py`, `tests/python/test_v56k_aa_round_stop.py`.
- **The bench lanes overwrite the ICD whenever its md5 differs, and their only guard compares
  version tags** - every 0.1.93 build r1..r10 reads `0.1.93`. A DOOM 3 run given the wrong 0.1.93
  build silently replaces `.124`'s system ICD (`system32\retroicd.dll`, every OpenGL title's), and a
  Quake run the game-local `retrogl.dll`. The asm A/B (`perf_1216/asmglide/run_ab.sh`) now refuses a
  box ICD that is not `ICD=` (`ALLOW_ICD_RESTAGE=1` when it is meant).
- **h5 `glfb.c`: the GCC `MMX_DSTLINE4`/`FPU_DSTLINE4` tested `testl $1, %edi`** where 3dfx's MSVC
  and Watcom versions test `edi, 4`. An LFB pointer is dword-aligned, so the step that 8-aligns the
  destination never ran: a 32 bpp `grLfbWriteRegion` row at an odd pixel stored every
  `movq`/`fistpq` 4 mod 8 (asm builds only; the pixels were right). Fixed in place, fork
  `retro3dfx-asm-104fa84` `b11235b` (voodoo-cleanroom README 16.1 H11); our ICD never calls
  `grLfbWriteRegion`, so the A/B does not reach it.
- **The alignment of i386 asm can be TESTED on the x86-64 dev host.** It has no 32-bit libc, but a
  freestanding program links (`gcc -m32 -ffreestanding -c` + `ld -m elf_i386 -nostdlib`, a raw
  `int $0x80` exit) and runs, and with EFLAGS.AC set (Linux keeps CR0.AM on for ring 3) any
  misaligned access raises SIGBUS - an MMX `movq` and an x87 `fildq`/`fistpq` 4 mod 8 included.
  retro-agent `tests/python/test_h5_lfb_dstalign.py` runs the macro text from the fork commit that
  way: exact rows, no misaligned access, and the old macros caught.

### 2026-12-16 (15:52) - V5 6000 (clean-room lane): the first scaler-writing AA resolve filters on a 4-chip board - Quincunx-class `qx_sharp` (chip 1) and `qx_smooth` (chips 1 and 3) - ran ACTIVE in every cell at cfg 7, were restored and read back at every close, and nothing froze (attended)

- **What was at risk:** the filter sets feeder chips' overlay scalers to H+V bilinear with a
  second-line fetch - a video state never run on a V5 6000 - and one slave video-timing field has
  hard-frozen this PC before (the `cfgSliAaMisc` `vga_vsync_offset` entry). Rounds B and C, the first
  run of each filter, ran with the user at the box: our h5 Glide `13812fea` (fork
  `retro3dfx-quincunx` `1addbe8`) as `system32\glide3x.dll`, each round on its own clean boot,
  `Diag\SliAA` armed for that round only and read back 0 after.
- **Result:** every cell's `C:\glideaa.log` reads the filter active (B: chip 1, 5 register writes;
  C: chips 1 and 3, 10 writes), no `BOARD STATE CHANGED`, every close restored the stock scaler and
  read it back; the agent answered throughout. Quake III 1024x768x32 25.2 / 25.4 fps, 800x600x32
  46.5 / 46.7, 1024x768x16 57.3 / 57.5 (B / C).
- **Not shown:** the filter's cost - control round A has not run, these cells carry
  `FX_GLIDE_TRACE=2` and ran on the ICD 0.1.94 T&L-reuse build `79ebc029`, and the plan's 32.9 fps
  reference ran on another ICD; and the picture - it exists only at scan-out, so no screenshot can
  show it, and the user's verdict on the CRT is not recorded yet.
- **So:** per the plan, rounds A, D, E and F may now run unattended. Glide 094 carries this filter;
  its own first filter rounds stay attended (a different build, `impl-glide094.md` section 7).
- Evidence: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1216/quincunx/` on branch
  `worktree-quincunx` (`fde2e6c7`), which reaches master with Glide 094.

### 2026-12-16 (afternoon) - V5 6000 (clean-room lane): our h5 Glide's on-screen statistics (`FX_GLIDE_OSD`, fork branch `retro3dfx-osd` `60f2a0e`, not yet on silicon) - GetAsyncKeyState's high bit never sees the agent's UIKEY; a separate string literal's leading byte is the linker's choice; the C triangle setup never counted grDrawTriangle; code after TRISETUP costs its tail call; fogMode is per chip under AA; an md5 reproduces only at the same output path

- **`GetAsyncKeyState`'s high bit ("down now") alone cannot see a press and release that both fall
  between two polls.** The agent's `UIKEY` sends `keybd_event` down and up back to back
  (`retro-agent/agent/src/input.c` `send_key_press_ex`), and a human tap shorter than a frame (DOOM 3
  runs ~10 fps on the V5) is gone by the next swap: a once-per-swap hotkey on that bit reads "0 toggles"
  while working exactly as written. Use the low bit ("pressed since the last read") too: a press = down
  now and up at the last poll, OR up now, up at the last poll and pressed since. Read the key once when
  the session opens - the low bit stays set from a press long before (nobody read it), and would
  toggle at the first swap. The low bit is global: any reader of that key clears it (Win32's own
  caveat), so a game that polls the same key takes quick taps first. Found by the review of
  `7889f81`; fixed in `60f2a0e` (`gosd.h` `gosd_key_press`/`gosd_key_poll`/`gosd_key_prime`).
- **A separate string literal's leading byte is the linker's choice.** In both `7889f81` builds the
  linker put `"RETRO3DFX_CAP:FX_GLIDE_OSD=0"` straight after `gosd_frame_name`'s six-pointer table
  (the byte before it `0x62`, the image base's high byte), and the 3dfx Control Panel (2.3.0
  `ctl_caps_collect`) takes a marker only after a NUL: 11 of the 12 markers were visible. Capability
  markers belong in ONE array that starts with a NUL and separates every marker with one
  (`"\0RETRO3DFX_CAPS 1" "\0RETRO3DFX_CAP:..." ... "\0"`, `__attribute__((used))`) - every marker
  then has its own NUL before it wherever the linker puts the array. `retro3dfx-quincunx` hit the same
  with `hwcaaf.c` (a `0xff` before a marker). Panel 2.4.0's binary-lookback rule happened to accept
  the pointer-table case; a table whose bytes are all text would hide the marker from it too.
- **Our h5 Glide's C triangle setup never counted `grDrawTriangle`** - the asm setup does
  (`xdraw2.asm`, `STATS 1`), so `grGet(GR_STATS_TRIANGLES_IN)` misses every independent triangle in the
  C build (the one `.124` runs), and our ICD's indexed path (DOOM 3's) is all independent triangles.
  The OSD counts it only while `FX_GLIDE_OSD=full` is live (`GR_OSD_TRI`).
- **Code placed AFTER `TRISETUP(a, b, c)` in `grDrawTriangle` turns its tail `jmp` into a call plus a
  re-push** (objdump): a per-triangle hook goes BEFORE the setup call, where the C build keeps `jmp *%eax`.
- **Under anti-aliasing `fogMode` is written per chip** (`distate.c`, the dither rotation), so its
  shadow does not equal what each chip holds and a broadcast restore from the shadow would flatten it.
  Anything that saves and restores registers at swap time must leave `fogMode` alone under AA (the OSD
  refuses AA sessions outright); `_grLfbLock`'s `fbzMode` is the other register written behind its
  shadow (the OSD skips a frame with an LFB lock held).
- **A Glide DLL's md5 reproduces only at the same absolute output path.** `--enable-auto-image-base`
  derives the image base from the output file name given to the linker (`build-stack.sh`'s
  `dual_abi_relink` passes the checkout's absolute path), so a rebuild in another checkout relocates the
  whole image (ImageBase `0x681c0000` against `0x626c0000`, 18,353 bytes different, imports and exports
  identical); at the same path a rebuild still differs in 6 bytes (the COFF and export-directory
  timestamps, the header checksum). Check a deployed file against the md5 of the file that was copied;
  compare builds by imports, exports and disassembly.
- Builds of `60f2a0e` (retro-agent `worktree-glideosd` `voodoo-cleanroom/out/`): C variant
  `glide3x_h5_osd.dll` md5 `6de3cc7d` (the one to test), asm variant `700c4f9f`. Tests:
  `retro-agent/tests/native/test_h5_glide_osd.c`, `tests/python/test_h5_glide_osd.py` (it runs the
  panel's own scanner over every built OSD DLL). Design note and hardware plan:
  `retro-agent/voodoo-cleanroom/docs/research/doom3-v5/impl-glideosd.md`.

### 2026-12-16 (afternoon) - dev host `.132`: with the RTX 5090 off the bus, the GDM greeter ending wedged systemd-logind holding the console lock; the journal died and no system service could start, while every fleet service kept running (host, not a driver lane)
- **Trigger, 12:38:** the greeter's session ended, and its VT went back to text mode. fbcon rides on the dead card's fbdev: `/proc/fb` lists only `nvidia-drmdrmfb`, and `nvidia_drm fbdev` defaults to 1. So logind spins in `EvoCheckNotifier`, holding `console_sem`. This is the 09-28 signature 2 chain, but with no reboot involved.
- **What it broke:** every `tty_open` queues behind logind: every PID 1 `systemd-executor` (comm `16`), the new greeter, `pgrep`, and `ps -o args`. journald died and cannot be restarted, `loginctl` times out, and the status wall froze. The evidence is in `/var/log/kern.log`, which rsyslog keeps writing after the journal stops: look for `blocked on a semaphore likely last held by task systemd-logind`.
- **The user manager also stalled.** Every line it logs to the full journal socket waits out systemd's 10 s send timeout, so `systemctl --user` took 10-40 s and `host-duties.py` printed the running chat brain as DOWN. `systemd-analyze --user set-log-target null` (runtime only) made it answer in 0.0 s again. User units still start.
- **Two code fixes in retro-agent:** `host-duties.py` now reads "could not ask" as `unknown`, not DOWN. The collector abandons a child that cannot die: `subprocess.run(timeout=)` kills an overrunning child and then waits for it with no limit, and a D-state child never dies.
- **Recovery:** a cold power cycle, which also revives the card. Do not `sudo reboot`; it hangs on the same lock. Do not restart the greeter while the card reads `ff ff ff ff`. The full entry is in retro-agent `docs/host-issues-log.md` (2026-12-16 12:38:12). Candidate prevention, not applied: `nvidia-drm.fbdev=0`.


### 2026-12-16 (afternoon) - V5 6000 (clean-room lane): ICD 0.1.94 `RETROGL_DOT3PAL` - DOOM 3's DOT3 palette built in integer arithmetic bit-exact to 0.1.93's and sent only when the card's 6-bit table changes; the V5 bench refuses an older reference ICD in the same boot and keeps no ICD totals
- **`x / 255 == (x + 1 + (x >> 8)) >> 8` for every x in [0, 65534]** (checked exhaustively; 65535 is the
  first miss), and the vertex mode's per-entry division `(n * 255 + z) / (2z)` is one 32x32->64 multiply
  by `ceil(2^32 / 2z)` for n <= 255 and 32 <= z <= 255 (exact: the numerator times the reciprocal's
  excess stays below 2^32). 0.1.93 built every DOT3 palette with a `divl` per entry (~40 cycles on the
  K7), ~370 palettes a frame of DOOM 3. Fork branch `retro3dfx-094-palette` (`c1395e9`), built `d473a9a6`;
  NOT yet run on hardware.
- **h5 Glide's 6666 palette download keeps only the top six bits of each channel and broadcasts to both
  TMUs** (`gtexdl.c` `_grTexDownloadPaletteExt`; `GLIDE_POINTCAST_PALETTE` is not defined): a palette
  equal to the table under `0xFCFCFCFC` changes nothing on the card, and one "a DOT3 palette is in the
  table" flag per context is enough. Partial downloads are not worth it: two ADJACENT texels of DOOM 3's
  32x32 normalisation cube still differ in 68 of 256 entries at six bits.
- **A DOT3 draw whose light vectors disagree gets the flat palette (every entry 1.0) whatever its light
  texel and source table**, yet 0.1.93 keyed it by the texel, so a skinned model's run of draws re-sent
  the same table every draw. **Mesa hands a unit whose texcoord array is disabled to the pipeline as a
  STRIDE-0 vector** (the current texcoord): 0.1.93's `fxd3_mean_dir` read that as "no light" and the draw
  kept another surface's palette. Both fixed in 0.1.94, with a texture palette rewritten in place (same
  address) no longer keeping a stale DOT3 palette.
- **The V5 bench refuses to stage an OLDER ICD version over a newer one** (`v56k_bench.py`
  `guard_icd_downgrade`): a same-boot reference round with the release (0.1.93 r10) after an
  experimental 0.1.94 needs `V56K_ALLOW_ICD_DOWNGRADE=1`, or every reference cell is refused. A
  same-version reference (r8 after r10, both "0.1.93") passes, which is why no earlier plan hit it.
- **The bench deletes `C:\retrogl.log` before every cell and keeps no copy**: the ICD's totals lines only
  survive in runs that download that log - the matched-frame captures (`d3shots_093.py`). And
  `d3shots_093.py` puts back the ICD copy it keeps beside itself (in the main tree an old 0.1.93 r4):
  end every capture run by staging the release ICD and reading it back.
- **Off the box, a recording fake glide3x under Wine can compare the palette the card would hold at
  every draw** (`retro-agent/voodoo-cleanroom/tools/d3pal_wine.sh`): 0.1.94's `fast` and `0` gave the
  card the same table and vertices at every draw, and the r10 release's except at the two fixed cases.
  Probe trap: a 2x2 `GL_RGB` texture has 6-byte rows, which GL's default 4-byte `GL_UNPACK_ALIGNMENT`
  reads padded - the probe's "one-colour" cube was not one colour, and only the ICD's own
  `cube objects classified` line showed it.


### 2026-12-16 (afternoon) - V5 6000 (clean-room lane): Mesa 6.2's `_mesa_realloc` frees the old block when it FAILS - 0.1.93's compaction kept the freed pointer (fixed in 0.1.94); the clipper rewrites clip codes; transformed-vertex reuse measured no gain on `.124`
- **`_mesa_realloc` (`main/imports.c`) frees the old block even when its malloc fails, and returns
  NULL.** A caller that keeps its pointer and size on NULL ("the grow failed, take the old path") is left
  holding a FREED block: the next call that fits the old size writes into freed memory, the next grow
  frees it a second time. ICD 0.1.93's `RETROGL_TNL_COMPACT` - on by default in every OpenGL process - had
  four such grows (index list, stamp, remap table, gathered arrays) and `fxd3PaletteForDraw` one more. An
  out-of-memory glDrawElements in a fragmented 32-bit process would have corrupted the heap silently and
  crashed somewhere unrelated later. 0.1.94 (fork branch `retro3dfx-094-reuse` `6caafb4`): the grows go
  through `tnlc_realloc` (C realloc's contract: on failure the old block is untouched), the palette drops
  its pointer. Upstream's own `p = _mesa_realloc(p, ...)` callers are fine - they rely on the free.
  **Lesson: Mesa 6.2's allocator wrappers do not have libc's contracts - read `imports.c` before relying
  on one.** Test: `retro-agent/tests/python/test_icd_compact_real_mesa.py` runs the compaction region
  verbatim over an allocator that fails one malloc and quarantines every freed block behind a canary.
- **Mesa 6.2's clipper ORs plane bits into the clip codes of the ORIGINAL vertices it visits**
  (`t_vb_cliptmp.h` `POLY_CLIP`). It re-derives the bit with `IS_NEGATIVE`, which disagrees with the clip
  test for a vertex ON a plane with a -0.0 distance (two user clip planes share `CLIP_USER_BIT`, too). So
  anything that keeps a vertex stage's clip codes for a later draw must keep a copy taken BEFORE the
  clipper runs - `RETROGL_TNL_REUSE` does (`reuse_codes`, put back on every reuse).
- **Transformed-vertex reuse across DOOM 3's passes (`RETROGL_TNL_REUSE`) gave NO measurable gain on
  `.124`** (build `79ebc029`: 640x480 bump ON 11.1 / 11.1 fps off against 11.0 / 11.1 on, A-B-A-B; 1024x768
  9.4 against 9.4; Quake III 121.4 against 121.8, never keyed). The vertex transform DOOM 3 repeats per
  light pass is not where this Athlon XP's frame time goes (research r07 had estimated +1.5-3 %). The
  switch stays opt-in, default off; that run did not capture `C:\retrogl.log`, so how often it reused on
  the card is unrecorded. Evidence `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1216/tnlreuse/`.
- **Log hygiene in the ICD:** the msvcrt of Windows 98 and XP has no `%llu` - print 64-bit counters as
  doubles (`%.0f`, exact below 2^53) or through a decimal routine (0.1.93's 32-bit compaction sums would
  have wrapped after about an hour of DOOM 3: 206 M indices a demo1 run); and the `caps:` line of
  `C:\retrogl.log` silently stopped at 1024 bytes in 0.1.93, dropping the `RETROGL_TNL_*` markers - it now
  continues on a second `caps:` line.
- **A dropped DOT3/cube draw (`RETROGL_DOT3=skip`, cube skips) still had its texture units set up**: its
  normal map was downloaded when not resident and stamped as just used - ranking it above textures that
  ARE drawn when the texture manager evicts - before the drop. 0.1.94 drops right after the
  classification and leaves the state pending for the next drawn draw.
- **A vertex stream can be proven identical OFF the box**: a recording fake `glide3x.dll` under Wine
  (`retro-agent/voodoo-cleanroom/tools/glide3rec_gen.py`, `tnlreuse_wine.sh`, the probe `tnlreuse_probe.c`)
  captures every vertex the ICD hands Glide, so two ICD builds or two switch values compare bit for bit
  with no card. 0.1.94 sends the 0.1.93 r10 release's VERTEX stream with reuse unset, `RETROGL_DOT3=skip` included (the state: the evening entry above - this recorder hashed vertices only).

### 2026-12-16 (12:30) - Voodoo 2 lane: Kingpin, Rollcage and Forsaken run from a LIBRARY sync; a killed game keeps its sound playing (a looping DirectSound buffer, CD music from DT's drive); Win98's redirector wedged and the agent's DIRLIST reported the unreachable folder as EMPTY

- **Kingpin, Rollcage and Forsaken, from a library sync** (a W98BUILD clone with DAEMON Tools 3.47, agent
  1.105.1): the three trees in a test library - GAMESYNC 3/3 titles, 9,464 files, 0 failed - then each
  desktop shortcut run the way a double-click runs it. CDFIND9 found KINGPIN, ROLLCAGE and FORSAKEN at F:
  within 4 s. Kingpin (3dfx MiniGL) reached its title and main menu, and Forsaken (Direct3D, `-dev1`) its
  Probe logo and 3D main menu, with `mci\cdaudio` "Default Drive" `01` during both runs and `00` after.
  Rollcage (Glide) went through its own launcher dialog (Return = Play), menus and driver select into a
  League race with the lap clock running, its launcher having written `Installer\Source` = `F:\DISK1\`.
- **Forsaken's CD music plays from the mounted image, and outlives the game**: it was playing at the main
  menu by 75 s (RMS 1170-3770 against the clone's idle floor of 234) and kept playing after the game was
  killed - DT's virtual drive plays a track by itself, like a real drive - until `DAEMON.EXE -unmount 0`,
  which dropped it to the floor at once. A disc game that crashes or is killed on `.243` can leave its
  music playing until the next mount.
- **A killed game can also leave its DirectSound buffer LOOPING on the SB16**: after a PROCKILL of
  Rollcage the clone played a steady tone (RMS ~1660, ~655 Hz) for as long as anyone listened, and any
  wave playback (`SNDREC32 /play /close DING.WAV`) reset the device. So a harness that records audio needs
  BOTH resets between titles - a wave playback and an unmount - or the next title "has sound" that is not
  its own. (`SNDREC32 /close` leaves its window open on Win98, too.)
- **Win98's SMB redirector wedged while the dev host was out of memory** (swap 8,186 of 8,191 MB; a
  background job was reaped for memory): in the DX7 clone every UNC path then failed with error 53 ("The
  computer name specified in the network path cannot be located"), `net use` showed the share mapping
  Disconnected, and GAMESYNC refused six runs in a row with `NOT SYNCING: the published gate verdicts could
  not be read (error 53)`. The other clone's DIRLIST of a share folder timed out at the same time. The NAS
  was fine: it answered this host over SMB1 on 445 AND as a NetBIOS session on 139, the port Win98 uses.
  A guest REBOOT cleared it (`net view` listed the shares 49 s after). Why it wedged is unproven (likely
  the host stall dropped the sessions). **On `.243` that GAMESYNC message can mean the box has lost the
  server, not that the verdict file is bad - run `net view \\192.168.1.122` before anything else.**
- **DIRLIST reports an unreachable folder as an EMPTY one**: `agent/src/files.c` answers `[]` with a
  success status whenever `FindFirstFileA` fails - unreachable server, missing folder or access denied -
  and logs no error code. During the wedge, DIRLIST of a library holding three titles answered `[]`.
  Recommendation, not done (every DIRLIST caller must be checked first): answer an error naming
  `GetLastError()` for anything but an empty match.
- Tooling note: the agent keeps ONE rolled log, `agent.log.1` (`agent/src/log.c`), so a check for "this
  boot's start line" that reads only `agent.log` goes blind on a box that has been up long enough.

### 2026-12-16 (midday) - V5 6000 (clean-room lane): ICD 0.1.93's DOOM 3 bump pass never sampled the bump map at the surface, and its normalisation cube was stored garbled - both fixed in 0.1.93 r10
- **Found by an adversarial audit, not by the pictures** (40 findings confirmed, 5 refuted; record
  `retro-agent/voodoo-cleanroom/docs/research/doom3-v5/audit-0.1.93.md`). The r1-r8 "bump mapping ON"
  numbers (11.3 / 9.5 fps) and captures were taken on a lookup that read the normal map at the LIGHT
  vector: a DOT3 draw has both GL units enabled, so `fxChooseVertexState` swapped the sources and unit
  1's light vector reached ST0, which the single-TMU normal map samples. The relief I described from the
  captures ("on the floor tiles") was the diffuse map's own seams. **Lesson: when a pass is emulated
  with a consumed unit, the vertex EMIT must be told too** - teaching only the classifier and the
  texture setup left the emit on the GL-enabled units.
- **Mesa 6.2's `_mesa_texstore_rgba` is only correct for a 4-component BASE format.** It copies
  `components(base)` bytes per texel of a temporary image it already expanded to four, so a GL_RGB8 face
  stored with it is squashed into 3/4 of every row and the last quarter is never written (the release
  build compiles its ASSERT out). DOOM 3's 32x32 normalisation cube is GL_RGB8 in every configuration;
  the per-vertex light term read misplaced or uninitialised texels. Store into a 4-byte RGBA layout with
  `_mesa_texformat_rgba8888_rev.StoreImage` (expands every colour base the GL way). **The source-text
  tests passed for days because none of them stored a face** - the new test compiles the fork's own
  Mesa texture store natively and runs the ICD's extracted functions over DOOM 3's cubes.
- r10 on `.124` (one boot): bump ON 11.6 fps at 640x480 (r8 11.3), default maps 12.4 (12.1), the log
  reads `cube objects classified 1 normalisation`, and the captures show the relief on the surfaces.
  Fork master `26d6ee5`, DLL `def82204` (`retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1215/doom3_093/`).

### 2026-12-16 (11:20) - Voodoo 2 lane: CDFIND9 works from the LIBRARY; CD audio plays from DAEMON Tools' drive in Win98; PROCKILL of a SafeDisc loader hangs the Win98 agent; one hard reset came back with no agent

- **CDFIND9, from the library** (agent 1.105.1, the DX7 W98BUILD clone): a GAMESYNC of the published
  trees (3/3 titles, 0 failed files), then each shortcut run the way a double-click runs it.
  `C:\RETRO_AGENT\CDFIND.TXT` read `CDFIND9 INCOMING: F: CD unit 01 after 0 s - E: Win98 SE, F: Incoming`
  and `CDFIND9 MIDTOWN: F: CD unit 01 after 4 s - E: Win98 SE, F: MIDTOWN` - for Midtown it waited 4 s
  for DAEMON Tools to present the NEW image, the job the old fixed wait did blind. `mci\cdaudio`
  "Default Drive" read `00` before each run, `01` while the game ran and `00` after it, and both games
  rendered on the Voodoo 2.
- **CD audio from DT 3.47's drive is audible in Win98** (86Box, SB16): Incoming's track 2 played through
  MCI measured RMS 1120-1905 in every second of a 61 s recording and of a 7 s re-check, against the
  clone's idle floor of 234 - and 233-234 once the player was closed. Incoming's own MAIN MENU plays no
  music (the floor, apart from a few menu sounds up to RMS 372), so a silent menu is not a CD-audio
  fault.
- **PROCKILL of a SafeDisc 1 loader hangs the Win9x agent.** Midtown runs as `midtown.icd` under its
  `midtown.exe` loader. Ending a test with `PROCKILL` of `midtown.exe` left `midtown.icd` running but
  hung, and the agent's log ENDS on that command - `CMD: "PROCKILL 4294733817"` and no reply frame:
  `TerminateProcess` never returned, so the single-threaded multiplex agent answered nothing after it.
  Ending the `.icd` from Ctrl+Alt+Del then crashed 86Box itself (SIGSEGV). **Never PROCKILL the loader -
  end the `.icd` first** (the test driver does that now; it has not been re-run on a SafeDisc title yet).
  Why `TerminateProcess` blocks there is unproven; an agent fix would run the kill on a worker thread
  with a timeout. A player who quits from the game's menu never meets this.
- **A hard reset once left the clone with no agent.** `AGENTRUN.BAT`'s log ended
  `boot: starting the agent - minimized` and the agent wrote nothing at all - no log line, no process in
  the Close Program list. Running `C:\RETRO_AGENT\AGENTRUN.BAT` from Start > Run started it, and the next
  hard reset came back on its own. Cause not found. **If `.243` does not answer after its power cycle**, a
  second restart, or that batch from Start > Run, is the first thing to try.
- **`EXEC regedit /s` on Win9x returns before the merge lands**: COMMAND.COM does not wait for a Windows
  program, so a `REGREAD` straight after it read the OLD value and the new one appeared seconds later.
  Wait for it (`start /w`, as the launchers do) or read back until it changes.

### 2026-12-16 (10:20) - Voodoo 2 lane: a disc launcher must FIND its CD drive - DAEMON Tools' letter and MCI unit are per box (CDFIND9); requires.json notes repeated a paragraph; an exe's icon can be the publisher's logo; agent 1.105.1 live

- **Agent 1.105.1 is published and live**: after a power cycle the DX7 W98BUILD clone's AGENTRUN.BAT
  pulled it (`agent.ver` 1.105.1) and `HWPROFILE` reported `disc_mount:true`, evidence
  `Enum\Root\d347bus` - the fix in the 02:00 entry reaches every Win9x box on its next boot.
- **Never hard-code where DAEMON Tools mounts.** DT 3.47 takes the first free letter when it is
  INSTALLED, and MCI cdaudio's "Default Drive" is the drive's INDEX among the CD-ROM drives in letter
  order, EMPTY drives included (Kingpin's A/B: empty ATAPI at E:, DT at F: - unit 0 refuses, 1 runs).
  The launchers carried the build VM's F: / unit 1 - on .243 a guess, and a wrong letter costs the game,
  a wrong unit its disc check or music. `retro-agent/agent/tools/cdfind9.c` (5.6 KB, no CRT, i586):
  `CDFIND9.EXE <label> <out.bat> [seconds]` waits for the drive whose VOLUME LABEL is the disc's and
  writes `set CDDRV=F` / `set CDUNIT=01` for the launcher to CALL; the stale answer is deleted first,
  every run logs each CD drive's label to `C:\RETRO_AGENT\CDFIND.TXT`, and the launcher prints
  `*** DISC <LABEL> NOT FOUND ***` when nothing matched. It also replaces the fixed 5 s wait after
  `DAEMON.EXE -mount`. Measured: `CDFIND9 Incoming: F: CD unit 01 after 0 s - E: Win98 SE, F: Incoming`.
  Incoming and Midtown Madness are republished with it; Kingpin, Rollcage and Forsaken (labels KINGPIN,
  ROLLCAGE, FORSAKEN) are being staged with it.
- **requires.json notes repeated their first paragraph** (Incoming, Re-Volt, Midtown Madness, DK Gold,
  both Tomb Raiders; the LAN-party curator saw it at char ~700): `libmeta.merge_requires` appended a note
  unless it was ALREADY a substring, so a writer that EXTENDED its own note appended the whole new note
  after the old one. Fixed at the generator (grow in place / drop the older copy / refuse), republished.
- **An exe's icon resource can be the PUBLISHER'S logo**: Incoming's is Rage Software's red logo, and the
  shortcut wore it. Look at an icon before using it; INCALIEN.ICO is derived at staging time from the
  game's own hull texture.
- **86Box SLiRP to the NAS dropped mid-file**: a GAMESYNC of Midtown's 91 MB `core.ar` into the clone got
  error 55 at 34 MB, then error 53 on EVERY open (listings, the gate verdicts) for four RESET+START passes
  over ~6 minutes. A VM power cycle brought the share back (AGENTRUN mapped W: and read the .ver). Big
  titles into a W98BUILD clone may need more than one pass.

### 2026-12-16 (02:00) - Voodoo 2 lane: on Windows 98 the agent could not see DAEMON Tools at all - a WDM driver has no service key there, so every Win9x disc launcher's icon was withheld; Incoming, Re-Volt and Midtown Madness staged from the library (retro-agent agent 1.105.1, `stage-win9x.py` INCOMV/REVOLTV/MIDTOWNV.BAT)

- **DAEMON Tools 3.47 on Win98 SE leaves no `Services\d347bus` and no `SOFTWARE\DT Soft` key** - the
  two things `hwprofile.c caps_detect()` looked for. NTKERN loads a WDM driver from the device's
  CLASS key, and a driver installed on its own is a ROOT-ENUMERATED device:
  `HKLM\Enum\Root\d347bus\0000` (HardwareID `D347BUS`), driver `Class\System\0020` =
  `NTMPDriver d347bus.sys`, DriverVersion 3.47.0.0. Measured in a W98BUILD clone where DT was
  mounting discs fine. Result: `HWPROFILE disc_mount:false`, and GAMESYNC logged
  `SHORTCUT SUPPRESSED ... needs disc_mount` - on .243 that hides all seven live Win9x disc
  launchers (Motorhead, NFS II SE, POD Gold, Starsiege, Incoming, Re-Volt, Midtown Madness) even
  after DT is installed. Agent 1.105.1 also probes `HKLM\Enum\Root\<hardware id>` over the same
  driver names; proven with a test build in the clone (`disc_mount:true`, evidence
  `Enum\Root\d347bus`, GAMESYNC made all three new shortcuts with no stand-in key).
- **DT disguises itself on Win98**: the bus device's DeviceDesc is "PnP BIOS Extension", its
  virtual drive "GENERIC DVD-ROM" - copy protection looks for "DAEMON". Detect by hardware id.
- **Incoming / Re-Volt / Midtown Madness on the Voodoo 2 (DirectX 7)**, each mounting its own
  image (`_DISC\*.CUE`) with DT 3.47: Incoming and Midtown point `mci\cdaudio` Default Drive at
  DT's unit (1) for the run - their disc check / CD music use MCI; Re-Volt needs `-device 1`
  (device 0, the Cirrus, stops at "No Zbuffer"); Midtown is SafeDisc 1 off the image. 23-32 fps
  in-game (Incoming), 28-48 (Re-Volt), 26.6 (Midtown) on the P166. **DT's drive needs Auto insert
  notification OFF**: Midtown's disc autorun holds `MidtownMadnessMutex` and the game then says it
  is already running. Library proof: GAMESYNC 0 failed files, each shortcut menu -> play -> desktop.
- **Midtown Madness defaults to MOUSE controls** (steer on mouse X, throttle on the left button);
  the arrow keys do nothing until the keyboard is chosen in its options.

### 2026-12-16 (small hours) - Voodoo 2 lane (W98BUILD clones): Tomb Raider II, Tomb Raider III and Dungeon Keeper Gold take the Voodoo 2's Direct3D under DirectX 7 - GOG's TR2 needs its winmm import back, TR3 a config naming the Voodoo, DK no disc at all; a fullscreen DirectDraw game can stall the Win9x agent (retro-agent `stage-win9x.py` TR2V/TR3V/DKV.BAT)
- **GOG's Tomb Raider II does not start on Windows 98.** `Tomb2.exe` imports `sound.dll`, GOG's VC2008
  winmm proxy (MP3 music), and Win98 refuses it: "expects a newer version of Windows". Every function
  the exe takes from it is a winmm export, so the staged exe's import is renamed back to `WINMM.dll`
  (5 bytes at 0x6B986): effects play, music does not. `TR2V.REG` names the Voodoo 2's DirectDraw device
  (VOODOO2.INF's GUID, the one Mysteries of the Sith already uses) and 640x480x16 before every start.
- **GOG's Tomb Raider III exits with no window and no message when `config.txt` names DD 0** - the
  Cirrus. That file beside `tomb3.exe` IS the renderer choice; the tree carries the one the game wrote
  after its own setup picked the Voodoo (DD 1, D3D 1, VM 2, MMX 0). The game rewrites it on exit, and it
  still read DD 1 / D3D 1 / VM 2 after a run from the library copy.
- **Dungeon Keeper Gold needs no disc.** Its CD test only looks for `INSTALL_PATH\LDATA\DKWIND00.DAT`:
  with the disc's LDATA and LEVELS in the tree and `keeper.cfg` written with the folder's ABSOLUTE path
  before every start, it plays (a relative `.\` passed the check before the intro and failed the one
  after it). `Save\` ships empty and GAMESYNC copies files, never an empty folder, so the launcher makes
  it. `keepd3d.exe -fps` divides by a zero frame time. `deepd3d.exe` (Deeper Dungeons) checks the CD's
  volume label, so it gets no shortcut until a launcher mounts a disc for it.
- **A fullscreen DirectDraw game can stall the single-threaded Win9x agent.** With DK's land map up, the
  VM's agent stopped answering altogether - first while a WINLIST (WM_GETTEXT to DK's window) and a GDI
  SCREENSHOT were in flight, then in a run that sent neither - so no click from the library copy ever
  reached the level flag (level 1 was played from the hand-installed tree; the game files are
  byte-identical). Most likely DK holds the Win16 lock (a DirectDraw surface lock) and the agent's USER
  calls block behind it - unproven. While such a game is up, take frames from 86Box's own display
  (`vmshot`), not from the agent, and give connects a long timeout (RetroConnection's default is 10 s).
- **DK's menus follow the ABSOLUTE Windows cursor, but one `UICLICK` misses**: `UICLICK x y right` puts the
  cursor there, then `UICLICK x y` clicks. On the land map the cursor starts at the centre (320,240),
  moves by Windows-cursor DELTAS and is never drawn. The menu idles into an attract movie after 30-60 s;
  Escape skips the credits.
- **Library proof, 2026-12-15:** a test library rendered by the generator, GAMESYNC'd into the DirectX 7
  clone (3 titles, 1705 files, 0 failed), each title started from its own desktop shortcut; published
  with `stage-new-title.py` and placed after Starsiege in `_priority.txt`. None has run on `.243`
  itself yet; its gate overrides for TR3 (133 MHz floor) and DK (150) are "run" lines under the 12-15
  directive.

### 2026-12-16 (small hours) - the chat brain's shared memory (retro-agent `retro-knowledge`): SPARK's reasoning model returned EVERY chat digest empty; the index ranked its own docs above the answers; a calibration run on a busy service measured its load (fleet tooling - no driver lane)
- **SPARK's llama-server spends `max_tokens` on reasoning before it answers.** Every digest of a quiet chat failed `EmptySummary` while the pass reported `ok`: replaying `.110`'s real request, Qwen3.8 Flash-Next used all 4,096 tokens reasoning and returned HTTP 200, `finish_reason` "length", no content, after 117 s. With `"reasoning_effort": "low"` the same request finished in 1,309 tokens / 44 s with a summary (retro-agent `5d394523`); every chat that was due has its digest now (10 stored). **Any summarising call to SPARK needs the same field.**
- **The pass logged `upserted=0` every time**, including runs that wrote a digest (it counts in `digested`), which is how the empty digests went unseen. The journal and `retro_knowledge.py status` now say what each pass did (`7e20bfbf`).
- **The index reads its own docs and tests.** DESIGN.md and test examples that used a real registry-value name outranked the agent source that answers a question about it. Examples now use made-up names (`99028e73`).
- **Calibrate the injection gate on an IDLE service.** Through the service every search runs under the production 1.5 s deadline. A run started the minute the embedding backfill finished scored recall@5 0.786; four later runs all scored 0.839. Partial results had counted as misses with nothing said. `eval` now names every partial search and will not choose a threshold from a run where any gate search was partial (`595b335d`). Final, 190,000 chunks: hybrid recall@5/@10 0.839/0.893 on 78 cases (keyword-only 0.732/0.821), `inject.min_cos` 0.67.
- **Judge the gate only on the answers the search actually reached:** judged on every answerable case, no threshold qualifies while recall@4 is under 85 % (`edba0d87`).
- Detail: retro-agent `scripts/README-knowledge.md` ("Measured") and `scripts/knowledge/DESIGN.md` §6.1.6, §7.2a, §12.9.

### 2026-12-15 (night) - `.145` DELL2-PC's black screen was the agent's 59 -> 60 Hz desktop "raise" - a label-only change that hung every later normal boot on the AMD driver; restored from Last Known Good; agent 1.104.2 refuses such raises and never measures a Safe Mode screen (fleet tooling, agent - no driver lane)
- **Box:** `.145` DELL2-PC - Dell OptiPlex 390 (H61, BIOS A03), i5-2400, 8 GB, Windows 7 Pro x64; XFX RX 560 (1682:956D) on AMD Adrenalin 22.6.1, HP 2511 over HDMI. **Not the `.186` problem:** an AMD card (no `RMPcieLinkSpeed`), and its PCIe link read 5 GT/s x8 - correct for an x8 card in a Gen2 slot.
- **Symptom:** every NORMAL boot since 2026-11-23 18:33 (3 of 3, warm and cold) reached kernel + services + network and then nothing: no console session, no logon attempt at all (no LSM 21, no Winlogon 7001, no Security 4624 type 2), no agent, black screen until the power button was held (Kernel-Power 41 PowerButtonTimestamps 11-23 20:36, 12-05 23:04, 12-15 18:19). Safe Mode logged on in 12 s.
- **Cause:** at 2026-11-23 18:30:52 the agent's GAMERES "desktop refresh" raised the persisted desktop "59 -> 60 Hz" with `ChangeDisplaySettingsA(CDS_UPDATEREGISTRY)`. 59 is Windows' legacy name for 59.94 Hz, so it was a relabel: the HP 2511's `GraphicsDrivers\Configuration` record went from VSyncFreq 60000/1001 to 60/1 at the SAME 148.352 MHz clock (Flags 0x01020187 -> 0xE1020106). The live change worked; the boot-time hand-over of that record to the AMD driver did not (Services\amdkmdag GPUStarted stayed 0). Found with a value diff of ControlSet001 vs ControlSet002 (Last Known Good, saved at the last good logon) and registry key last-write times (the record was written the second the agent logged the raise).
- **Fix (proven):** `reg copy` the monitor's record from `ControlSet002` back to `ControlSet001` (from an uploaded script - the SetId contains `^`, cmd's escape character) and `RefreshMax=0` in `HKLM\SOFTWARE\Wow6432Node\RetroAgent` (the 32-bit view the agent reads). Next normal boots: 4 of 4 at 1920x1080@59 on the AMD driver, logon in 13-17 s - one after a power loss (22:21) and one a cold power-on after a Start-menu shut down (22:37); GAMERES then restored 71 game values (verify ok=96 wrong=0).
- **Diagnostic that moved the suspicion off the hardware:** a one-time `bcdedit /set {test} vga on` (BASEVIDEO) boot logged on, and in it the AMD driver itself started the GPU (GPUStarted 1, monitor detected, 640x480 set on HDMI). So the card, its power and the slot were good enough; only the 1080p hand-over failed. A blind analysis had ranked card/power first (0.42) - the test boot overturned it.
- **Recoverable test boots, all remote:** make the default BCD entry the fallback (`safeboot network`, later `vga on`; `bootstatuspolicy IgnoreAllFailures`), copy it to a one-time entry kept out of the menu, `bootsequence` that entry; a hung test then needs only one power cycle and returns to the fallback.
- **Agent 1.104.2:** (1) `gr_raise_worth()` - a raise must buy at least 2 Hz, so 59/60, 119/120, 143/144, 29/30, 23/24 are never "raised"; (2) `agent/shared/dispblind.h` - nothing derived from the display is written when the screen is not the box's monitor (Safe Mode, base video, session 0, Windows' legacy VGA device as the primary display, or the Standard VGA driver with no EDID). The legacy VGA device - a vendor driver at Code 43 like `.186`'s, or a card XP has no driver for - is recognised by what makes the hardware profile read gpu 0000:0000: **no PCI id on the display entry `gpu_identify()` names the GPU from** (NT, outside session 0). Its DeviceKey never says VgaSave on XP (`Control\Video\{23A77BF7-ED96-40EC-AF06-9B1F4867732A}\0000`, read on `.123`/`.240`) or Windows 7, so a key-only test is blind to both; the PnP Standard VGA driver keeps the card's PCI id (`.195`: 10DE:1F82) and its profile stays trusted. In Safe Mode the 1.103/1.104 agent had rewritten 65 game values to 800x600, autodeploy had run two full GAMESYNCs with a gpu 0000:0000 profile (4,323 files, 28 more values, one more title gated) and hwpublish published that profile; 1.104.2's GAMESYNC refuses there (and on the legacy VGA device) before copying (`OK refused - NOT SYNCING: ...`, never the word "started", which autodeploy reads as a run it began) and hwpublish - its thread and the `HWPUBLISH` command unless `force` - waits. A 4-lens review with adversarial verification found the legacy-VGA detection gap, the HWPUBLISH command path and a test the new early return had silently disabled; 27 reintroduced defects are each caught, and a compiled mirror test holds the agent's PCI-id rule to `hwprofile.c`'s own parser.
- **Still open on the box - and REPRODUCED the same evening:** Halo was started at 22:19 and ~30 s later the box reset by itself (Kernel-Power 41, BugcheckCode 0, PowerButtonTimestamp 0, no dump, no WHEA) - the signature of both 11-13 resets. That is a power/hardware fault under 3D load, separate from the boot hang (the recovery boot came up fine on the AMD driver). The card wants a 6-pin + 400 W; the OptiPlex 390 PSU is 265 W with no PCIe lead - read the PSU label and check what feeds the 6-pin; a 400-450 W PSU with a native 6-pin is the likely cure. Also unexplained: a 67-minute pre-kernel stall after the 11-23 18:33 restart.
- Fleetbook: `agent-refresh-relabel-59-60-hangs-amd-win7-boot` (#133).

### 2026-12-15 (late night) - V5 6000 (clean-room lane): the STOCK DOOM 3 runs on our ICD 0.1.93 - the VSA-100's palette lookup IS the dot product; retail 1.3 uses two-sided stencil; an extension block hid in an `#if 0`
- **DOT3 in one pass on a card with no dot product.** The combiners work per channel (nothing sums R+G+B),
  but a PALETTED texture's lookup is a function of the texel: with `image_useNormalCompression 1` DOOM 3
  sends every normal map as 8-bit indices into one shared normal palette, so replacing that palette for
  each draw by `clamp(4(N_i - .5).(L - .5))` - GL's own DOT3 on each palette normal and the cube texel at
  the draw's mean light direction - in the palette's ALPHA (ARGB 6666) makes the TMU compute the dot
  product. 256 dot products + ~1 KB of palette per draw; exact for ambient light. On `.124` the bump pass
  costs 9 % at 640x480 (13.3 -> 12.1 fps). Glide maps `P_8` to `P_8_RGBA` at `grTexSource` from the
  CURRENT table type, so the 6666 palette must be downloaded before the bump texture is sourced - and our
  state shadow's `grTexSource` key has no table type, so it must be invalidated on a type change.
- **One light direction per draw cannot light a skinned model.** DOOM 3's per-vertex light vectors are
  in each vertex's own tangent frame; on a curved model (the player's hand and weapon) their mean is short
  and points nowhere, and the per-draw palette rendered them BLACK. The default `RETROGL_DOT3=vertex`
  puts the flat normal's term per VERTEX in the iterated alpha and only the bump detail - each normal's
  ratio to the flat term, halved, the combine doubling it - in the palette; a draw whose vectors disagree
  gets a flat palette. The hand is lit again (`doom3_093/shots/r6_bump_vertex_*`). Release r8 on `.124`:
  13.2 fps (640x480) with the bump pass skipped, 11.3 with full bump mapping, 12.1 with DOOM 3's default
  normal maps (per-vertex lighting alone); 0.1.92 needed a patched exe for 12.7 with no bump pass.
- **Retail DOOM 3 1.3 DOES use `GL_EXT_stencil_two_side`** (`r_useTwoSidedStencil`, "Using two sided
  stencil"); the 2011 GPL source does not - it replaced that code with the patent work-around. Do not
  reason about the retail renderer from the GPL source. Emulated by transforming each volume ONCE and
  walking it twice (Mesa's multipass hook): back faces with the back stencil state, front faces with the
  front, the card culling the other facing each time - exact because wrap ops commute. +3.1 % / +3.4 %.
- **Mesa 6.2's stencil hooks keep whichever face was set LAST.** `fxDDStencilOp` stored the call's
  arguments into one state; with `glActiveStencilFaceEXT` DOOM 3 sets BACK then FRONT. Read
  `ctx->Stencil.*[face]` when validating, and clear with the FRONT write mask.
- **The first build advertised nothing**: the extension block landed inside `fxDDInitExtensions`' `#if 0`
  (`EXT_cull_vertex`) region. `C:\retrogl.log` said the process "GETS the emulated extensions" (the
  switch decision) while DOOM 3 printed `GL_ARB_texture_cube_map not found` - check the GAME's own
  extension report, not the driver's statement of intent. The source test now strips `#if 0` first.
- **`glDrawElements` compaction measured nothing** (13.3 / 13.3 fps) although it took 1.8 M draws a run
  off Mesa's per-index loopback: Mesa's own range path already covered most of DOOM 3's draws. Measure
  the path counts before sizing a T&L lever from a profile.
- `C:\retrogl.log` holds ONE process: a round's per-cell ICD totals are lost unless fetched per run.
- Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1215/doom3_093/`; research
  `voodoo-cleanroom/docs/research/doom3-v5/`; CHANGELOG 0.1.93.

### 2026-12-15 (night) - Voodoo 2 lane (W98BUILD): Rainbow Six and Shogo take the Voodoo 2's Direct3D under DirectX 7 by themselves; Shogo needs no disc; two library generators undid each other's requires.json (retro-agent `stage-win9x.py` R6V.BAT / SHOGOV.BAT, `stage-fleetres.py`)
- **Rainbow Six (GOG 1.04) and Shogo (LithTech 1, patch 2.2) pick the Voodoo 2 with nothing staged** for
  the device. R6's first run wrote `UsePrimaryDisplay=FALSE`, `SoftwareOnly=FALSE`,
  `VideoResolution=640x480`; Shogo's `autoexec.cfg` names no `carddesc` and `d3d.ren` (which enumerates
  with `DirectDrawEnumerateExA`) took the V2 over the HAL-less Cirrus. The proof is the GDI capture at
  the same moment as the 86Box frame: R6 held ONE colour (black), Shogo an empty LithTech window (5
  colours), while the Voodoo output showed the Shooting Range / The Ambush. Frames:
  `~/.retro-fleet/era243/{RainbowSix,Shogo}/proof-dx7/`.
- **Shogo's CD check is in `Shogo.exe` alone**: `Client.exe` with the full `-rez` chain (last-wins, so
  base archives first and SHOGOP4 last) played the first mission with NO disc mounted. The library had
  `disc_mount` at TITLE level, which hid every Shogo shortcut on a box without a mounter - including
  the XP direct-engine launcher, which never mounts anything. It is now on `Play Shogo.bat` only.
- **If a LithTech 1 title ever takes the wrong card**, `+carddesc "<DirectDraw driver description>"` on
  that launcher's command line picks it (the engine reads `carddesc`; `d3d.ren` says "Can't find
  hardware device: %s" on a bad name). Never in the shared `autoexec.cfg`: the XP boxes read it too.
- **Two generators owned one rule and undid each other - silently.** `stage-fleetres.py` SETS the XP
  launcher rule of Jedi Knight and MotS whole; `stage-win9x.py` PATCHED `min_cpu_mhz` into it; and
  `libmeta.merge_requires` stamps the caller's `requirements_version` unconditionally, so the
  favourites rollout's library-wide `stage-fleetres.py` run at 19:04 put both files back to version 3
  with no floor on the XP launchers. Only `test_the_share_is_what_the_generator_makes` noticed, one
  suite run later. The floor now lives in the rule its owner sets, and
  `test_no_launcher_rule_is_written_by_two_generators` fails on any rule or title key both write, and
  on two versions for one title. **Before you `patch` a launcher's rule, check nobody `set`s it.**
- **86Box SLiRP wedged on the second big sync again** (Shogo's 470 MB: error 53 after 25 files) - clean
  SHUTDOWN, restart 86Box, resync (fleetbook #130). `md5tree.exe`, the XP build VM's tree hasher, dies
  with an illegal operation on Win98 before writing a line: check a 9x copy by DIRLIST sizes, and
  close a faulted 9x process's dialog (Enter on its Close), never PROCKILL it.

### 2026-12-15 (night) - V5 6000 (clean-room lane): a pixel-exact CPU hidden-geometry culler LOSES 4-20 % on a 2 GHz Athlon XP; forced FXT1 GAINS 9-31 % even without AA

- **The ReinventFX-style culler, measured** (our h5 Glide `FX_GLIDE_HSR`, fork `retro3dfx-hsr`; a
  32x32-tile depth grid; frames bit-identical on silicon): Serious Sam TFE `auto-demoMP0001`
  75.0 -> 64.1 fps (level 2) / 60.3 (level 3); Quake III 1024x768x32 122.0 -> 117.5; Quake II
  174.0 -> 166.1; Quake III 1600x1200 54.3 -> 54.4 (fill-bound: break-even). Its stats say why: only
  **1.4-4 % of triangles are wholly hidden** (while ~20 % of PIXELS fail Z - partly hidden triangles
  must still be drawn), and the test costs **0.8-2.7 ms a frame** - mostly recording occluders from
  every drawn triangle, so testing only large triangles (level 1) drops ~0 % and costs nearly as much.
  Do not expect CPU culling to pay on this box without AA; under AA the culler switches itself off.
- **Forced FXT1 is the ReinventFX idea that pays** (ICD 0.1.92 `RETROGL_TEXCOMPRESS=force`): Quake II
  174.3 -> 190.6 (1024x768x32), 88.5 -> 104.5 (1600x1200); Quake III 121.6 -> 134.8 and 54.3 -> 70.9 -
  more than the game's own S3TC request gives, because force also compresses the lightmaps. Texture
  bandwidth limits this card at high resolution even without AA. Cost: 32-35 dB PSNR, slightly blotchier
  lightmaps.
- **Evidence:** `retro-agent .../perf_1215/reinventfx/README.md` (verdict table), `.../forcefxt1/README.md`.

### 2026-12-15 (night) - Win98 DOS lane (W98BUILD, `.243`): a Win98 DOS box HAS EMS and a mouse, while real DOS on `.243` has no mouse - Master of Orion and Ultima Underworld leave real DOS, Pacific Strike stays for VCPI (retro-agent `stage_win9x_dos.py`, `win9x-dos.json`)

- **Windows gives every DOS box EMS with no EMM386.** MEM /C in the w98dx7 clone on the fleet
  CONFIG.SYS's default BASE entry (HIMEM + DOS=HIGH): Total EMS 64M, Free 16M, largest
  executable 576,704 bytes. **A DOSBox `ems=false` run is NOT a model of that box.** MOO1 and
  UW1 were sent to real DOS (the EMS boot entry) on exactly that model, never measured.
- **Windows answers a DOS box's mouse calls with no DOS driver.** The VM's AUTOEXEC loads
  `C:\DOSGAME\CTMOUSE.EXE`, which finds 86Box's PS/2 mouse, so a plain VM run proves nothing
  for `.243`, where CuteMouse reports "device not found" (USB mouse, 1997 BIOS without USB
  legacy). With CTMOUSE.EXE renamed aside for one boot (MEM /C lists no CTMOUSE; `vmm32` grows
  by exactly its 3,104 bytes), MOO1 played to its galaxy map and UW1 into the Abyss ("You see a
  sack.") by mouse clicks. DOSSTAGE copies CTMOUSE.EXE back about a minute after the agent starts.
- **What a DOS box lacks is VCPI.** Pacific Strike: Windows raises "Program Requires MS-DOS
  Mode" (APPS.INF; answer No - Yes rewrites the shortcut), then PACIFIC.EXE prints "EMS driver
  is not VCPI compliant." It ships Origin's JEMM.OVL. Redirect a quitting game's stdout to a
  file to read it: the box closes before a frame shows it. Pacific Strike stays real DOS.
- **The other four real-DOS flight sims refuse a DOS box too (measured the same night), so their
  route is right:** Privateer and Righteous Fire (Origin's JEMM, after the same MS-DOS-mode prompt)
  print "Protected mode driver is not responding to EMS function calls."; Jane's ATF and US Navy
  Fighters check for Windows themselves - "... cannot run under Windows. Please exit Windows and run
  ATF/MF again." ATF, USNF and Pacific Strike are mouse-driven, so on `.243` they wait for a mouse
  in real DOS: a PS/2 mouse in its mouse port would give real DOS one (fleet roster).
- **Real DOS on `.243` has no mouse**, so a mouse-driven real_dos title starts there and cannot be
  played. That includes Pacific Strike's menus (keyboard or gameport stick unmeasured).
- **Driving a DOS game's mouse in 86Box through XTest:** 86Box measures each motion from the LAST
  position it saw from the client, not from where it warps the pointer, so track the last sent
  position. UW1 scales 2 mickeys per pixel and silently loses a 1-unit step, so move one axis at a
  time in exact 2-unit steps.
- Unmeasured: `.243`'s own USB mouse inside a DOS box (`.243` is powered off awaiting a physical
  power cycle).

### 2026-12-15 (evening) - V5 6000 (clean-room lane): ~20 % of the pixels Quake III and Serious Sam draw fail the depth test; the VSA-100's pixel counters must be read free-running, never reset; Mesa 6.2 cannot update an FXT1 level in place

- **Overdraw, measured by the chip itself** (our h5 Glide, fork `retro3dfx-pixstats` b187da7,
  `FX_GLIDE_STATS`; 4 chips no AA, clean boot; `retro-agent .../perf_1215/reinventfx/README.md`):
  Serious Sam TFE `auto-demoMP0001` 1024x768x16 - depth complexity 3.46, 20.6 % of pixels_in rejected
  by Z; Quake III `demo four` 1024x768x32 - 3.10 and 19.7 % (+6.1 % alpha-test). The VSA-100 has no
  early Z, so those cost full fill: ~20 % is the CEILING of any hidden-geometry culler's fill saving
  (only wholly-hidden triangles can be dropped). TFE at 75 fps is ~204 Mpix/s through four chips, a
  third of their single-texture peak: at 1024x768 no AA the box is CPU-bound there.
- **Never read-then-reset the pixel counters.** `grReset(GR_STATS_PIXELS)` is a nopCMD in the FIFO the
  card reaches only after the queued frames, while a register read returns at once - read-then-reset
  loses ~half a frame of counts. Read them free-running at each swap with a mod-2^24 advance; a read
  more than ~40 ms after the last can have missed a whole wrap (DOOM 3 at 12 fps: unusable). The sixth
  counter, `fbiStenciltestFail`, is not read by Glide's `grGet` set: a stencil reject is in pixels_in
  and in none of the fail counters.
- **Mesa 6.2 cannot update an FXT1 level in place:** `glTexSubImage2D` into a compressed level must be
  4-aligned (`subtexture_error_check` - Quake II's lightmap updates at arbitrary offsets are simply
  refused), and what passes is re-encoded in whole 8x4 blocks from the block below the offset
  (`texstore_rgb_fxt1`, its 8-alignment ASSERT compiled out by -DNDEBUG), rewriting texels the update
  never covered. Forced FXT1 (ICD 0.1.92, `RETROGL_TEXCOMPRESS=force`) therefore turns a texture back
  to uncompressed at its first in-place update.
- **Mesa 6.2's `fxt1_decode_1` addresses a block as (j/4)*(width/8)+i/8 with the TRUE width:** levels
  narrower than 8 and taller than 4 (4x8, 2x16, 1x32) decode row 4+ from the first block row. Only
  software fallbacks and `glGetTexImage` use it on our ICD (since 0.1.86); left as is so unset stays
  0.1.91-identical.
- **Build-reproducibility traps:** mingw's auto image base is 0x61500000 plus a hash of the OUTPUT PATH
  (every rebuild elsewhere gets a new md5 - relink at the reference base to compare); inserted lines
  move the `__LINE__` constants `GR_CHECK_SIZE` compiles in, so compare objects with `__LINE__`
  neutralised; PE objdump labels relocations DISP32/dir32, not R_386_*.

### 2026-12-15 (evening) - Voodoo 2 lane (W98BUILD): Thief Gold renders on the Voodoo 2's Direct3D under DirectX 7 by itself; one GDI capture tells the hardware from the software renderer; two VM traps (retro-agent `stage-win9x.py` THIEFV.BAT, `vmclose.py`)
- **Proven:** Thief Gold 1.37 (Dark Engine: `lgd3d` is a DirectX 6 client, and there IS a software
  renderer - `THIEF.EXE` carries "3D graphics acceleration will be unavailable." and `disallow_hardware`).
  From the desktop `.pif` of a fresh test-library sync, the training mission rendered fullscreen at
  640x480 on the Voodoo 2 in the P166 VM under DirectX 7. **No `d3d_driver_index` line needed**: the
  engine takes the only Direct3D HAL by itself. Frames: `~/.retro-fleet/era243/ThiefGold/proof/`.
- **Hardware vs software in one capture:** the agent's `SCREENSHOT 0` reads the 2D card through GDI.
  While 86Box's window showed the scene, GDI showed the Win98 desktop with "Thief 1.37" in the
  taskbar - the frame was on the Voodoo, not a software render on the Cirrus. Close-ups agree:
  bilinear-filtered texels and the V2's ordered dither. Use it for every D3D title with a software path.
- **Every staged `Play *.bat` is cmd.exe, and a floor moved onto one can be MARGINAL on the P166 -
  MARGINAL deploys.** Thief's 200 MHz (the no-3D-card figure) moved onto `Play Thief Gold.bat`: 165 MHz,
  MARGINAL, and the icon reached the 98 desktop and opened onto `Invalid switch - /D`. Every patch in
  `stage-win9x.py` now says `min_os: win2k` itself (VM log: `SHORTCUT SUPPRESSED ... os: OS too old`).
  The gate rules run over the live library with .243's profile (E: free space, today's overrides)
  find 0 such icons for .243 now.
- **86Box halts the whole VM on a write to the Voodoo's `intrCtrl`:** `vmclose.py`'s `close_all()`
  closes DOS boxes and dialogs only, so THIEF.EXE (Win32) outlived its `start /w` box; GLRESET opened
  Glide on the same board under the live Direct3D context and 86Box raised `Fatal error: intrCtrl write
  3f959a8b` (= 1.1688f, a stray parameter write into a register 86Box does not emulate) and stopped.
  vmclose now refuses GLRESET while anything outside `C:\WINDOWS` and `C:\RETRO_AGENT` runs.
- **A test-library sync that ends "with errors" can hand the VM to the REAL library within 2 minutes:**
  if `GAMESYNC RESET` ran before that boot's startup thread reached its marker check, the thread loops
  `if no marker and not running: gs_start(NULL)` (`agent/src/gamesync.c`), and a failed run writes no
  marker. Seen 16:06 - `library: \\...\Games-Library`, 171 titles sizing; `GAMESYNC ABORT`, 0 files
  written. Wait for this boot's `already provisioned ... - idle` before RESET, and resume a failed test
  run until `gamesync.done` exists.

### 2026-12-15 (late afternoon) - V5 6000 (clean-room lane): a long-running boot costs Quake III 7-18%; 0.1.89 = 0.1.91 in one boot; Counter-Strike 1.6 is not measurable on 255 MB; vanilla DOOM 3 refuses on ANY VSA-100 ICD, and with a 2-byte start-check bypass its ARB path runs CPU-bound at ~12.5 fps

- **A long-running boot reads Quake III 7-18% LOW; a fresh `safe-reboot.py` boot does not.** Same box,
  same ICD: Quake III 1024x768x32 uncompressed 109.7 fps in the morning's existing boot, 121.8 in two
  separate clean boots (14:00 and 15:11; 0.1.90 and 0.1.91); 640x480x32 127.9 vs 144.7. Quake II, UT
  (Glide), Serious Sam TSE: unchanged. So a no-AA REFERENCE for an AA table must come from a clean boot
  like the AA rounds themselves; the morning round is raw data only (`perf_1215/aa_rounds/cfg5_noaa`
  vs `passB_cfg5`, `icd091_cfg5`). Cause not isolated (Quake III only).
- **ICD 0.1.89 and 0.1.91 measure identically in ONE boot** (Quake III uncompressed, 640x480x32 /
  1024x768x32): 147.4 / 122.1 vs 147.6 / 122.1 fps (`icd_ab_089`, `icd_ab_091`). 0.1.90 is 0.1.89 plus
  the opt-in `RETROGL_COLOR16` (fork `d10bcc6`). The article dataset pairs the 0.1.89 AA rounds with
  the 0.1.90 clean reference through an explicit, evidenced declaration
  (`v56k_dataset.py --same-icd-path`), never silently.
- **Counter-Strike 1.6 is not a measurement on this box.** Runs of ONE cell climb run after run within a
  boot (50.5 -> 56.1 -> 77.7 fps; 103.9 -> 134.0) and span 50-134 across three boots: `hl.exe` (~169 MB
  committed) pages on 255 MB. A median of that is noise; `v56k_dataset.py` now flags any cell whose
  runs disagree by >15% (`SPREAD_PCT`), and the open-stack loader publishes no CS row.
- **DOOM 3 1.3 (id's official patch) refuses to start on our ICD** - and must on any VSA-100 ICD that
  is honest about the chip: `R_CheckPortableExtensions` requires GL_ARB_multitexture,
  GL_ARB_texture_env_combine, GL_ARB_texture_cube_map AND GL_ARB_texture_env_dot3, and the VSA-100 has
  neither cube maps nor DOT3 (`X..GL_ARB_texture_cube_map not found`, `ERROR: The current video card /
  driver combination does not support the necessary features.` = `#str_06780`). AmigaMerlin's ICD
  was not tried.
- **The check is one block at VA 0x4aac41; two bytes at file 0xaac51 (`38 1d` -> `eb 35`) skip only the
  cube-map/DOT3 half**, and the ARB back end then draws without them by itself
  (`RB_ARB_DrawInteraction` skips its bump pass unless both exist): `DOOM3_V5.exe`, made ON THE BOX from
  its own stock exe (`retro-agent/scripts/benchmarks/doom3_v5patch.py`; id's binary is never
  committed). `timedemo demo1 usecache`, Low spec, 4 chips no AA, ICD 0.1.91 as the SYSTEM ICD
  (id Tech 4 sets its pixel format through GDI -> opengl32 -> the registered ICD whatever r_glDriver
  says, so a game-local ICD by name cannot work): 640x480 **12.7 fps** (2148 frames), 800x600
  **12.4**, 1024x768 **10.7** - CPU-bound. Pixel format color 32 / Z 24 / stencil 8.
- **id Tech 4 prints no GL strings at start-up** - a row cannot name the ICD build that drew it until
  `+gfxInfo` runs before the timedemo (the first DOOM3_V5 row was recorded `driver-mismatch` for that
  reason; the bench now adds it and verifies the opened mode from `MODE: n, W x H`).
- **Evidence:** `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1215/doom3/` (rounds, logs, the
  copy script that verified all 26 files of the benchmark subset on `.124` - a manual copy, not a
  GAMESYNC: the gate refuses Doom 3 there and `.124` is frozen for the campaign).

### 2026-12-15 (late) - retro agent 1.103.0 killed every Windows 7+ agent at GAMESYNC's first title: a C runtime `free()` on a `HeapAlloc` block, which XP tolerates and NT 6 does not (fleet tooling, agent - no driver lane)
- **Symptom (`.186`, Windows 7 Pro x64):** the agent died about 40 s into every GAMESYNC - and 90 s after each boot, because `GAMESYNC RESET` had deleted `C:\RETRO_AGENT\gamesync.done` and the startup thread re-ran the sync. `agent.log` ended `*** UNHANDLED EXCEPTION code=0xc0000005 addr=77703B48 ***`, then `addr=77D73B48` after a reboot: **the same low 16 bits, so the same instruction in a system DLL that ASLR moved.** Windows stayed up (ping and SMB answered; the SMB2 negotiate reply's server start time proved no reboot), so this was not the GPU.
- **Cause:** 1.103.0's new `gs_directx_prereq()` read each title's `requires.json` through `gs_slurp()` - `HeapAlloc(GetProcessHeap())` - and released it with msvcrt `free()`, which belongs to msvcrt's own heap. NT 6.x (low-fragmentation heap, per-heap encoded block headers) faults inside ntdll on that wrong-heap free; **XP's heap swallows it silently**, so `.124` synced fine on the same build and it shipped. Quake1, first in `_priority.txt`, ships a `requires.json`, so it died at the first title every time.
- **Fix:** both buffers released with `HeapFree(GetProcessHeap(), 0, ...)`; hotfix **1.103.1** = tag `v1.103.1` = v1.103.0 + those two lines only (the DXCORE work since 1.103.0 not shipped), proven on `.186` (the sync that died twice ran to done, 0 failed files) and published to the share. `tests/python/test_gamesync_heap_pairing.py` pins that `gamesync.c` never calls the CRT allocator. A box takes the new build only when its agent starts - reboot it.
- **A dead agent also stalls autodeploy for the whole fleet:** `retro-autodeploy` polls a run it started for up to 2 h and handles boxes one at a time, so `.124`'s pending sync waited from 13:13 to 14:30 while it polled `.186`'s dead agent.
- **Getting a crash-looping box back without its agent:** the C$ share with the console account reads `agent.log` and can write the marker back, or swap `retro_agent.exe` while the agent is stopped; `scripts/fleet/safe-reboot.py --rpc --rpc-user <account>` reboots it with the PXE hold armed.
- Fleetbook: `agent-1-103-0-gamesync-crash-windows7-wrong-heap-free`.

### 2026-12-15 (late) - Voodoo 2 lane (W98BUILD): a Direct3D-only 1998 title renders on the Voodoo 2 under DirectX 7 - Mysteries of the Sith, staged with the values the game saved (retro-agent `stage-win9x.py` MOTSV.BAT)
- **Proven, not inferred:** MotS has no Glide. Under DirectX 7 its Setup -> Display auto-selected
  `[HW:3D] Voodoo2 DirectX 7 Driver` + `[HW] Direct3D HAL`, and level 1 ran fullscreen at 640x480x16
  accelerated in the P166 VM. Then the staged-game loop: purge, resync from a test library, launch
  from the desktop `.pif` - accelerated with no setup at all. Frames:
  `~/.retro-fleet/era243/JediKnightMotS/proof/verified-launcher-640x480.png`.
- **The Sith engine keeps its display choice in HKLM, not HKCU** (`SOFTWARE\LucasArts Entertainment
  Company LLC\Mysteries of the Sith\v1.0`, saved at a clean Quit): `b3DAccel`=1,
  `displayDeviceGUID` = {472BEA00-40DF-11D1-A9DF-006097C2EDB2} - the DirectDraw driver the kit's
  VOODOO2.INF registers, so the same on every box with that kit - `3DDeviceGUID` =
  IID_IDirect3DHALDevice {84E63DE0-46AA-11CF-816F-0000C020156E}, and `displayMode` = an INDEX into the
  game's sorted mode list (Voodoo 2: 512x384, 640x400, 640x480, 800x600, 1024x768 - so 2 = 640x480x16).
  MOTSPATH.INF writes all four plus the paths through advpack before every start.
- **JKMODE.EXE (the XP lane's helper) runs on Win98** and, dry, derives the same device, HAL and index
  2 for both MotS and DF2. Higher modes on a real 12 MB card sort after 640x480, so the index should
  hold on `.243`; JKMODE is the tool if its metal disagrees. **Verify on `.243`** - unproven there.
- **So the D3D-only era titles SKIPped as 'unprovable in W98BUILD' are provable** (JK DF2, Thief Gold,
  Rainbow Six, Shogo, Forsaken, Incoming, Re-Volt, Tomb Raider 2/3, Wipeout 2097, Interstate '76,
  Dungeon Keeper Gold, Ignition): in a W98BUILD with DirectX 7, drive the game's own setup once,
  read back what it saved, stage that, and prove it again from a purged resync.
- **Gate trap on the way:** MotS's title-level `min_cpu_mhz` 200 would have kept the whole tree off
  the P166 it had just been proven on; the title-level floor decides whether a tree is copied at all.
  The README's 'at least a Pentium 133 with a good 3D accelerator card' is now the title's, and the
  200 stays on the XP launcher it was set for (gamegate SCHEMA rule 6). Check every existing title's
  title-level floor before giving it a `.243` launcher.

### 2026-12-15 (evening) - Voodoo 2 lane (W98BUILD): a Win98 launcher that needs its OWN path, or writes a registry PATH - `PROMPT $p` and advpack, never regedit or setupapi (retro-agent `stage-win9x.py`)
- **A staged launcher cannot carry its own path.** It is copied byte-identically to `.243` (`E:\GAMES`)
  and the build VM (`C:\GAMES`), and GAMESYNC merges `install.reg` verbatim (no GamesDir
  substitution). COMMAND.COM has no `%~dp0`, so a title that must name an absolute path - an image
  for DAEMON Tools to mount, a registry value the game reads - reads its folder at run time:
  `echo @prompt set GDIR=$p$_> %TEMP%\GDIR1.BAT`, `%COMSPEC% /c %TEMP%\GDIR1.BAT> %TEMP%\GDIR2.BAT`,
  `call %TEMP%\GDIR2.BAT`. The child shell prints its prompt, i.e. one `set GDIR=<cwd>` line.
  Measured in the VM: **`GDIR=C:\GTITLE\Starsiege` - the LONG name**, so keep folder names free of
  spaces and every expanded line within COMMAND.COM's 127 characters (`GDIR_LINES`).
- **Writing a PATH into the registry from a Win98 .bat - three ways measured, one works:**
  - an `echo`-built `.reg` through `regedit /s`: **the key appears and the values do not** - Win98's
    regedit silently drops a REG_SZ whose backslashes are single, and `%GDIR%` cannot be doubled
    in COMMAND.COM;
  - `rundll32 setupapi,InstallHinfSection DefaultInstall 128 X.INF`: `%01%` came back as
    `C:\WINDOWS\OPTIONS\CABS` (the setup-source path, not the INF's folder), and it returns
    before the work is done;
  - **`start /w rundll32.exe advpack.dll,LaunchINFSection %GDIR%\X.INF,DefaultInstall,1`** with
    `AdvancedINF=2.5` in `[Version]`: waits, shows nothing, and `%01%` = the INF's own folder, in
    8.3 form (`C:\GTITLE\STARSI~1`). Starsiege's `HKLM\SOFTWARE\Dynamix\Starsiege\Path` (a mission
    page-faults without it) is written this way at every launch (`SSPATH.INF`).
- **The 86Box VM's SMB through SLiRP can die mid-copy, and REBOOT may not bring it back.** A 437 MB
  GAMESYNC stopped at 56 MB: error 55, then 53 ("The computer name specified in the network path
  cannot be located") on every retry, `net use` showing `Disconnected`, while `ping 192.168.1.122`
  answered (SLiRP emulates ICMP - it proves nothing about TCP) and the NAS served SMB1 on 139 to the
  host. The agent's `REBOOT` then took the agent down and left Windows at the desktop - no
  restart, nothing listening - which `vmreboot.py` does not catch (it power-cycles only a shutdown
  stuck on the logo). A power cycle (`systemctl --user stop` + `systemd-run` the unit again, answer
  86Box's moved-or-copied dialog) had the agent back in 150 s.
- **Publishing a new title one file at a time was the slow part, not the NAS.** `stage-new-title.py`
  spent 40 min on NeedForSpeed3 (991 files) and 18 min on POD Gold (436 files, 1.12 GB): a fresh
  smbclient on the 2.0.2 dialect per file. One NT1 `mput` with the session STARTED in
  `_incoming/<Title>` (`-D`: a failed cd ends smbclient before any command, rc=1 - a failed `cd`
  inside `-c` would carry on in the parent) moved Starsiege's 773 files / 858 MB in 19 s; the
  per-file md5 pass after it re-put nothing and the whole publish took 2 min.

### 2026-12-15 (afternoon) - Voodoo 2 lane (`.243`, W98BUILD): Direct3D needs DirectX 7, and DirectSetup must never run from the share - four traps on the way (retro-agent DXCORE 2)
- **The Voodoo 2's 3dfx 3.02.02 kit is a DirectX 7 driver.** Under Win98 SE's own 6.1a (4.06.03.0518)
  its DirectDraw device reports `DDCAPS_NOHARDWARE` (caps 0x02000000, 0 video memory),
  SetDisplayMode returns `DDERR_INVALIDMODE`, and Direct3D offers only RGB Emulation - on the REAL
  `.243` (D3DPROBE) and in W98BUILD alike. With DirectX 7.0 (4.07.00.0700, the Quake III disc's
  redist) the same probe sees caps 0x95408041, 12 MB, and **"Direct3D HAL"**. So "the DirectX
  Half-Life needs on this box" is 7.0, not 6.1: HalfLife1's `requires.json` now asks for 4.07.00.0700
  from `Games-Library\_redist\DirectX7`. The earlier "D3D cannot be proven in W98BUILD - an 86Box
  gap" note was wrong about the cause (`~/.retro-fleet/era243/_findings/D3D-ON-VOODOO2-IN-W98BUILD.md`).
- **DX7's DirectSetup cannot install from a UNC path.** From `\\192.168.1.122\...\_redist\DirectX7`
  DXCORE 1 crashed inside the redist's own SETUPAPI.DLL and DX7's `DXSETUP /silent` returned at once;
  the same files copied to `C:\DX7L` installed in ~50 s, in the VM and on `.243`. DXCORE 2 therefore
  copies its folder to `%TEMP%\DXCORE.TMP\DIRECTX` when it is not on a fixed disk, runs the copy
  with `/local` from inside it, and deletes it.
- **Win98's network client + this NAS: a dropped read is not the end of a file, and a folder
  listing open at that moment just ENDS.** Long SMB reads fail with error 55 (ERROR_DEV_NOT_EXIST)
  mid-file - on `.243` in every GAMESYNC run and here mid-copy of DX 6.1's tree - and a
  FindNextFile handle open across the drop returned ERROR_NO_MORE_FILES: the second rehearsal
  copied **771 of 1,463 files and reported the copy complete**. Over this link a listing cannot tell
  a short folder from a whole one. Fix: the host writes `DIRECTX\DXCORE.LST` (bytes + path per
  file, an `end` line with count and total; `scripts/fleet/dxmanifest.py`), DXCORE copies exactly
  that with resumable reads (reopen + seek, 6 tries), checks every size against the share and the
  copy, and refuses a list with no `end` line. The validator fails a missing or stale list.
- **DX 6.1's DSETUP32 finds its files only under a folder NAMED `DirectX`.** It tries
  `<root>\DirectX`, then strips a trailing `\DirectX\` off the root and tries again, and otherwise
  returns -8 (DSETUPERR_CANTFINDDIR) - `dsetup32.dll` 0x10002401-0x10002559, strings `DirectX`,
  `\DirectX\`, `DIRECTX\`, `DRIVERS\`. The first manifest-checked copy sat flat in
  `%TEMP%\DXCORE.TMP` and got exactly -8; with the folder keeping its name it installed 6.1
  through GAMESYNC from the share (4.05.01.1998 -> 4.06.02.0436, two error-55 drops resumed,
  nothing left in TEMP). DX7's redist is flat and has no such test (it installed from `C:\DX7L`),
  but its DSETUP.DLL reads the current directory - so the child runs INSIDE the copy, which
  satisfies both.
- **A probe for `.243` must be built `-march=i586`.** A default i686 mingw build uses CMOV, which
  the P54C does not have: D3DPROBE died with c000001d (illegal instruction) there. DXCORE is
  built i586 and the test suite greps its disassembly for P6 instructions.
- **Never PROCKILL a FAULTED Win9x process.** When DXCORE 1 crashed inside SETUPAPI.DLL in the
  build VM (an illegal-operation dialog on screen), killing it with the agent's PROCKILL froze the
  whole guest - most likely a held Win16Mutex - and the agent reset every connection. Close the
  fault dialog instead (its OK button / UIKEY RETURN). A process that is merely spinning has been
  killed safely (the Glide probe on `.243`, 2026-12-05).
- **Proven end to end through GAMESYNC from the share, with the final DXCORE 2 (md5 e51a1791...,
  11,776 bytes, a throwaway clone of W98BUILD):** a DX 6.1 test library took the box from 4.05.01.1998
  to 4.06.02.0436 (1,463 files, 52,869,159 bytes, two error-55 drops resumed); after the restart a
  DX 7 test library installed 4.07.00.0700 (9 files, 8,020,197 bytes - one drop 5.5 MB into
  `directx.cab`, resumed), `HKLM\Software\Microsoft\DirectX\Version` read 4.07.00.0700 after the next
  restart, and nothing was left in TEMP either time. Published to `_redist\DirectX61` and
  `_redist\DirectX7` the same day, each with its DXCORE.LST (`dxmanifest.py check`: OK). `.243` got
  7.0 from a local copy (`C:\DX7L`) before that, so its first sync after the power cycle should
  install nothing - look for `dx_inst=0`.

### 2026-12-15 - `.186`'s GTX 1650 on an Intel P43 board: the Code 43s and hangs were the PCIe link, not the driver - `RMPcieLinkSpeed = 0x8000000A` (hold it at Gen1) fixed it (fleet, not 3dfx)
- **Box:** `.186` PENTIUM-D-PC - ASUS P5QL/EPU (Intel P43 + ICH10, BIOS 0408, the last ASUS lists), E5300, 3 GB, Windows 7 Pro SP1 **x64**; MSI GTX 1650, TU117, `PCI\VEN_10DE&DEV_1F82&SUBSYS_8D921462` (that subsystem ID and VBIOS 90.17.4D.40.32 point to the D6 VENTUS XS OC, which has no 6-pin connector - the card itself has not been looked at); Dell P2312H at 1920x1080.
- **Symptom:** on WHQL 452.06 or 472.12 the card started on about 2 boots in 7. The rest were **Code 43** (driver loaded, GPU failed to initialise; no nvlddmkm event, no Kernel-PnP 219). The VGA fallback has no 1920x1080 (GAMERES `edid:false`) and came up in a mode the Dell cannot show, so the screen went black - "hung at the loading screen"; set to 1024x768@60 the fallback desktop is visible. Both good starts failed later: a hard hang right after logon (no dump), and TDR 0x117 + 0x116 (`c000009a`) after 8.5 h. Not the driver branch, signature, warm vs cold boot, ASPM, MSI, BARs or BIOS.
- **Fix:** the driver's own registry value **`RMPcieLinkSpeed` = `0x8000000A`** (REG_DWORD) in the adapter's `Control\Class\{4d36e968-...}\000N` key, then a reboot. From NVIDIA's `nvrm_registry.h`: bits 1:0 `ALLOW_GEN2` = 2, bits 3:2 `ALLOW_GEN3` = 2, bit 31 `LOCK_AT_LOAD`. **Each field is 1 = ENABLE, 2 = DISABLE**, so the obvious-looking `0x80000001` would *enable* Gen2. After the reboot `nvidia-smi` reads `pcie.link.gen.max` = **1** - the driver obeying it (the card is Gen3, the P43 slot Gen2).
- **Result, one variable changed:** 5 of 5 warm reboots in a row at Code 0, 1920x1080 at 60 Hz, link x16 Gen1, and a sixth restart later that day the same. 28 Doom 3 timedemos at 1920x1080 (~110 fps, CPU-bound), 18 of them a 46-minute soak with 8x MSAA + 16x AF (GPU load up to 72 %): the link read Gen1 in every `nvidia-smi` sample (about 1,640, P0 included; x16 in all 1,254 that logged the width), with no Display/nvlddmkm/WER event and no dump. Cold power-on with the lock: not yet tested.
- **Why (likely; the speed change itself was not observed):** the link read 2.5 GT/s x16 after failed driver starts (what BIOS 0408 trains it to at POST was not measured), and the driver changes the link speed itself at init and on P-state changes; on this P43 + TU117 pair that is unreliable - at init it is a Code 43, at runtime a bus stall (hard hang, no bugcheck) or a TDR whose adapter restart fails the same way. NVIDIA's open RM (`chipset_info.c`) marks X38 "not capable of Gen1/Gen2 switch" but sets no such block for Eaglelake (`8086:2E20`, this board). Context only: Linux turns off link-bandwidth notification interrupts on this root port (`8086:2E21`, `quirk_p45_bw_notifications`) because enabling them hung P45 boots - a different mechanism, which Windows 7 does not trigger.
- **The keys:** with the driver running, `Control\Video\{GUID}\0000`-`0003` are LINKS to the adapter's Class key - a value written through `Video\...\0003` read back from `Class\...\0000` and `Video\...\0001`, and deleting it from the Class key removed it from every Video path. At Code 43 `Video\{GUID}\0000` is a separate stub holding only `Device Description`, which the link replaces when the driver starts. The trial wrote the value to both, and so does the script.
- **Re-apply after any NVIDIA reinstall** (`-clean` deletes it): `\\192.168.1.122\files\Utility\Drivers\NVIDIA-472.12-win7-x64\pcie-gen1-lock.cmd` (`check` / `undo`; it reads back what it wrote, fails loudly, and changes nothing on an unknown argument; exits 0 / 1 / 2 / 3). After `undo`, power the box fully off: beagle-lib #247 (an RTX A6000 in a Thunderbolt 5 enclosure) found the lock lasts until the enclosure is power-cycled; whether a desktop warm restart clears it is untested.
- **Not proven elsewhere:** GTX 1650 start failures are also reported on Gen1-only G33/G41 boards, where there is nothing to retrain to, so this may not fix every Core 2-era board. The pre-trial research ranked a general Turing-on-Eaglelake start-up fragility above the link theory for that reason; on this box the one-variable trial outweighs it.
- Fleetbook: `turing-on-intel-p43-pcie-gen1-lock` (driver/signing history: recipe 113).

### 2026-12-15 - Our ICD never compressed a texture asked for through GL_ARB_texture_compression's GENERIC formats: Mesa's FX_TC_NAPALM block was compiled into no build (clean-room lane, MesaFX ICD 0.1.x)
- **`#if FX_TC_NAPALM` with the macro defined nowhere is `#if 0`, silently.** Mesa's
  `fxddtex.c` stores `GL_COMPRESSED_RGB[A]` as FXT1 on a Voodoo4/5 inside that block. No
  Makefile, header or build script of `retro3dfx-gl` defines the macro, while `fxdd.c`
  advertised `GL_ARB_texture_compression` on every Voodoo4/5 all along. So a game that asked
  through the generic formats got uncompressed ARGB8888 texels while it believed it had
  compression. Nothing in `C:\retrogl.log` said so, and every build up to 0.1.90 did it, the
  deployed 0.1.89 (`d1bcbea3`) included.
- **Who it hit:** Serious Sam TFE/TSE with the "Compressed" texture quality
  (`tex_iNormalQuality` 3x) and the default "OpenGL wrapper" compression
  (`ogl_iTextureCompressionType 1`, which asks `GL_COMPRESSED_RGB_ARB` /
  `GL_COMPRESSED_RGBA_ARB` for textures of 64x64 and up, Croteam `Texture.cpp`). The staged
  presets pick quality 0/11 and ask for nothing. id Tech 3 asks for SPECIFIC formats
  (`GL_RGB4_S3TC`, DXT1/5), which the `FX_COMPRESS_S3TC_AS_FXT1_HACK` block (defined to 1)
  does store as FXT1. That is the +6 % Quake III measured on `.124` (114.4/114.9 against
  108.2).
- **Fixed in ICD 0.1.91** (fork `retro3dfx-091` `841ae17` = 0.1.90's `d10bcc6` + the review
  fixes `eda63f9`; built `ecfe084e`). 0.1.91 ran on `.124` on 2026-12-15 (Quake III, Quake II,
  Serious Sam TSE, RtCW), but no run is known to have used Serious Sam's "Compressed" quality
  (`.124`'s own saved setting was never checked), so the generic path itself has not been watched
  on silicon. A second "0.1.89" build of the same fixes, `2358bd33`, never shipped (retro-agent
  `voodoo-cleanroom/CHANGELOG.md:514-545`, the 0.1.91 section, whose hardware paragraph follows at
  `:617`). The fix:
  - the block's test runs at run time,
    `fxMesa->type >= GR_SSTTYPE_Voodoo4 && target == GL_TEXTURE_2D` - the board test the
    extensions are advertised under;
  - every compressed request is counted in the log: stored as FXT1, kept uncompressed by
    `RETROGL_TEXCOMPRESS=0`, or one FXT1 has no form for (generic
    alpha/luminance/intensity, or 1D).
- **Lesson:** a feature behind `#if SOME_MACRO` is dead until the build proves the macro is
  defined. Grep the Makefiles and headers for the DEFINE, not the `#if`. Guard (retro-agent):
  `tests/python/test_icd_texcompress_source.py` fails if `FX_TC_NAPALM` reappears in the code,
  or if the run-time test drifts from the extensions' board test.

### 2026-12-15 - EVERY Quake II "16-bit" run on the V5 6000 was a 32-bit render - on our ICD AND on AmigaMerlin's (clean-room lane + the AmigaMerlin rows already published)
- **Quake II 3.20's ref_gl never asks the ICD for 16 bits.** It always requests `cColorBits=24`,
  `cDepthBits=32` (dwFlags 0x25); `gl_bitdepth 16` only changes the DESKTOP depth through
  ChangeDisplaySettings. A desktop-following ICD turned that into a 16-bit format; a Voodoo4/5 ICD
  does not: our MesaFX `fxwgl.c` wglChoosePixelFormat remaps the request to 32 on a Voodoo4/5
  (pixel format #6, ARGB8888 + 24-bit Z + 8-bit stencil), and Glide takes the screen exclusively,
  so the 16-bit desktop changes nothing.
- **Evidence:** all 154 earlier Quake II "16-bit" logs under `retro-agent .../v56k-bench/
  scripts/benchmarks/results` print `using gl_bitdepth of 16` and then `GL PFD: color(32-bits)`;
  the 2026-12-15 open-stack round's `q2_800x16`/`q2_1024x16` logs say the same. Why "1024x768 x16"
  read 174.0 and "x32" 173.8: the same render twice. Quake III (`PIXELFORMAT: color(16-bits)`)
  and Serious Sam TSE (`Color bits: 16 (5:6:5:0)`) DO get 16-bit when asked.
- **Consequence:** specpicks' AmigaMerlin Quake II rows carry 15 duplicates labelled 16-bit (fps
  within noise of their 32-bit twins). A Quake II row is labelled by the engine's `GL PFD` line,
  never by the depth the runner asked for (specpicks `load-voodoo5-6000-open-stack.py`
  `actual_depth()`). The published 16-bit Quake II reviews (DG21, ML21, VAS) are genuine 16-bit
  on their drivers, so there is no like-for-like 16-bit Quake II row of ours until the ICD can
  honour one: opt-in `RETROGL_COLORBITS=16` (ICD 0.1.90, in progress).

### 2026-12-15 - Glide's REGISTRY KEY cost every OpenGL/Glide title ~10% on the V5 6000: mipmap dithering from the 3dfx Control Panel (clean-room lane, our h5 Glide; applies to any Glide that reads the key)
- **`HKLM\SYSTEM\CurrentControlSet\Services\3dfxvs\Device0\glide` is read by OUR Glide too.**
  hwcGetenv looks in the process environment, then HKCU, then this key. The 3dfx Control Panel had
  set `FX_GLIDE_LOD_DITHER` = 1 ("MIP Map Dithering") there by 12-05.
- **Measured cost** at 1024x768x32 on 4 chips: Quake III 97.5 -> 108.2 fps (-11%), RtCW -10.5%,
  Serious Sam TSE -11.8%, Quake II -7%. UT GlideDrv is CPU-bound and barely moves. The user chose
  off. The reviews ran with it off (the vendor default).
- **How it hid:** a "10% regression since October" survived a DLL bisect, a kernel A/B (the
  09-30 kernel read the same), boot-fresh, fill-rate, desktop-layout and CPU-accounting checks,
  because no benchmark row recorded that key. `v56k_bench.py` now records all four Glide setting
  sources and the effective value in every run's `versions.json`.
- **Rule:** before chasing a performance loss on a 3dfx box, read the Glide key and the
  environment. A control-panel tick outlives every driver swap.
- Also from the same day: Glide per-frame stats (`FX_GLIDE_STATS`, fork branch
  `retro3dfx-stats`). Quake III at 1024x768x32 feeds the card ~364 KB of commands a frame
  (~38 MB/s), the CPU waits ~1 ms a frame, and the card is bound by per-chip memory bandwidth.
  ICD shared-vertex strips gave nothing (dropped); skipping redundant combine/state calls gave
  +1.3-1.6%. Evidence: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1215/`.

### 2026-12-15 - How our h5 Glide and the VSA-100 setup unit cull and interpolate a strip, a fan and an independent triangle - read from the Glide GPL source and 3dfx's C model for ICD 0.1.87's RETROGL_STRIPS (default off; measured on `.124` the same day: no gain, dropped - the source facts below stand) (clean-room lane, retro3dfx-gl + retro3dfx-glide)
- **Our h5 Glide culls an independent triangle TWICE.** It is built with `GLIDE_TRI_CULLING=1`
  (`glide3x/h5/glide3/src/Makefile.mingw`, deployed commit 104fa84), and `_grUpdateTriPacketHdr`
  (gglide.c) builds a hardware-cull-OFF `triPacketHdr` for independent triangles "so we're
  consistent" with the software cull. But the deployed C triangle setup (`GLIDE_USE_C_TRISETUP`,
  `internal_trisetup`, gxdraw.c) sends its packet through `TRI_STRIP_BEGIN(kSetupStrip, 3, ...)`
  (fxcmd.h), which ORs in `cullStripHdr` - the strip header, hardware cull ON (so does the unbuilt
  `FAST_C_CLIP` path's `AMG_TRI_STRIP_BEGIN`). So `_grTriCull` runs (zero area, or the culled sign, on the vertices AS GIVEN) and
  the setup unit culls again. `grDrawVertexArray(GR_TRIANGLES)` just loops `grDrawTriangle`
  (distrip.c); strips and fans go to `drawVertexList` (kSetupStrip / kSetupFan), and only the setup
  unit culls those.
- **`grCullMode` writes no register on the h5, and does not refresh `triSetupProc`.** The cull mode
  lives in the packet-3 header (`sMode` bits) of every triangle packet: `grCullMode` stores
  `cull_mode` and rebuilds the headers, nothing else. The cull/no-cull triangle setup is picked by
  `_grValidateState` and `grCoordinateSpace` only, so the software cull can lag a mode change until
  the next state validation; the hardware cull does not. Harmless for what is drawn. Glide enables
  strip ping-pong only while culling (`kSetupPingPongDisable` with `GR_CULL_DISABLE`).
- **`grCullMode` is a no-op while a fullscreen context is lost.** The build has `GLIDE_ALT_TAB`, and
  `GR_BEGIN_NOFIFOCHECK` (fxglide.h) returns before the body when `!gc->windowed &&
  *gc->lostContext`: the mode is not stored, and the ICD's `fxSetupCull` pushes only on a change, so
  Glide keeps culling with the old mode. The same goes for every other state call built on that
  macro. ICD 0.1.87's strips path therefore re-asserts `grCullMode` itself (first draw of each frame,
  any context or mode change); the default path is unchanged.
- **The VSA-100 setup unit, from 3dfx's C model (`H5/CSIM`, read for guidance only):** x/y are snapped
  to 1/16 pixel by mantissa truncation (`sstCopyVertex`, SETUP.C ~736); area is computed on the three
  vertex registers in ARRIVAL order, and a zero-area triangle is rejected whether culling is on or not;
  culling XORs in the strip ping-pong bit unless the packet disables it (`sstTriangleSetup`, SETUP.C
  ~440-500); gradients are computed "on UNSORTED vertices", i.e. the arrival order (SETUP.C ~546). A
  strip vertex shifts v0<-v1, v1<-v2 and toggles ping-pong; a fan keeps v0 and does not toggle
  (`SST_SDRAWTRICMD`, GO.C ~1059); a begin vertex resets the count and the bit (`SST_SBEGINTRICMD`,
  GO.C ~1298). **Consequence:** the same triangle sent in another vertex order - a rotated window, or
  a reflected one at strip parity 1 - can get different interpolants (depth, colour, s/t/w) in the
  last bit. So `RETROGL_STRIPS=1` (strips, rotated windows) is measurement-only: Quake III's
  `GL_EQUAL` dynamic-light pass over a subset of a surface can lose pixels. `=2` sends only windows
  equal to the triangle as given, which is bit-identical.
- **Measured on `.124` the same day, and dropped.** Quake III 1024x768x32 (dither off) on the V5
  6000 with ICD 0.1.87 (`ae19269f`): 108.3 fps with the switch off, 106.6 with `RETROGL_STRIPS=2`
  (exact fans) and 108.5 with `=1` (strips), against 0.1.86's 107.8 / 108.4. No gain, so no later
  build carries it (retro-agent `voodoo-cleanroom/vcr-kmd/evidence/perf_1215/README.md:130` and
  `opt_round1/`; `voodoo-cleanroom/README.md` §15.2). The Glide and setup-unit facts above are source
  reading and still hold.
- Where it was used: fork retro3dfx-gl branch `retro3dfx-strips` (7024674), `fxstrips.{h,c}`, which
  the fork's master never took. The retro-agent half - the 0.1.87 CHANGELOG section and the tests
  `tests/native/test_icd_strips.c` (a pessimistic model of this setup unit) and
  `tests/python/test_icd_strips_source.py` - is not on retro-agent master either: it lives only on
  the archived branch `archive/icd087-strips` (abb7393c). Master keeps the verdict above.

### 2026-12-15 - vcr-kmd + h5 Glide: the garbled Quake III colours PROVEN and FIXED on the V5 6000 - and the harness can now SEE what the monitor gets (clean-room lane, vcr-kmd + retro3dfx-glide)
- **Seen, not inferred.** `vcrctl clut` read the colour table the DAC uses DURING Quake III
  (`Diag\ClutRead` = 1, the miniport's read-only kind). `vcrctl fbshot --clut` photographed the
  scanned-out overlay through that table, and it showed exactly the user's description: "mainly
  bright yellow and the graphics are garbled".
- **Proof (T1, guard off).** Under the hack's 1024x768x8 PDEV the ring logged
  `DrvSetPalette 0+256 under Glide owner N: WRITTEN`. Bank 0, which the overlay reads, held GDI's
  palette with Quake III's 2x ramp applied: Windows' reserved colours 800000/c0c0c0 came out
  ff0000/ffffff.
- **Fix, two halves, both verified:**
  - `Diag\PalGuard` = 1 holds the write: Glide's ramp stays and the colours are right, but darker.
  - Glide `104fa84` (the hack asks for a truecolour depth) gives a 16 bpp PDEV, so Quake III's
    overbright ramp goes through the gamma hook: right colours at full brightness.
  - `.124` runs both. The Glide fork's glide-devel-sezero is fast-forwarded to 104fa84.
- **Rule (CLAUDE.md "SEE WHAT THE MONITOR GETS", user directive): a picture-quality verdict on the
  V5 6000 comes from `fbshot --clut`.** Engine screenshots, GDI SCREENSHOT, fbshot without --clut and
  --probe all read the frame before the CLUT.
- **Capture artifacts, not screen faults:** a moving scene comes out in horizontal bands from
  different frames (the read spans dozens of flips), and a single dark row can be the read racing a
  flip.
- Evidence: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/colours_1214/hw/`;
  test `tests/python/test_vcr_kmd_colours_hw.py`.

### 2026-12-14 - vcr-kmd + h5 Glide: the "inverted colours" in Quake III on the V5 6000 - most likely cause found offline, NOT yet on silicon (clean-room lane, vcr-kmd + retro3dfx-glide)
- **A screenshot that looks right proves nothing about colour.** The 12-05 "Quake III colours fixed"
  rested on an engine screenshot and `vcrctl fbshot --probe`. Both read memory BEFORE the colour table
  (CLUT) the DAC uses: fbshot decoded 15-32 bpp raw, and --probe reads no CLUT. The user saw it again
  on 12-11. A colour verdict needs a CLUT read or a person at the screen. fbshot now applies the
  layer's bank, or prints `UNVERIFIED`.
- **3dfx's "DDraw communication hack" asks for 8 bpp whenever Glide's resolution equals the SAVED
  desktop's** (h5 `minihwc/win_mode.c` setVideoMode), so that the restore at close is a real mode
  change. FLEETRES gives a 4:3 CRT the desktop's own mode, so after `.124`'s desktop went to 1024x768
  every Quake III session ran over a 1024x768x8 PDEV (ring: "mode 52: 1024x768x8@100"). At the LAN
  the desktop was 1280x1024, Quake III ran 1280x960, and the hack never fired.
- **At 15-32 bpp the VSA-100's CLUT is a per-channel lookup, and the Glide overlay reads bank 0 -
  the bank an 8 bpp palette lives in.**
  - GDI takes a SetDeviceGammaRamp at 8 bpp without the driver's gamma hook: the ring shows the
    ramp stored and re-applied to the next 32 bpp PDEV.
  - Its way to apply one there is the palette. A 3-3-2 palette in that bank turns brown walls
    violet-blue and shadows magenta.
  - 3dfx's own NT driver drops that write while Glide holds the board (`GLIDE_EXCLUSION` in
    DrvSetPalette/HWSetPalette). vcr-kmd's DrvSetPalette had no owner check.
  - Inferred, not yet observed: the DrvSetPalette during the session (it logs only at TRACE).
- **Fixes, host-tested only:**
  - vcr-kmd `Diag\PalGuard` (default OFF): no palette hardware write under a Glide owner, reloaded
    at the release.
  - Glide fork branch `retro3dfx-samemode` `104fa84` (our h5 Glide only): a truecolour depth the
    desktop is not at, instead of 8 bpp. It also restores id Tech 3's overbright: the ramp then
    reaches the gamma hook. The vendor's Glide and our h3 (Banshee/V3) builds keep the hack, and
    PalGuard is their only protection.
  - Stop-gap: a 1280x1024@85 saved desktop.
  - Plan and ring citations: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/colours_1214/README.md`.
- Refuted along the way: a 1024x768@100 SLI scan-out fault, the vendor splash plugin's ABGR
  handling, slave CLUTs out of step, a CLUT loaded with the address-invert bit clear.

### 2026-12-08 (evening) - vcr-kmd: a stale tiled-shadow entry pasted an old frame over a new surface; the vertex diet on silicon - packed colour + TMU1 W pixel-exact for +1.8%, the FIFO credit off (clean-room lane, vcr-kmd)
- **Tiled render targets (D3DFeat bit 0) kept shadow entries past their surfaces.** The table is keyed by the
  surface's LINEAR block and only `DrvDisableDirectDraw` cleared it. A fullscreen D3D session at the desktop's
  own mode (1024x768x32) changes no mode, so its back buffer's entry outlived it; the next WINDOWED device's back
  buffer was allocated on that block and every Lock "resolved" the old fullscreen frame over it: d3dprobe windowed
  42/42 -> 2/42 on `.124` until a 640x480 session's mode change. The chain's `DestroySurface` never named the
  blocks either (no free logged) - still unexplained. Fix: every use asks whether the surface holding the block
  owns the entry (`vcr_trt_owns`: flip-chain colour or Z, same pitch and size); a stale one is dropped, its 3 MB
  shadow freed, two ring lines say why. Verified: 42/42 after the same sequence, probe CRCs unchanged.
- **A log line longer than the ring loses its point:** the first stale-drop line was 133-146 characters and the
  flight recorder keeps 95 - the new surface's pitch and caps (the ownership verdict) never reached it. Split in
  two events with the values in the numeric fields; a test now formats every new line at its worst case.
- **The vertex diet (`Diag\D3DFastSetup`) on silicon, System Shock 2 on the HAL at 1024x768x16:** packed sARGB
  colour + TMU1 W from W0 (0x11) is pixel-exact (iterexact CRC32 = the baseline's, texpersp 0 mismatches, the
  game's frame unchanged) and gave 35.3 vs 34.7 fps with 26% fewer setup words and 64% fewer status reads. The FIFO
  CREDIT (bit 1) missed 1177 times in 60 s of SS2 - always one entry short, an uncharged write in SS2's path - and
  ran 4% slower even verified. **SS2's HAL frame is the chip's, not the transport's:** a quarter fewer words
  bought 1.8%. Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/fastsetup_boots/README.md`.

### 2026-12-08 (later) - The Dark Engine writes its Lock-drawn HUD at pitch width x 2 whatever lPitch says; a 2D menu in 4-chip SLI needs a system-memory mirror of the primary; Thief Gold runs through ddglide at 1280x960x32; the retail Dark Engine DOES take game_screen_size up to 1024x768 (clean-room lane, ddglide)
- **Thief Gold's HUD (health shields, light gem) is drawn by Lock into the back buffer at a pitch of width x 2 - the engine ignores lPitch.** On a raw Glide LFB lock (stride 8,192 bytes) the health bar landed near row 72, four times, 128 rows apart (4-chip SLI stores a broadcast write in every chip), as dashed lines. ddglide now hands every in-game frame-buffer Lock the game-size shadow at 1:1 too (`lockshadow=1`); a shadow's pitch IS width x 2. **Correction to the entry below:** SS2's Locks write nothing in the scenes seen, but that is not a Dark Engine rule - Thief's HUD writes 5,280 pixels a frame through the same three Locks.
- **A 2D menu drawn into the primary needs a mirror in 4-chip SLI.** The game reads its own menu back (a software cursor saves the background under it), and a front-buffer read in SLI returns squashed bands. ddglide gives a never-flipped 1:1 session's primary a system-memory copy holding the real pixels and uploads only the write-watched rows at Unlock; menu grabs became exact. (The GDI view of a 640x480 Dark Engine menu is offset by 57,344 pixels and misses everything below row ~390.)
- **Thief Gold 1.37 runs through ddglide:** menus, briefing movie (its `movie_path .\MOVIES` works as written - Thief takes the path verbatim, SS2 mangles it), 640x480 at 120 fps (the cap); with `game_screen_size 1024 768` the Manor draws at 1280x960x32, 84-85 fps (the 85 Hz cap), HUD whole through the scaled shadow, no key colour. Its Video menu's "Character Detail" is a Low/High toggle (`character_detail 1`).
- **The retail Dark Engine (SS2, Thief Gold - no NewDark) takes `game_screen_size` - but only a mode in its own 87-entry table** (`grd_mode_info`; at 16 bpp 400x300, 512x384, 640x480, 800x600, 1024x768, 1280x1024, 1600x1200 - no 1280x960, no 1152x864; an earlier session's survey had already dumped it: `retro-agent/.claude/evidence-1080p/dark-sith-survey/grd_mode_tables.txt`). Measured on `.124`: a 1024x768 `cam.cfg` runs at 1024x768 (`SetDisplayMode(1024x768x16)`), 1280x960 falls back to 640x480 inside the engine on every path, and both Video menus stop at 1024x768 (the menu filters h <= 768). The agent's GAMERES register still called both "640x480, no resolution cvar" and the staged `cam.cfg` names no size, so both started at 640x480 on every box. **Fixed in agent 1.101.3** (agent lane, GAMERES): `game_screen_size` = the largest of 640x480/800x600/1024x768 the box's 4:3 target reaches; verified on `.186` and `.110` (2 values written, VERIFY wrong=0, `.186`'s next start 0 changed) and `.124`. 1600x1200 is a table mode never run, so it is not handed out.
- **Dark Engine windows ignore WM_CLOSE;** WM_QUIT to the UI thread exits from a menu, not from a mission. Quit through the game's menus.
- Evidence: `retro-agent/voodoo-cleanroom/ddglide/evidence/README.md` runs 21-25.

### 2026-12-08 - System Shock 2 at 1280x960x32 through ddglide (85 fps, the CRT's cap); its cutscenes never played anywhere, and a ddraw proxy must hand DirectShow the REAL DirectDraw (clean-room lane, ddglide)
- **Rendering above the game's mode works because SS2's in-game Locks are pacing locks.** `lockdiag` (two full LFB reads around each Lock) on `.124`: in game SS2 locks the back buffer 3x a frame (DDLOCK_WAIT) and changes **0 pixels** in every scene seen; text and HUD go through D3D. So ddglide (`render=auto`, default) opens Glide at 1280x960 for the game's 1024x768 and hands a Lock a game-size 565 shadow keyed with F81F; only non-key pixels are drawn back, scaled. Scanning the 1.5 MB shadow 3x a frame halved the rate (42.5 fps, every other 85 Hz vsync missed); **GetWriteWatch** (MEM_WRITE_WATCH) makes an unwritten Lock free: 85 fps at the cap, 110.7 fps uncapped at 1280x960x32. Auto picks the largest same-aspect mode the driver lists at >= 85 Hz: 1280x960@85, not 1600x1200@70 or 5:4 1280x1024.
- **32 bpp (`color32=1`, default):** grSstWinOpenExt(GR_PIXFMT_ARGB_8888) with a 24-bit Z (depth top 16777215, MesaFX's DepthMaxF); a raw LFB write lock in GR_LFBWRITEMODE_565 into the 8888 buffer is converted by the hardware - a 565 test patch arrived exact (255,0,0 / 0,255,0 / 0,0,255 / white). 16 bpp dither gone: neighbour noise in a dark gradient 3.34 -> 1.12.
- **SS2's cutscenes started on NO box, on any driver** (.124 both paths, .110 stock). An in-process API trace (`apitrace=1`: hot patches on COM, LoadLibrary, CreateFile/FindFirstFile, RegOpenKeyEx) showed Intro probing `cs1.avi` in the current folder, then a CD path the engine builds by swapping the first three characters of install.cfg's movie_path for its CD root (`.\cutscenes` -> `d:\utscenes`), then the exe folder - never `cutscenes\`. The disc form `d:\shock\cutscenes` fails where the first CD drive is another disc (.110: Win98 SE in D:). Fixed in the library: the ten AVIs beside shock2.exe; proven by purge + GAMESYNC on .110 (intro plays) and pushed to .186; `lgvid.ax` needs no registration (the game loads it from its folder).
- **A ddraw.dll proxy must route by CALLER MODULE, not only "is it Glide".** With the movie found, quartz.dll's VMR-7 called DirectDrawCreate itself and got the translator; releasing that object ended the game's Glide session, leaving the menu drawn into system memory after the movie. Now only calls whose return address lies in the main image (SHOCK2.ICD - SafeDisc v1 runs it as its own process) get the translator, and only an exclusive object (or the last one) ends the session. The game then draws the decoded frames into Glide's front buffer itself.
- **Front-buffer LFB reads in 4-chip SLI come back as four squashed bands** (back-buffer reads are fine): a menu/movie frame grab of the primary is unreadable that way - grab the back buffer, or read chip 0's copy through the GDI view.
- **The agent's DIRLIST answers `[]` with status 0 for a folder that does not exist** - the same answer as an empty folder. Verify a purge with `if exist "<dir>\"`, not DIRLIST.
- Evidence: `retro-agent/voodoo-cleanroom/ddglide/evidence/README.md` runs 11-20.

### 2026-12-07 (afternoon) - A ddraw.dll proxy must export ddraw's WHOLE table: the Direct3D runtimes import its internal entry points; SS2's retail engine takes only 640x480/800x600/1024x768; SS2's movies do not start on either path (clean-room lane, ddglide)
- **The off switch of a ddraw.dll proxy is only as good as its export table.** In the game's process every module that imports "ddraw.dll" binds to the proxy - including `d3dim.dll` (AcquireDDThreadLock, ReleaseDDThreadLock, D3DParseUnknownCommand, DDInternalLock, DDInternalUnlock) and `d3dim700.dll` (the same + CompleteCreateSysmemSurface), read from `.124`'s own XP SP3 binaries. ddglide exported only the nine public entry points, so with `ddglide.ini` enable=0 SS2 got the real DirectDraw and NO Direct3D runtime under it and said "Your video card is not compatible with System Shock 2". Fixed by exporting all 22 names at the system's ordinals, the 13 internal ones as jmp thunks to the real export (`ddg_fwd.c`); verified on `.124` (menu + 3D on the D3D HAL, D3DIM.DLL loaded). Export forwarders ("ddraw.Name") cannot do it: the name resolves back to the proxy.
- **Retail SS2 has a resolution setting (`game_screen_size` in `cam.cfg`) but accepts only its own three modes**: the menu lists 640x480, 800x600 and 1024x768 while the driver lists up to 1600x1200, and `game_screen_size 1280 960` falls back to 640x480. GAMERES's `gr_incapable` row ("640x480, no resolution cvar") is wrong on both counts. Higher than 1024x768 has to be rendered by the translator above the mode the game asks for.
- **SS2's Intro and Credits start no movie on `.124` on either path** (translator or real DirectDraw): no video DLL is ever loaded (`tasklist /m`), with the LG Video Renderer (`LGVID.AX`, `{9F711C60-0668-11D0-94D4-0000C02BA972}`) registered or not. A fault of the staged tree, open. Evidence: `retro-agent/voodoo-cleanroom/ddglide/evidence/run8_movie`, `run9_passthrough`, `run10_1280x960`.

### 2026-12-07 (later) - System Shock 2 on Glide through our own DirectX 6 translator: 99.9 fps (vsync cap) / 131.6 uncapped vs 32-33 on the D3D HAL (clean-room lane, ddglide)
- **`voodoo-cleanroom/ddglide`** is a `ddraw.dll` beside the game implementing the DX6 subset the Dark Engine uses on our h5 Glide (4-chip SLI, cfg 5). Pre-transformed D3D vertices map almost 1:1 onto Glide's; the menus (drawn into the primary) and the HUD go through Glide's LFB lock, which answers per chip in SLI. Frame within 0.52/255 of the HAL's. Evidence: `retro-agent/voodoo-cleanroom/ddglide/evidence/README.md`.
- **Four things the silicon forced:** with TEXUMA, `grTexMinAddress` is **0** (a valid texture address, not "full"); the Dark Engine refuses a driver whose free video memory does not drop as it creates textures ("does not accurately report texture memory usage"); `IDirect3D3::CreateMaterial` must work (the viewport background); `grLfbReadRegion` returns four squashed bands in SLI, the LFB read lock does not.
- **`glide3x.dll` imports `ddraw.dll`:** in a process where a translator IS ddraw.dll, Glide binds to it. Route calls whose return address lies in glide3x.dll to the real ddraw, loaded by full path.
- **A GDI screenshot of a fullscreen Glide session shows Glide's memory through GDI's mapping** (shifted, with a garbage band), not the frame; grab the frame inside the session. To read an error dialog behind it, enumerate its child windows (`winsnoop`).

### 2026-12-07 - System Shock 2's Direct3D frame is the programmed-I/O transport, not the chip's fill; SS2 has no OpenGL path, and "OpenGL is faster" here means Glide (clean-room lane, vcr-kmd)
- **Measured with new rdtsc profile counters** (`Diag\D3DFeat` bit 1, log-only, `include/vcr_prof.h`) on `.124`, SS2 1024x768x16, one VSA-100, tiled targets: 31.3 ms a frame = 21.9 ms inside the D3D calls (only 3.7 ms of it spinning for PCI FIFO room, 3,900 status reads a frame; one shadow copy ~1.85 ms), 1.9 ms in Locks (the other copy), 6.4 ms outside the driver. The game thread was 77 % kernel / 17 % user over 20 s (wmic `Win32_Thread`). The remaining ~16 ms is ~43,000 single uncached register writes a frame (up to 15 per vertex, colour as four floats), ~0.37 us each behind the HiNT bridge - though part may be writes RETRIED by the chip below its PCI FIFO low-water mark (10 entries, `pciInit0`), which `VcrDdRoom` does not reserve. Earlier models put SS2's frame on fill; the spin time says the CPU is mostly feeding the bus, not waiting for the chip.
- **The log gate (G52 A):** `VcrDd` formatted and IOCTL'd every event, and the miniport then discarded ~210 a frame above LogLevel 2 (a DEBUG line per texture bind). Dropping them before the IOCTL saved 0.4 ms a frame. Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1207/prof/README.md`.
- **No version of the Dark Engine renders through OpenGL or Glide** (retail = Direct3D 6, `lgd3d\d6*.cpp`; NewDark = D3D9 + the legacy DX6 path), and no DirectDraw->OpenGL layer fits our GL 1.2 MesaFX ICD (DXGL needs GL 2.0 + FBO; WineD3D 1.7.52, the last XP build, wants a second "fake" context our fullscreen single-context ICD refuses and answers every Lock with `glReadPixels`). On this card OpenGL is fast because of the Glide under it: command FIFO, tiled buffers scanned out directly, 4-chip SLI. The route for SS2 itself is an SS2-only `ddraw.dll` -> Glide3 translator; the D3D driver route is the vertex diet (G48/G58), fans (G49), the command FIFO (G47), copy-free flips and SLI.
- **The staged SystemShock2 is unpatched 1.0 retail** (all 79 files match the CD's `SHOCK\` folder; no 2.3 patch, no NewDark on the share).

### 2026-12-06 (afternoon) - Tiled render targets through private shadows: System Shock 2 +50 % on one VSA-100, and the chip will not draw a tiled Z beside a linear colour buffer (clean-room lane, vcr-kmd)
- **The design that ships:** the 3D engine draws a flip-chain buffer and its Z into private 4 KB-aligned TILED shadows. One 2D copy (the source base with `SSTG_IS_TILED`, bit 31, and the stride in tiles - 3dfx's DDBLT32.C addressing) brings the linear block current before a Flip, a Lock or a Blt, and back after a CPU/2D write. Scan-out, desktop, Lock and Blt stay as they were. `Diag\D3DFeat` bit 0, on master 5236353c.
- **Measured on `.124`:** SS2 1024x768x16 went from ~21.2 fps (the same driver unarmed) to 31.9-35, with one resolve and one unresolve per frame (its ~3 HUD Locks). The flip wait never fires, since drawing never touches a buffer the screen may show. Every GDI capture is now a whole frame.
- **Hardware fact (found by d3dprobe, 2/42 windowed):** a tiled aux (Z) buffer beside a LINEAR colour buffer does not render. Glide never mixes them, and now neither do we: the Z is tiled only with its colour.
- **The 2D engine's tiled-to-linear copy works on the VSA-100 as the vendor used it.** It is the building block for anything that keeps scan-out linear while the 3D engine draws tiled. Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1205/tiledrt/`.

### 2026-12-06 (later still) - The ICD's forced -0.5 LOD bias cost RtCW 21% and Quake III 4% on the V5 6000: ICD 0.1.86 defaults it to 0 (clean-room lane, MesaFX)
- **A "sharpening" negative LOD bias is not free on a fill-limited card.** It picks a larger mip level, so it reads more texels. The ICD re-applied -0.5 at every texture setup, a Voodoo3-era tweak, and it also overwrote the application's own `GL_TEXTURE_LOD_BIAS_EXT`.
- **Measured A/B/A on `.124`** (4 chips, 1024x768x32, vsync off): RtCW 52.5 / 63.6 / 52.2 and Quake III 94.0 / 97.5 / 94.1 with `FX_LOD_BIAS` unset / 0 / unset. 0.1.86 on the box reads RtCW 63.9 and Q3 97.5. `FX_LOD_BIAS=<v>` still forces a value.
- **Bench trap:** the all-ours lane stages the checkout's `out/glide3x_h5.dll` beside the game. A stale build there (38a891e8) silently replaced the deployed Glide (07c96fd9) in every all-ours row. Check the md5 the bench prints against `system32\glide3x.dll`. Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1205/lodbias_ab/`.

### 2026-12-06 (later) - Tiled colour + Z buffers double vcr-kmd's D3D fill on one VSA-100: the linear layout was the 3.6x gap's main cause (clean-room lane, LAB rows)
- **Measured with the tiled buffer lab on `.124`** (`vcrctl lab set 0/1/3` between `d3dprobe perf --fill` runs, 1024x768x16, one chip, 166.8 MHz), in px/clk: texture + Z went from 0.252 to 0.301 with Z tiled and to **0.563** with Z + colour tiled (2.23x). Z only went from 0.488 to 0.928, blend from 0.576 to 0.954, and flat fill stayed at 0.97.
- **The colour buffer is the bigger half.** Tiling only Z buys 19%. Any memory access pattern that reads and writes the colour buffer (blend, Z-tested writes) pays the linear layout's page misses.
- **Our Glide on the same chip reads 0.851 for texture + Z**, so the remaining 0.563 to 0.851 gap is still unexplained (2PPC was ruled out at 1PPC).
- **Product path:** tiled render targets (4 KB-aligned allocation, tiled scan-out, an untiling Lock, the 2D engine's tiled flag). This is also the layout 4-chip SLI needs. Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1205/tiledlab/`.

### 2026-12-06 - System Shock 2 "polygons flickering" on `.124` was our D3D HAL drawing into the buffer still on screen: Flip returns before the retrace latches it (clean-room lane, vcr-kmd)
- **A flip is not done when Flip returns.** The chip latches the new start address at the next retrace, and until then the old front is scanned out. It is the buffer a double-buffered game draws its next frame into. vcr-kmd's Lock and Blt refused it while the flip was pending; DrawPrimitives2 and Clear2 did not. SS2 draws its walls first and the tram car last, so the car vanished for up to a refresh on every frame.
- **The flip counters said so all along:** the user's 11.6 h session logged `flips 948844: retrace 3512, deadline 945331`. Almost every flip "completed" by the deadline, because nothing polled. That ratio is the signature of a D3D game that never waits for its flips.
- **Measured fix (Diag\D3DSafe bit 4, vcr-kmd 5ec3c20c):** 1151 of 1154 frames waited, longest 9.9 ms at 100 Hz, none capped. The flips now complete by retrace (1111/1154). Cost: 21.72 to 19.16 fps (-11.8 %). Correct vsync'd double buffering idles until the retrace; the command FIFO and swapbufferCMD flips are what overlap it.
- **Do not judge this flicker from screenshots:** GDI's capture reads one buffer of the flip chain, the back buffer every other frame. Both arms show half-drawn frames. Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1205/ss2_flicker/`.

### 2026-12-05 (later still, CORRECTED) - a UE1 Glide BENCH on `.124` is vsync-capped at 60 fps by the staged GlideDrv `RefreshRate=60Hz`; a player using the desktop icon never was (game config, agent GAMERES - no driver lane)
- **Before calling a cap a user-facing bug, run the title the way the user starts it.** v56k_bench starts `UnrealTournament.exe` directly. The Play and Join launchers have written `RefreshRate` from `FR_HZ` at every start since 2026-10-02, and on `.124` `FLEETRES.EXE -cmd` answers `FR_HZ=100` and `FR_UE1DEV=GlideDrv`. The first version of this entry blamed the user's "not as fast" on the 60 Hz cap. That was wrong: their UT was already at 100 Hz, and what remains is the CPU limit.
- **Measured (bench, UTbench 1024x768x16, 4 chips, vsync on):** 55.36 avg with **max 60.71** at the staged 60Hz; 62.71 (max 89.69) at 100Hz; 63.69 with vsync off. A max that sits at the refresh is the giveaway. Triple buffering (62.52) and `CacheSizeMegs=32` (62.46) changed nothing.
- **On a Voodoo box UE1 renders through GlideDrv, so `[GlideDrv.GlideRenderDevice] RefreshRate` is live** (retro-agent CLAUDE.md said otherwise). GlideDrv takes only its own strings, 60/70/72/75/80/85/90/100/120 Hz, and falls back by itself.
- **Fix, so bench rows and non-launcher starts (the "3dfx Voodoo" shortcut, the bare exe) are not capped:** GAMERES `%GLIDEHZ%` writes the launchers' own number (FR_HZ stepped down to GlideDrv's table). Agent 1.101.1 took the per-target best instead, which could rewrite the launchers' value forever on a box whose desktop is not at its best rate; 1.101.2 fixes that. Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/perf_1205/ut99/refresh_ab/`.

### 2026-12-05 (late) - "Unreal Tournament stutters once in a while" on `.124` was the agent WATCHDOG, not a driver: a batch loop started six processes every 90 s (fleet tooling - no driver lane)
- **Measure stutter, not averages.** An fps average barely moves for 2-5 s of 15-23 ms hitches every 90 s. `retro-agent/scripts/benchmarks/hitchprobe.py <ip>` runs a CPU-bound spinner hidden at NORMAL priority, as a game's loop is, and groups the gaps into bursts. The burst INTERVAL identifies the culprit: here it was ~95 s.
- **Numbers on `.124`, 200 s each:**
  - batch watchdog running: 47 gaps over 4 ms (17 over 10 ms), max 22.8 ms;
  - no watchdog at all: 1 gap of 4.8 ms;
  - native watchdog installed: **0 gaps over 4 ms**.
- **Why the batch loop cost that much.** Every 90 s, `agentwd.cmd` started ping, tasklist (which wakes WMI), find, netstat, find and findstr, plus a `cmd.exe` per `for /f`. That is process creation on a single core.
- **The fix.** `retro-agent/agent/tools/agentwd.exe` 2.1 (`agentwd.c`, with its decisions in `agent/shared/agentwd.h`) asks the same two questions in-process: a Toolhelp snapshot, and GetTcpTable loaded at run time. Installed on `.124` (retro-agent `effd5b00`). After a reboot, explorer started it from the Run key, and its first look found the agent serving.
- **XP `Process32Next` returns FALSE in two cases:** at the end of the list, and when mapping the snapshot section fails, which can happen before the agent's entry. Only `ERROR_NO_MORE_FILES` means the walk saw everything. A walk that does not list the process asking is not a listing either.
- **IDLE priority does not keep a thread off the CPU.** While a CPU-bound game runs, XP's balance-set manager runs a thread that has been starved for about 4 s at priority 15 for a quantum. A look takes well under 1 ms, so it does not show at hitchprobe's 4 ms threshold; a heavier periodic task would.
- **CPU time cannot show a sub-millisecond periodic task on XP.** Process times are charged by sampling at the 15.6 ms tick: the watchdog's `UserModeTime` stayed at one tick for 190 s while it was looking. Use `OtherOperationCount` (GetTcpTable is an IOCTL) or `PageFaults` (each snapshot maps a new section) to prove it ran.
- **Still open for UT on `.124`:** chip count was already verified as 4. The UTbench A/B of `CacheSizeMegs` 4 vs 32 has not run yet.

### 2026-12-05 (evening) - vcr-kmd D3D on `.124`: G01+G03 proven on silicon (SS2 after Quake II draws full textures), and a DirectX 5 game's filter arrives as RENDER states the HAL never read (clean-room lane)
- Diag\D3DSafe=3 (bit 0 stale command FIFO guard, bit 1 D3D-owned 3D baseline) on vcrmp a89cd341 / vcrdd e8fb8d88. With it, **System Shock 2 run straight after a Quake II session draws full textures**. The old driver drew lightmaps only until `vcrctl reset-engine`. Quake II is unchanged at 99.6 fps, and SS2 throughput matches the 21.8 fps reference.
- **Jedi Knight (IDirect3DDevice2) drew point-sampled:** the game sets its filter with `D3DRENDERSTATE_TEXTUREMAG/MIN` (17/18), and the DP2 runtime hands those to the driver unchanged. Our HAL took filters only from `D3DTSS_MAG/MINFILTER`, so every combine logged textureMode `..09`. `include/vcr_legacyrs.h` now maps TEXTUREMAG/MIN and TEXTUREADDRESS/U/V onto stage 0 in `set_rs`, giving textureMode `..0f` and bilinear frames at the same 22 fps. TEXTUREMAPBLEND is deliberately left unmapped until an A/B shows it is needed. Tests: `tests/native/test_vcr_kmd_legacyrs.c` and `tests/python/test_vcr_kmd_legacyrs.py`. Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/lan_20261205/d3dsafe/`.
- **`deploy_box.py install` sets Diag LogLevel 3**, and SS2 at level 3 wraps the 16k-entry ring within one run, which loses the context-create timestamp the fps calculation needs. Put it back to 2 after a deploy.

### 2026-12-05 (later) - SiN's autoexec.cfg never ran on ANY box (8 KB command buffer); full 16-bit textures are free on `.243`

- **SiN Gold's three `autoexec.cfg` files (base, ctf, 2015) were ~10 KB, mostly comments.** id Tech 2's command buffer is 8192 bytes, and `Cbuf_AddText` drops a file that does not fit *whole*. The only trace is one console line, `Cbuf_AddText: overflow`, right after `execing autoexec.cfg`. So nothing in those files ran, including `exec fleetres.cfg`. Every launcher's texture, sound and resolution settings were silently ignored on every box. Each file is now trimmed to ~1.2 KB, with the notes moved word for word to `SiNGold/README-AUTOEXEC.txt`. Pushed to .243, .186 and .124. The log now reads `execing autoexec.cfg` → `execing fleetres.cfg`. The validator now fails any id-engine startup cfg over 7168 bytes (`config-too-big`; retro-agent `8a577f8b`).
- **The 8-bit half-size textures from SiN's low preset (`con_texmode 1`, `gl_picmip 1`) bought nothing on the P166.** Timedemo on the Voodoo 2 at 640x480: demo1 went from 11.6 to 12.0 fps and demo2 from 11.6 to 11.5 with full-size 16-bit textures. The CPU is the limit. The SiN Voodoo launchers now use 16-bit full-size textures (`68e6bf18`). This was the likeliest source of the grain seen in SiN.
- **Our Glide 2 (`83ca6d9`) and stock 3.02.02 are equal in SiN** (11.9/12.0 vs 11.6/12.0).
- **A SiN log on Win9x is unreadable until the game closes it.** `qconsole.log` reads 0 bytes while SiN runs, so wait for `sin.exe` to exit before reading the log.
- **A SiN started by the agent needs its own folder as the working directory** (a `cd` in a .bat). Started from anywhere else it fails with `Couldn't load pics/default.pal`.

### 2026-12-05 (later) - `.243` restarts stalled on a leftover DOS box; safe-reboot now closes them and checks the box came back

After a benchmark batch `safe-reboot.py .243` got `OK`, but the box never went down: the agent kept answering, and the operator found a command window still open on screen. On Win9x every LAUNCH child gets its own console. A run that was killed can leave that console behind, and Win98 will not shut down past a running DOS VM. Its "terminate it now?" dialog defaults to **No**, so an unattended restart waits forever. **Fix (retro-agent `0113b95c`):**
- `scripts/fleet/win9xclose.py` closes every DOS box except the agent's own, matched by pid because the agent's console is renamed after its last command. It closes them with WINKEY9X WM_CLOSE and answers Y to the dialog that raises.
- `safe-reboot.py` runs that close before REBOOT on a 9x box and refuses to reboot if anything stays open. Afterwards it confirms the agent went away and came back, exiting 6 if the box never went down and 7 if it never returned.
- The Win9x bench closes its own leftover DOS boxes at the end of a run.

**Don't trust REBOOT's `OK` on Win9x; check that the agent actually went down and came back.** Fleetbook recipe #121.

### 2026-12-05 - Voodoo 2 lane on `.243` (P54C 166, Win98): our open Glide 2 runs - gcc had hoisted the MMIO status read out of the idle loop

Clean-room lane (retro-agent `voodoo-cleanroom/voodoo2/`, fork `voidsstr/retro3dfx-glide` branch `voodoo2` `83ca6d9`). Tests: `retro-agent/tests/python/test_voodoo2_glide_fixes.py`.

- **3dfx's cvg init code is only correct under a compiler that never caches memory.** `GET(s)`/`SET` were plain lvalues and the gcc `P6FENCE` was a non-volatile `asm` with no `"memory"` clobber, so gcc -O2 read `status` ONCE before `sst1InitIdleFBINoNOP`'s `while(1)` and spun on the copy: every `grSstQueryBoards` hung in `sst1InitDacDetect`. Found with a flushed-per-line trace (`FX_V2_TRACE`), confirmed in the disassembly. Fix: volatile MMIO + `asm volatile(... "memory")`, and the loop bounded.
- **A P5 has no MTRRs and 3dfx's guard is commented out** (`gpci.c`: `/* && family >= 6 */`). `sst1InitCaching` now asks CPUID.1:EDX bit 12.
- **fxgasm run on a 64-bit host writes 64-bit offsets** (`reg_ptr` 0x08, fog count 0x80): generate them with the target compiler (`fxgasm_cross.sh`, FXGASM_CROSS=1). mingw's `pow` and `__mingw_sformat` carry CMOV/FCOMI - #UD on a P5; `build-v2.sh` audits the DLL for them.
- Quake II timedemo 640x480: ours 25.2/23.6 fps vs stock 3.02.02 24.0/23.4. CPU-bound - 800x600 is free.
- **Quake II reads `s_khz` when DirectSound opens, before any cfg** - only an early `+set` changes it. 11 kHz 8-bit was the crackle; 22 kHz 16-bit costs 2-3% on the P166, now in the staged launchers.
- **Quake II hangs on exit after a timedemo** (stock and ours, Glide never gets a close); every forced kill degrades the box (fps 25 -> 16.6, then DirectSound init hangs). Reboot between batches. A reboot after such a run left `.243` off the LAN (Win98 stuck shutting down; no WoL on its 3C509) - needs a hand.
- Video filter threshold default 0x080408 sits ON one RGB565 dither step; ours uses 3dfx's own 0x180c18. Not yet judged by eye (no analog capture).

### 2026-12-04 (late night) - vcr-kmd on `.124`: the HAL's fill cases on OUR h5 Glide - one pixel a clock flat is the same chip, and Glide at ONE pixel a clock still holds Z/texture/texture+Z at 0.94/0.94/0.85 where our HAL falls to 0.36/0.45/0.24; and `FX_GLIDE_SWAPINTERVAL=1` in a box's environment turns every Glide fill row into refresh/k (clean-room lane)

Clean-room lane (retro-agent `voodoo-cleanroom/vcr-kmd`; glidelab `fill --tex/--zt/--point/--no2ppc`, landed with the swap pin below). Evidence: `vcr-kmd/evidence/ss2_1204/INDEX.md` ("The same cases on Glide"), rows `glidefill_1204.jsonl`. 1280x1024x16@85, one chip, 166.806 MHz, 8 layers, 120 frames.

- **2PPC is not the gap for System Shock 2's kind of pixel.** Glide 1PPC / our HAL: flat 0.999 / 0.955, Z 0.941 / 0.360, one texture 0.938 / 0.452, texture + Z 0.851 / 0.236 (**3.6x**), two textures 0.841 / 0.400 (Glide runs multi-texture at 1PPC anyway). 2PPC adds 5 % to texture + Z (0.891). The HAL behaves like ~1 memory access a clock (blend 2 streams 0.47, Z 3 0.36, texture + Z 4 0.24); Glide does not. The remaining known difference is the buffer layout (tiled vs our linear) - inferred until the tiled-target lab A/B runs on the HAL itself.
- **A Glide fill number whose fps is refresh/k for a whole k is a retrace count.** `.124` carries `FX_GLIDE_SWAPINTERVAL=1` in its machine and user environment (the stability campaign's vsync for the games), and h5 Glide lets any value >= 0 override every `grBufferSwap`'s own interval (`gpci.c:1868` reads it once in grGlideInit, `gglide.c:2749` applies it), so `grBufferSwap(0)` waited for the retrace: the first ten rows read 28.35 / 21.26 / 14.17 / 12.15 / 9.45 fps = 85/3, /4, /6, /7, /9. glidelab now pins `-1` (Glide's own "honour the app") in every run and reports what the box held as `inherited_swapinterval`. Any other Glide benchmark on a box with that variable set is capped the same way.
- `glidelab_run.py`'s default `--glide` (`C:\Games\Quake2Complete\glide3x.dll`) is no longer on `.124` (moved aside as `glide3x_38a891e8.bak`); our h5 build is system32's - pass `--glide C:\WINDOWS\system32\glide3x.dll`.

### 2026-12-04 (night) - disc-mount launchers: VOLID is the label `vol` PRINTS (Joliet when the image has one), and `:finddisc` must match the WHOLE label - SoF's `SOF` took SoF II's `sofii_1` disc (fleet tooling, no driver lane)

retro-agent `provisioning/discmount/` + `scripts/validate-staged-library.py`. Tests: `tests/python/test_disc_label_whole_match.py`. Narrative: `docs/lan-multiplayer-status.md` ("Two traps found the same day").

- **`vol` prints the JOLIET label when the image has one, not the PVD's.** XP's CDFS uses the first type-2 descriptor whose escape (bytes 88-90) is `%/@`, `%/C` or `%/E`; its label is UCS-2BE at bytes 40-71, trailing NULs and spaces stripped. The scan runs from sector 16 and STOPS at the terminator or at the first descriptor whose version is not 1 (both loops in the published CDFS source, `fsctrl.c` - read from the source, not measured on XP), so an ISO 9660:1999 EVD (type 2, version 2), which genisoimage `-iso-level 4` writes ahead of the Joliet SVD, hides the Joliet label and the PVD's shows; no library image has one. A blank Joliet label prints "has no label." - there is no fallback to the PVD. With no Joliet descriptor the PVD label shows. Max Payne's image: PVD `MAX_PAYNE`, Joliet `Max Payne`; `vol` in the XP build VM printed "Volume in drive D is Max Payne".
- **Max Payne's VOLID flipped twice, and a validator overrode a measurement to do it.** 2026-08-30: the `.124` hardware test found `MAX_PAYNE` never matching and corrected it to `Max Payne` (written down in the title's own `README-FLEET.txt`). 2026-08-31: the validator's PVD-only check called that wrong and it was reverted (commits `2500785f`, `ede394d2`; the 08-31 entry "A LAUNCHER'S VOLID CAN SILENTLY NEVER MATCH" below has the direction backwards). 2026-11-11: the readiness review flagged it. 2026-12-04: re-confirmed in the VM and restored in the library. From 08-31 only the MARKER fallback has found the disc - and on each box it still does until the 12-04 library fix reaches it (next `GAMESYNC RESET` + `START`). **A check that contradicts a hardware measurement recorded in the title's tree is a reason to re-measure, not to "fix" the launcher.**
- **The substring test accepted another title's disc.** `vol %%D: | find /i "%VOLID%"` passes any label CONTAINING VOLID: SoF's `SOF` passed on SoF II's `sofii_1` (reproduced on XP). Launchers never unmount, so a parked SoF II disc would make SoF's launcher skip its own mount and start against the wrong disc. The `:finddisc` half was reproduced in the XP build VM (old test: `DISCDRV=D` with `sofii_1` mounted; new test: none); the CD-check failure after it is deduced and was never run on a box. Now `findstr /i /l /e /c:" %VOLID%"` - the whole label, anchored at the end of `vol`'s line after a space. Measured on XP with Max Payne mounted: `Payne`, `Max Payne`, `max payne`, `is Max Payne` found the drive; `MAX_PAYNE`, `ayne`, `Max`, `x Payne` did not. **So a VOLID that is the tail of a longer label after a space still passes** (`Payne` vs `Max Payne`); the validator's collision check models exactly that.
- **The validator now** reads the shown label (`iso_volume_label()`, 2048/2352/2448-byte sectors), FAILs a VOLID that its launcher's label test can never pass on its own disc (a tail after a space, like `Payne` for `Max Payne`, still passes; the collision check catches one that also passes on another disc), a blank label, an image path that climbs out of the title, and any launcher whose label test accepts another title's disc (identical copies of one disc excepted; its message names a remedy only after checking that it would refuse that disc); it WARNs on a launcher still running the substring test, or one whose test it cannot model. `scripts/fleet/mdf2iso.py --probe` prints both labels and names the one `vol` shows.
- **Shipped to the LIBRARY only.** All 20 generated launchers were regenerated (`make-mount-launcher.py --all`) and published 2026-12-04, each read back through `/mnt`; Jedi Academy's VOLID is now `JEDIACAD_1`, its whole label. `_deploy_generation.txt` was NOT bumped (`.124` is mid-campaign and a GAMESYNC would overwrite the user's SS2 `cam.cfg`), so a box gets them at its next `GAMESYNC RESET` + `START`; until then a box holding both SoF titles can still take a parked SoF II disc. `StarCraft\BroodWar\Play Brood War.bat` is a hand copy with no spec and still runs the substring test (validator WARN; a spec needs a hardware test).
- **Ship-order trap:** a checkout older than this change still reads only the PVD and will call Max Payne's `Max Payne` wrong. Do not "fix" it, and do not re-ship launchers from an older template.

### 2026-12-04 (evening) - vcr-kmd D3D on `.124`: System Shock 2's artifacts are G03, its slowness is FILL on one chip, and our HAL's LINEAR render targets pay about one memory access a clock (clean-room lane)

Clean-room lane (retro-agent `voodoo-cleanroom/vcr-kmd`, vcrdd 95678704). Evidence and tables: `vcr-kmd/evidence/ss2_1204/INDEX.md`, raw fill RESULTs `fill_1204.jsonl`.

- **The user's SS2 artifacts are G03, proven A/B/A in SS2 itself.** Clean after boot (matches the `.133` GeForce4 reference frame); after ONE clean Quake II timedemo (MesaFX over our h5 Glide, PASS 82 fps) every textured surface is black and only lightmaps draw (80.7 % of pixels differ); `vcrctl reset-engine` with nothing running, same launch: clean again. The user had played SS2 right after three Quake II sessions and a Carmageddon II Glide session. Fix: G03's D3D-owned register baseline (`Diag\D3DSafe` bit 1), in progress on top of G01.
- **SS2 is GPU-fill-bound on one chip - the clock A/B.** Same scripted 60 s tram ride at 1280x1024x16, only the master core clock changed live (`vcrctl clock set`, nothing running): 166.806 MHz 12.71 fps, 149.744 MHz 11.33 fps - fps x0.891 for clock x0.898. Frame time = 1.7 ms + 59 ns per screen pixel = **~9.8 GPU clocks per screen pixel**. This contradicts G51's "D3D is transport-bound, SLI buys nothing today" for this title.
- **Our HAL pays for every memory stream; Glide does not** (`d3dprobe perf --fill`, new, 1280x1024x16, one chip): untextured **0.955** px/clk, + alpha blend **0.468**, + Z **0.360**, one texture **0.452**, two **0.400**, texture + Z **0.236**. Our own h5 Glide on the same chip and kernel: **1.98 flat, 1.89 blended** - blending costs Glide 4 %, our HAL 51 %.
- **The difference to test: Glide's colour and aux buffers are TILED** (`gsst.c:2957`, `strideInTiles | SST_BUFFER_MEMORY_TILED`; the linear form is `#ifdef HAL_CSIM` only), **ours are LINEAR** (`include/vcr_3dseq.h:72-74`, from the linear DirectDraw heap). SPEC (`avenger_spec.doc` L6052): *"Tiled memory is suited for 3D performance, where localized access is needed"*; L6435 *"Tiled, interleaved bank memory organization for optimal performance"*. Tile = 128 B x 32 rows = 4 KB. The second known gap is 2PPC (G50): the HAL's untextured 0.955 is the one-pixel ceiling. A tiled-target lab switch is the next A/B (inferred until measured).
- **Retail SS2 (Dark engine 1.0, SafeDisc v1, lgd3d DX6) is 16 bpp only.** `cam.cfg`'s `game_screen_size` is honoured above the menu's 1024x768 (1280x1024x16 ran); `game_screen_depth 32` in both cam.cfg and shock.cfg falls back to 640x480x16, and the game rewrites cam.cfg on exit. 32-bit colour means NewDark, whose D3D9 display already runs on this HAL (Thief II NewDark 1.26, 1280x960x32).
- **Measuring tip:** a GDI `SCREENSHOT` of a DirectDraw page-flipping title reads the fixed GDI primary, which is the back buffer half the time - Dark draws far to near, so a frame can lack exactly the HUD and objects. Judge from several frames.

### 2026-12-04 - vcr-kmd on `.124`: an ordinary quit leaves Glide's command FIFO on when the engine drops its window first; a CLEAN close still leaves 3D state that breaks D3D - an engine reset cures both, a mode set cures neither (clean-room lane)

Clean-room lane (retro-agent `voodoo-cleanroom/vcr-kmd`, stack vcrmp fda1b8c9 / vcrdd 95678704 / h5 glide3x 07c96fd9 / ICD 0.1.84). Evidence and the full write-up: `vcr-kmd/evidence/stability_1204/g01_e0_lost_context_close.md` (stability campaign, `scripts/benchmarks/v56k_stability.py`).

- **The CLOSE ORDER decides whether the FIFO is left on, and a plain quit can do it.**
  - Left on (cmdFifo0 baseSize 0x1fe, status 0x1f, after the game's own quit): ioquake3 (SDL2) 4/4 and UT99 (Epic's OpenGLDrv) 2/2.
  - Closed clean: Quake II 0/3, CS 1.6 0/3, SoF2 MP 0/1.
  - Mechanism: an engine that tears down its window or fullscreen state BEFORE `wglDeleteContext` gets its Glide session marked lost by Glide's XP alt-tab hook (`_XPAltTabProc`: `WM_DISPLAYCHANGE`, `WM_ACTIVATEAPP(FALSE)`). vcr-kmd does not implement HWCEXT 0x17, so the hook's dummy word is the only "lost" there is; that is also the `hwcext 17` WRN in every GL session. `grSstWinClose` then takes the lost branch: `hwcResetVideo` does DirectDraw work only and never writes `cmdFifo0.baseSize`.
  - Ring signature of such a close: `SLI/AA off: display reset` under the open session, then the desktop mode, `DirectDraw exclusive 0`, and views released at exit. There is NO Glide SLI disable, `VGA_RESTORE` or `HWCRLSEXCLUSIVE`.
  - UT99's own log shows the order: "Windows client shut down" comes before "Rendering shut down".
- **Two more triggers, both measured, both reachable by a player.**
  - A popup that takes the foreground: WinQuake's "Confirm Exit" MessageBox, raised by WM_CLOSE (GLQuake, the 12-04 timedemo step; a person closing GLQuake's window gets the same box).
  - **The game's own mode set before its quit box (WON Half-Life).** `quit prompt` (F10, the stock bind in every WON mod's config.cfg) makes HL set 800x600x16 then 640x480x16 for its Win32 "Are you sure you want to quit?" box while Glide still owns the board. Answering OK closes down the lost branch, and the FIFO is left on. HL sets the same two modes at EVERY exit; through the console's `quit` it sets them after `HWCRLSEXCLUSIVE`, and the close is clean (TFC, 12-04, g01_e0 section 2b).
- **An IDLE orphaned FIFO survives a mode set.**
  - On such a FIFO (status 0x1f, idle), a fullscreen d3dprobe with its own mode set passed 9 of 40 checks. After `vcrctl reset-engine`, it passed 40 of 40.
  - 11-12's `modeseq` recovery worked only because that FIFO was BUSY (0xa1f), and `voodoo_program` resets a busy engine. Today's was idle (0x1f), so the mode set left it alone.
- **G03 is real on silicon: after a CLEAN close (FIFO off), D3D is still broken.**
  - Windowed d3dprobe (42 checks): after Quake II and after SoF2 only 10 passed. Every primitive drew in the wrong colour: flat and gouraud triangles came back a constant 7f7f7f grey, textured ones black, blends left the background untouched. That fits a colour/alpha combine left in an extended-combine setting the HAL never rewrites, G03 design item 1. This is inferred: combineMode is write-only, so a register dump can neither convict nor acquit it. After CS 1.6, 26 passed and only the textured checks failed.
  - A fullscreen probe, with its own mode set, still read the CS residue (24 of 40 passed). `vcrctl reset-engine` then cured it: 40 of 40 fullscreen, 42 of 42 windowed.
  - After GLQuake and after SoF the residue had a third shape: flat and gouraud 080603, textured 000000 (10/32 windowed). `vcrctl reset-engine` cured both (42/0).
  - After WON TFC (a clean console-quit close, FIFO off) a fourth: no triangle reached the frame buffer at all. Every failing pixel read its own subtest's clear colour - 000000 under the flat, gouraud, textured, modulate, bigtex and two-TMU quads, 0000ff under the blend, ztest, present and fog quads - while every clear check passed, so the fast fills still worked (10/42 windowed). `vcrctl reset-engine` cured it (42/0).
  - So on today's build, Direct3D after every OpenGL title measured so far is broken until an engine reset: G01 when the FIFO is left on, G03 when it is not. G01's guard resets only when the FIFO is on, so it does not cover G03.
- **A process can leave the process list before it leaves the board.** RtCW's `WolfMP.exe` released its 14 Glide views in its own context 6.6 s after PROCLIST stopped listing it. A guard must judge ownership from the miniport's mapping table.
- **ioquake3's SDL opens the board at 320x200x16 for its 10x10 WGL probe window.** That makes three CRT mode sets per launch, two of them 46 ms apart. An ICD change could serve the probe without opening the board (not made).

### 2026-11-12 - vcr-kmd D3D on `.124`: a killed Glide client's command FIFO eats every D3D triangle; the D3D8 runtime promises X8R8G8B8 + D16

Clean-room lane (retro-agent `voodoo-cleanroom/vcr-kmd`). Evidence: `vcr-kmd/evidence/d3dplan_1112/onbox/`; plan: `vcr-kmd/docs/d3d-plan.md`.

- **A Glide/OpenGL session that ends through Glide's lost-context close (killed, `taskkill /im`, alt-tab away) leaves
  `cmdFifo0` ENABLED.** Afterwards D3D clears work and **every triangle silently vanishes** (d3dprobe 9/40, 7/42).
  A windowed D3D run then times out the 2D idle wait, acceleration goes off, and the HAL disappears until the
  next mode set. `vcrctl reg 0x80024` shows `baseSize` 0x1fe with readPtr stuck and status 0xa1f
  (CMD0_BUSY). A paced `vcrctl modeseq` (the mode-set engine reset) recovers it: 40/40, 42/42. **Before trusting any D3D
  result on `.124`, check that cmdFifo0 is off.**
- **The D3D8 runtime reports X8R8G8B8 + D16 as a matching pair** (`CheckDepthStencilMatch` = OK). Our
  ContextCreate refuses it, so CreateDevice fails with 8876086c and costs two CRT mode switches 156 ms apart.
  3dfx's HAL never refused a size mismatch: it allocated the Z at the target's depth.
- First in-game D3D frames on vcr-kmd: UT2003 flyby 9.41 fps at 640x480x16, 116.7 of 123 ms in DrawPrimitive.
  The confetti mip noise traces to per-level mip placement: XP creates one surface per level, and we
  place each one separately.

### 2026-11-08 - vcr-kmd D3D on `.124`: DirectDraw places textures on 4-byte boundaries, and the HAL had no half-pixel offset

Two bugs in OUR Direct3D HAL (`voodoo-cleanroom/vcr-kmd/display/`, the
clean-room lane), both found chasing UT2003's menu text, which was coloured
noise while UT2004's was fine:

- **Texture placement.** DirectDraw's LINEAR heap places a surface on a
  4-byte boundary. `vmiData.dwTextureAlign = 16` is not applied there, and
  the GetHeapAlignment GUID was never answered. `texBaseAddr` keeps bits
  25:4, so a texture at `...4` is sampled 4 bytes early, which shifts every
  DXT block. UT2003's single-level DXT5 font pages were at 0x91d6b4 and
  0x93d6b4. Mip chains were always fine because the HAL allocates those
  itself (`HeapVidMemAllocAligned`, 16). **Every single-level texture now
  goes through that allocator.** d3dprobe never caught it: its textures
  happened to land aligned. A render-correct d3dprobe does not prove a game's
  placement - **log the placement from the game** (`log_combo`, event 513
  what 21-23).
- **No half-pixel centre.** D3D's pixel centre is the integer coordinate,
  and the Voodoo samples at +0.5. `xy_bias` was 0, so a 1:1 texture sampled
  texel (x+1, y+1) everywhere (`d3dprobe rgb565_decode1` 1024/1024 wrong).
  3dfx's H5 HAL adds 0.5 by default (`D3RSTATE.C` `pixelOffset`,
  PIXELCENTER=1). Fixed.

**Solid-colour test textures hide decode and placement bugs.** The `cells`
tests pass with any error inside a block. The `*_decode` tests compare every
texel of varied blocks against a reference decoder, and `*_decode1` /
`dxt5_big_*` draw them one texel per pixel. Also: `D3DTA_ALPHAREPLICATE` is
ignored by the HAL (a gap).
- **A DX6 title picks its Z at the DESKTOP depth.** Rainbow Six enumerated
  Z formats at the 32 bpp desktop (with `Diag\D3D32`: D24X8/D24S8), took
  the deepest, then switched to 640x480x16. ContextCreate refused "16 bpp
  target with a 32-bit Z", and the game showed "RAINBOW SIX ERROR". The
  VSA-100 has no 16/32 mode, but a 32-bit Z surface's rows hold the 16-bit
  aux buffer, so that pair now draws as 16/16 (be58b7d). D3D8 refuses the
  same pair itself (8876086a), so only DX6/7 titles reach it.

Commits 76d36e7, 481acfd, be58b7d; plan: `retro-agent/docs/v56k-benchmark-plan.md`.

### 2026-10-15 - GLQuake "freezes" when its video menu changes the mode on `.124`: DirectDraw drops exclusive, the board is RESET TO VGA and SLI turned off, and nothing tells the live Glide context (clean-room lane)

Reported from the box itself over retro chat: "quake freezes when changing
resolution through the ingame menu". `.124` = V5 6000 on the all-ours stack
(vcr-kmd + our h5 Glide + MesaFX ICD as the system ICD, `OpenGLdrivers\3dfx\DLL
= retroicd.dll`). **The box does NOT lock up** - the agent answered throughout
and the ring kept recording. What dies is the picture.

The flight recorder (`vcrctl log`, uptime ms) is unambiguous:

| ms | what |
|---|---|
| 31486329 | GDI mode set **1280x960x32@60** - GLQuake's own `ChangeDisplaySettings`. `VID_SetFullDIBMode` sets `dmFields = DM_BITSPERPEL|DM_PELSWIDTH|DM_PELSHEIGHT` only, so the refresh is the driver default, not the panel's 85 |
| 31487813 | `DirectDraw exclusive 1`, then mode **1280x960x32@85** - our Glide taking the board (`grSstWinOpen` -> DDraw `SetCooperativeLevel(EXCLUSIVE|FULLSCREEN)` + `SetDisplayMode`) |
| 31487969 | **`HWCSETEXCLUSIVE` pid 380 (GLQUAKE.EXE)** - the chip is Glide's |
| 31488625 | `SLI/AA on: 4 chips`, clock 37.1 MHz - rendering |
| **31584063** | **`SLI/AA off: display reset`** - i.e. `DrvAssertMode(FALSE)` -> `IOCTL_VIDEO_RESET_DEVICE` -> `VcrSliOff` + `VcrHwResetToVga`. **No `HWCRLSEXCLUSIVE` anywhere**: Glide never released |
| 31584094 | `DrvAssertMode` / `DrvEnablePDEV mode 159` = 1280x1024x32@85, the registry desktop mode; old PDEV disabled; `DirectDraw exclusive 0` |
| 31621360 | 37 s later another 1280x960@60, then the process exits cleanly (`retrogl.log`: `wglDeleteContext` ... `PROCESS_DETACH: process exit`) |

**Root cause, three faults stacked:**

1. **GLQuake's mode change destroys its window and creates a new one**
   (`gl_vidnt.c` `VID_SetWindowedMode`/`VID_SetFullDIBMode` both `CreateWindowEx`),
   and **never touches the GL context** - no `wglDeleteContext`, no
   `wglCreateContext`, `maindc` still the dead window's DC. The engine's own
   video menu says "Video modes must be set from the command line" for exactly
   this reason.
2. **That drops the DirectDraw exclusive mode our Glide holds.** The runtime
   restores the desktop mode, GDI re-asserts the PDEV, and the miniport resets
   the board to VGA and turns 4-chip SLI/AA off - **under a live Glide command
   stream**, which is the one thing the driver's own comments say it must not do.
3. **Nobody tells the ICD.** `fxwgl.c`'s `__wglMonitor` has `case WM_DISPLAYCHANGE:
   case WM_SIZE: break;` - a no-op - so the Glide context is never rebuilt and
   the game renders for ever into a board that has been reprogrammed out from
   under it. Frozen picture, game still running (it still takes the keyboard, so
   ESC -> quit works blind).

**A fourth, smaller fault found on the way:** `pd->exclusive_pid` lives in the
**PDEV**, and a mode change makes a NEW PDEV - so `DrvAssertMode(TRUE)`'s
"exclusive owner %u never released - cleared on re-assert" warning **did not
fire**, and the one log line that would have named this did not exist. Ownership
has to sit at device scope (the miniport extension) to survive a PDEV swap.

**Workaround today:** set the resolution in `Play Quake.bat` / FLEETRES, never in
the menu (GAMERES already owns this per box). Recovery needs no reboot:
`taskkill /f /im glquake.exe` through the agent, or ESC-quit blind.

**Fixes, in order of value:** (a) the ICD must act on `WM_DISPLAYCHANGE` / a dead
`hWND` - rebuild the Glide context at the new size, or fail loudly, never keep
drawing; (b) a kernel -> user "your board was reset" signal the ICD checks at
`SwapBuffers`, which also covers alt-tab, the screensaver and any other app's
mode set; (c) device-scope exclusive ownership so the stale-owner warning fires
and `RESET_DEVICE` under a live owner is at least visible; (d) a regression test
that opens a fullscreen Glide context, changes the display mode from outside it,
and asserts the stack rebuilds or errors instead of wedging.

Fleetbook: `glquake-video-menu-freezes-a-glide-box`.

---

### 2026-10-15 - `.197`'s new GeForce GTX 1650 CANNOT be driven: 32-bit Windows 7, and R390 was NVIDIA's last 32-bit branch (fleet, not 3dfx)
- **What the box shows:** `.197` (ADMIN-PC, Dell OptiPlex 790, Windows 7 Professional **32-bit**, 6.1.7600, no SP1) came up at **800x600 on the Microsoft Standard VGA Graphics Adapter**. The card is `PCI\VEN_10DE&DEV_1F82` = **TU117, GeForce GTX 1650** (Turing, 2019). The fleetbook has that box at 1920x1080 with EDID on 2026-10-09, so the card was swapped in since.
- **Nothing on the box reports a fault.** `wmic Win32_VideoController` answers `Status=OK`, `ConfigManagerErrorCode=0`, and `PCISCAN` returns `pci_display_devices: []`. The only symptom is the resolution - this project's usual "reported success and was believed" shape.
- **The blocker is absolute, so do not go looking for an INF.** NVIDIA **Release 390** (390.xx/391.xx, Jan 2018) is the last branch that ships 32-bit Windows drivers, and it predates Turing by a year. The 32-bit binaries for TU117 were never built, so there is no official, OEM or modded 32-bit driver naming `DEV_1F82`. (Win7 **x64** would also need SP1 before an R418+ driver installs.)
- **Leftover from the previous card:** `oem2.inf` still registers an **AMD Radeon HD 5450** (`1002:68F9`, 15.200.1062.1004) at Display instance `0001`. That card is not present, but its driver being installed means refitting it needs no work.
- **The onboard Intel HD 2000 is not a route** while a discrete card is fitted - the OptiPlex BIOS disables the IGP.
- Fleetbook: `a-turing-nvidia-card-cannot-be-driven-on-32-bit-windows-r390`.

---

### 2026-10-04 (20:10) - capturing the frame without the display lock: `vcrctl fbshot --probe`; Max Payne froze during the test (clean-room lane, tool only)
- **The hang:** every `ExtEscape` runs `DrvEscape` under win32k's display lock. Under Max Payne's Direct3D menu the default `fbshot` printed nothing in 25 s.
  - Its thread waits in the kernel, so killing it does not end it: the process cannot exit until the wait does.
  - A timeout in the tool cannot fix this. Only a path that never takes the lock can.
- **The fix needed no kernel code.** The existing `vcrprobe.sys` (demand-start, read-only) already reads physical memory and PCI config, so `--probe` takes everything from it and calls no GDI, not even `GetDC`:
  - the board comes from the HAL;
  - memory per chip comes from vcr-kmd's own `HardwareInformation.MemorySize` (via `DEVICEMAP\VIDEO`);
  - registers and memBase1 come through 4 KB dword reads.
- **Results on .124:**
  - On a still desktop it is pixel-identical to the default path (0 of 1,310,720).
  - The Quake II 4-chip overlay gives the same plan: aperture, `sli_shift` 2, READ_EN.
  - Under Max Payne it finished. The AA gate is unchanged: a VSA-100 counts as multi-chip, so the master's SLI/AA registers are always read.
- **Trap - read the CPU before blaming a lock.** While Max Payne ran, everything at normal priority crawled:
  - the probe took ~120 s, against 1.4 s on the desktop;
  - `wmic` timed out at 40 s;
  - `taskkill` (WM_CLOSE) never returned.

  The same probe at `start /high` took 38 s, and `taskkill /f` at high priority returned at once. "Slow" and "stuck" look the same from an EXEC timeout.
- **Max Payne stopped responding during the session.** The user saw it frozen with Num Lock alive. Two probe frames minutes apart were pixel-identical. A forced close restored 1280x1024@85.
  - The cause is not established.
  - The leading suspect is the default path's queued wait for the display lock behind a CPU-bound game: a priority inversion.
  - Other candidates: the probe's ~1.2 million uncached video-memory reads, or the game itself (SafeDisc 2.51 under DAEMON Tools).
  - Until a run with no capture separates these, keep both paths away from Direct3D titles in unattended sweeps. GDI `SCREENSHOT` photographs Max Payne fine.
  - Evidence: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/gametune_1001/fbshot_probe/`.

### 2026-10-03 (10:15) - a fullscreen-only Voodoo ICD cannot render into a WS_CHILD window: Serious Sam TFE stopped running on .124 (clean-room lane)
- **Symptom:** The First Encounter exited ~20 s into every launch, silently. `C:\retrogl.log` showed `grSstWinOpenExt` returning 0 with "GLIDE non-fatal ERROR" and no message. It passed the 10-01 sweep.
- **Cause, measured with an instrumented debug h5 Glide** (game-local, `GDBG_LEVEL=80`; it printed the HRESULT and the window): `SetCooperativeLevel(DDSCL_EXCLUSIVE|DDSCL_FULLSCREEN)` returned `0x80070057` (DDERR_INVALIDPARAMS). The window was a child, style `0x56000000`, its parent the game window. DirectDraw exclusive mode needs a top-level window, and Glide takes the screen that way on NT.
- **Why a child:** Serious Engine's canvas is a WS_POPUP when `ogl_bExclusive` is 1 and a WS_CHILD when it is 0 (`ViewPort.cpp` `OpenCanvas`). TFE v1.00's auto-adjust set 0. Its `GLSettings.lst` matches a 3dfx card by a `"3Dfx*"` VENDOR, and our MesaFX ICD says "Brian Paul". TFE took `Default.ini`, which includes `Initial.ini`, which sets `ogl_bExclusive = 0`, and saved it at exit. Every later start then failed.
- **Ruled out:** ICD 0.1.80, 0.1.82 and 0.1.83 fail alike. Glide, kernel and display driver are byte-identical to 10-01, and the board was fine (TSE opened it at the same moment).
- **Fix (library, all boxes):** where the 3dfx card drives the screen, the launchers write `ogl_bExclusive=1` before the canvas exists. TFE's list gains "Brian Paul" + Voodoo entries whose scripts include the card's own TFE profile and set 1, so TFE now uses its Voodoo5 profile. Evidence: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/gametune_1001/serioussam_preset/`.
- **The general point for the ICD:** any game that renders into a child window fails on our stack the same way. 3dfx's own ICD presumably handed Glide the top-level window. That would be a candidate ICD change, using the root window for Glide's exclusive mode.
- Side findings: TFE refused its auto-demos because the staged tree's demo files are older than its levels (re-dated). TSE's Engine.dll calls its refresh variable `gap_iRefreshRate`, not `gfx_iRefreshRate`, so the library's line never applied on TSE.

### 2026-10-02 (23:40) - tuning every OpenGL/Glide game on the V5 6000 (.124): what the games themselves decide (clean-room lane)

- **Descent 3 1.4's OpenGL renderer is 16-bit, whatever `RS_bitdepth` says** (`legacy/renderer/opengl.cpp`: `dmBitsPerPel = 16`, the `bit_depth` line commented out; our ICD logged `colDepth=16` with 32 set). **It caps itself at 60 fps** (`Min_allowed_frametime` 16 ms) - under vsync at 85 Hz that judders; `-framecap <refresh>` fixes it (game's own `-timetest Secret2.dem` -> `fps.txt`: 60.2 -> 63.9; 79.0 vsync off).
- **Descent 3's pilot file holds the WHOLE control mapping AND the game window size**; SM_GAME clamps that window to the display, so a pilot saved at 1280x960 draws a 1280x960 box on a bigger screen. Only a level start through a JOIN (`-pilot SDF -directip +connect <srv>`) shows it - the `-timetest` demo fills the screen whatever the pilot says. `Default_pilot` only PRE-SELECTS in the PILOTS menu; `-pilot` skips it. `PredefDetailSetting` 0-3 is applied OVER the per-option values at every start (4 = custom keeps them) - never stage it.
- **UE1 on the V5 6000: GlideDrv beats our ICD's OpenGLDrv** (UT 436 UTbench 63.4 vs 57.0, OpenGL CPU-bound at every size/depth). GlideDrv's `RefreshRate` takes 60/70/72/75/80/85/90/100/120 Hz; the staged 60Hz flickered and capped vsync. **An outside WM_CLOSE crashes UE1 on Glide** ("Assertion failed: RenDev", `UWindowsViewport::EndFullscreen <- WM_KILLFOCUS`); the game's own `exit` is clean.
- **Hexen II's mode list is the DRIVER's**: `glh2.exe` refused 1280x960 on .240's ATI driver and opens it on the V5 6000 (our vcr-kmd).
- **A variable set in the registry reaches nothing already running** - Explorer needs `WM_SETTINGCHANGE("Environment")` (`retro-agent scripts/fleet/win9x/envbcast`), and the agent's own children never get it. Read a live process's environment from its PEB (`envof`) rather than guess.
- **`vcrctl fbshot` photographs a fullscreen Glide frame; GDI does not** (it reads the desktop surface in the board's tile layout - stripes). Evidence: `retro-agent voodoo-cleanroom/vcr-kmd/evidence/gametune_1001/`.

---

### 2026-10-01 (11:40) - bots on the dedicated game servers: six traps (game servers, not a driver lane)

- **Yamagi Quake 2 loads `game.so` from beside its own BINARY before `-datadir`.** A 3zb2 game.so in `~/q2-server/baseq2/` was ignored (serverinfo kept the packaged `gamedate Sep 17 2025`); the unit now runs a copy of `/usr/lib/yamagi-quake2/quake2` from `~/q2-server` (systemd drop-in). Re-run `install-3zb2.sh` after an apt upgrade.
- **A semicolon in a COMMENT runs the rest of the line** in Quake 2 (`Unknown command "it"`) and mvdsv (`possibly tried to use security hole`) cfgs: the command buffer splits at `;` before it strips `//`.
- **UT2004 ignores `MinPlayers` in `UT2004.ini`** (the native rules query said 0 with 6 in the ini); `?MinPlayers=3?Difficulty=4` on the URL works. And its GameSpy `numplayers` is padded up to MinPlayers - 3 on an empty server, which the wall read as three humans. `\game_property\NumPlayers\` / `NumBots` are the truth on every Unreal engine (Unreal 226 answers NumPlayers blank).
- **UT99's bot skill lives in `User.ini`** (`ChallengeBotInfo` is config(User)); the `Difficulty=` under that section in UnrealTournament.ini does nothing. Verify with the query's `botskill`.
- **mvdsv rcon is SHA1-crypted by default** (`sv_crypt_rcon 1`): `HEX(SHA1("rcon " + pw + ts + " " + args...))` UPPERCASE + ts (16 hex chars, little-endian `time_t`) in the password slot; a plain `rcon <pw> <cmd>` answers `Bad rcon_password.` - the skill's one-liner never worked on it.
- **The Specialists 3.0 cannot have bots on a dedicated server**: the Linux `ts_i386.so`'s `cmd_addbot` is 13 instructions that print `Bots only in listen servers.` Also no bots possible: RTCW MP (`BotLoadMap: bot library used before being setup`), SoF2 (empty `botfiles/`, no `.aas`), Deus Ex (`No support done for this one` in its own DeusExMPGame source). Full table: retro-agent `docs/staged-title-server-matrix.md` and the `game-servers` skill.

### 2026-10-01 (11:00) - V5 6000 AA: the "garbled start-up screens" were the diagnostic SliPersistAll, not AA (clean-room lane)

- **Symptom:** under AA, every game's start-up was garbled until 3D rendering began (Quake II's 3dfx splash and id cinematic; UT99's splash + log console "duplicated over the screen", "a grid of many small copies"); gameplay and later menus were fine.
- **Cause:** `Services\vcrmp\Diag\SliPersistAll` = 1, set by hand for the supervised AA runs, flushes every SLI/AA step to the registry, so an AA enable took **~9.6 s instead of ~0.2 s**. Glide programs the master's video unit for its own 16-bit tiled buffers *before* it sends SLI_AA_REQUEST, so for those seconds the monitor shows the Windows desktop (the game's splash and log windows) through a half-programmed four-chip video path. Quake II opens two contexts and paid it twice.
- **How it was found:** `vcrctl snapshot` (every IO register of every chip) at the menu vs in the demo was identical and right (same scanout buffer on all four chips, genlocked). A sweep every ~0.4 s from launch then showed the escape blocked for the whole enable, and with `SliPersistAll` = 0 the enable fits inside one 0.2 s gap. User: "it started without the garbled and directly into the game". At 8x, UT99, Quake II and Quake III menus and gameplay were right.
- **Keep `SliPersistAll` = 0** (the deployed default, pinned by `test_vcr_kmd_integration.py`) except when hunting a wedge, and expect garbage during every enable while it is 1. Evidence: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/glidelab/aa_garble_0930/README.md`.
- **Side findings:** UT436 holds its `-log` file open exclusively (`DOWNLOAD` -> `Cannot open file: error 32`), so a runner cannot read the timedemo summary until UT exits; UT's F10 `Exit` bind was ignored twice after the demo ended while the console `exit` worked. h5 `grTBufferWriteMaskExt` tests `!gc->sliCount` but non-SLI AA runs with `sliCount` = 1, so 8x takes the "1 sample per chip, SLI" mapping - harmless today (its "primary only" case leaves the secondary on), latent.

### 2026-10-01 (19:30) - Descent's DOS/4GW 1.97 GPFs with 128 MB: the P1's "it connected and then rebooted"

- **The P1 (.243, 128 MB) hard-reset the moment Descent started in real DOS** - after DALI connected (logs: IPX PRESENT, 504 KB conventional free, DALI 86 KB). The build VM given the same 128 MB showed why: `DOS/4GW Professional error (2001): exception 0Dh (general protection fault)` from the bound DOS/4GW 1.97. At 64 MB (the VM's usual size) it never appears - which is how the morning's VM proof passed. `set DOS16M=:32M` before the game fixes it (VM at 128 MB: pilot screen, clean quit). Now in the generated RDLAN.BAT for both Descents.
- **The earlier "DALI never connected" was the box's CMOS state, not DALI**: with the clock-invalid flag clear and the skip-F1 bit set, a diagnostic run connected first try (ARP for the host in 0.1 s) and warm-rebooted back to Windows unattended.
- **mTCP programs trace to a file with `set DEBUGGING=0x7F` + `set LOGFILE=...`** (DALI and DHCP both honour it) - the way to see ARP/UDP in real DOS on a box nobody can screenshot.

### 2026-10-01 (10:40) - .243 to 800x600x16: three side effects of one display change

- **On a box with no EDID, a resolution change is a NEW GATE PROFILE.** The profile hash includes the panel size, and with no EDID the agent takes the panel from the persisted desktop mode. .243 at 800x600 became `b9a3b8c66827032c`, found no published verdicts, fell back to the local rules (which cannot see an operator override) and began copying 18 GB - RedneckRampage, which the user ejected, first. Fix: `<new> @follows <old>` in `scripts/gamegate/overrides.txt`, publish before the next sync.
- **The host gate measured the disk floor on C:** while GAMESYNC writes to `GamesDir` (.243: E:, 64 GB; C: 433 MB), so the published file refused Die by the Sword and WC Prophecy. The fetch now reads `GamesDir`; cached rule verdicts need `--refresh` (free space is not in the cache key).
- **Win98's 75x75 icon grid holds ~70 icons at 800x600**; .243 has 96. `scripts/fleet/win9x/iconspc9x 60 62` (13 x 9 = 117), persisted, verified on the box.
- **The morning's .243 outage was the WARM REBOOT, not DALI**: the real-DOS batch's logs show packet driver up, DHCP lease (.247), DALI not connected ("IPX NOT DETECTED"), then WBOOT - after which the box never came back until power-cycled. Windows IPX on .243 is now active (802.2).

### 2026-10-01 (07:00) - agent 1.97.1: an unreadable gate file no longer reads as "not published", a run with failed titles no longer sweeps; new Voodoo 2 titles; what blocks the rest

- **GAMESYNC fell back to the LOCAL gate rules whenever `_gamegate\<hash>.txt` could not be READ** (SMB error 53 read as "not published"). The local rules cannot see the operator's overrides, so the W98BUILD VM planned 18,104 MB - every title its (.243-twin) profile had ejected; GAMESYNC never deletes, so on `.243` that would have been permanent. 1.97.1: only file/path-not-found is "absent"; anything else retries 5x and the run refuses, copying nothing (`agent/shared/verdictread.h`; verified on XPBUILD with `library=` pointed at a dead host).
- **A title that "finished with errors" never re-asserts its shortcuts, and the end-of-run sweep took them**: 66 installed games' icons moved to `C:\retro-desktop-backup` after an SMB outage. 1.97.1 does not sweep after a run with any failed title - verified: `desktop NOT swept: 55 title(s) finished with errors`.
- **86Box SLiRP SMB collapses under sustained copying** (error 55 then 53 on everything, after ~5 min) and stays broken until the VM is power-cycled; bulk-load a VM with `mcopy` against the stopped image instead of GAMESYNC.
- **New Win98/Voodoo 2 titles, verified in the W98BUILD VMs**: Die by the Sword (the disc's `die\` folder IS the game; windie.exe builds data paths as `SrcPath + "\data\"`, so a RELATIVE `SrcPath="."` works from the launcher's folder - no CD; HKCU `RL_DLL_NAME=RL3DFX.DLL` suppresses the 3D-hardware dialog), WC Prophecy + Secret Ops (GOG build via innoextract, nGlide removed, disc-free via the local `WCPDISC*.IFF`), Quake mission packs, Unreal Gold / Carmageddon 2 Voodoo launchers, Descent II's no-CD DOS build in a DOS box.
- **Starsiege single-player needs its CD on every box**: `Starsiege.exe` reads `HKLM\Software\Dynamix\Starsiege\InstallType` ("OEM") and then scans CD-ROM drives (GetDriveType 5) for the disc's volume label from its string table; without it TRAINING/CAMPAIGN say "Please insert the Starsiege CD". It starts, auto-configures (Glide for its shell on a Voodoo) and its MULTIPLAYER needs no CD - not staged (needs the disc-mounter decision, like POD/Motorhead/NFS).
- **Turok (1997) on the share is a warez compilation (Gig-3DFX-01)** - not staged without the user's say.
- **86Box input**: the agent's `UICLICK` does not reach DirectInput/DirectDraw-cursor menus (Starsiege shell), but 86Box-level keys (vmkey, Tab/Enter) do, and while 86Box holds the mouse it turns ABSOLUTE X pointer positions into deltas (`XTestFakeMotionEvent` hops from its warp centre move the guest cursor; relative XTEST motion does nothing).
- **`.243` went dark during a real-DOS DALI network test** (3C509 + DHCP + `DALI .123 213`, then a warm reboot): the DOSBox host on `.123` never saw a connection, so it stopped before or during DALI - the Windows shutdown, POST, or the packet driver/DHCP step. Needs a person at the screen; the rundos hook deletes the batch before running it, so a power cycle does not repeat it.

### 2026-10-01 (03:50) - IPX on every box via the agent (1.97.0); a Win98 box joins DOSBox IPX games from REAL DOS through DALI; Descent LAN proven three ways; .243's 2D card has 1 MB

- **The agent installs IPX/SPX itself (retro-agent 1.97.0, `IPXSETUP`).** XP: INetCfg `MS_NWIPX`, live with NO reboot (verified XPBUILD, .123, .124). **XP keeps a protocol's `ComponentId` under `Control\Network\{4D36E975-...}\{GUID}` - `Control\Class\{4D36E975-...}` has NO instance subkeys there**, so the first build called a live install absent. Win98 SE: a registry template + `NWLINK.VXD`/`WSIPX.VXD` + Microsoft's own queued `WSCInstallProvider` (run by `netdi.dll,FirstBootCall` at the next boot) + the NIC binding LAST - matched to a golden Network-applet install with 0 differences and, on a restored pre-IPX image, produced a `Protocol_Catalog9` IDENTICAL to the applet's and **IPX PRESENT in a DOS box** (`IPXCHK.COM`, INT 2Fh AX=7A00h). Win7: none (NWLink left in Vista). **The applet registers the Winsock 2 providers IMMEDIATELY** (catalog at 9 entries before the restart; RunOnce empty) - only the agent route queues them.
- **Real IPX frames and DOSBox's IPX never meet** (DOSBox's IPX is a tunnel over UDP 213). **DALI** (fragglet, GPL-3) joins a DOSBox IPX server from REAL DOS: the Win98 build VM, in real DOS through the rundos route, listed `.123`'s DOSBox Descent game and both flew one match, by hand and through the generated launcher (`scripts/dosgames/stage_dali_lan.py`, D1LAN/D2LAN). Traps: in 86Box `NE2000 0x61 10 0x300` LOADED with no card there and DHCP then failed on every packet (measured cards go before ISA guesses); **DOS line input (INT 21h AH=0Ah) echoes to STDOUT**, so `ASKIP > HOSTIP.BAT` captured the keystrokes; a Crynwr packet driver cannot unload - WBOOT after the game; the VM's GamesDir is `C:\Games`, so a real-DOS copy to `C:\GAMES\<title>` is a self-copy.
- **Descent LAN proven** (screenshots of both): D1 Rebirth UDP/IP `.123` XP + `.197` Win7 (per-box pilot from `%COMPUTERNAME%`), D2 DOSBox IPX (new no-CD lane) `.123` + `.197`, D1 via DALI. **Too-fast Descent** = the engine clamps frame time at 1/150 s; DOSBox `cycles=max limit 90000` (~P166) caps it per machine automatically.
- **Win7 photographs**: GDI returns black for fullscreen GL/DOSBox on `.197`; Rebirth's own PRINTSCREEN (TGA in `screenshots\`) works; DOSBox's Ctrl+F5 and Descent's PrintScreen did NOT (synthetic keys) - ALT+ENTER to a window, capture, back to fullscreen.
- **`.243`'s Cirrus GD5436 has 1 MB** (`INFO\VideoMemory` 1048576): 1024x768x16 needs 1.5 MB, so it is 1024x768x8 or 800x600x16 until the card gets more memory. DOS Quake there has only modes 0-10 (Cirrus BIOS is VBE 1.2; Quake's VESA needs 2.0) and stops at MSCDEX / joystick prompts without `-nocdaudio -nojoy`.
- **Agent build trap:** `agent/Makefile` had no header dependencies - a grown struct in a header rebuilt one object and IPXSETUP threw "exception in handler" until `make clean`; `-MMD -MP` now.
- **QBINDS (1.97.0)**: the staged Quake II `unbindall` lost 1-0/`[ ]`/ENTER at every launch; the agent now owns `<gamedir>\FLEETKEY.CFG` (WASD), exec'd by the staged autoexec. Verified in game on `.123`: w=+forward, 1=use Blaster, f=invuse.

### 2026-09-30 (21:00) - Flight Simulator 5.0 dies on EVERY Pentium; staged as 5.0a. The real-DOS route proven on .243 itself. Two services undo each other on .243

- **FS 5.0 "Fatal Error 039/+00901" after its splash is a Pentium bug, not the VM** (Microsoft KB Q107983: VGA 320x400 mode, fixed in 5.0a). It hit the Win98 build VM's P166 in a DOS box AND in real DOS, with or without EMS or sound. **A/B on the host in a minute: DOSBox `cputype=pentium_slow` reproduces it, the default (486) CPUID flies.** A DOS title that fails only on the VM is worth that A/B before blaming 86Box.
- **The fix is Microsoft's own 5.0a update (archive.org `FS500A`, now in `_patches/Flight-MSFS50`), applied by its own INSTALL.EXE in DOSBox.** It deletes 125 files (FS5.EXE among them - FS5.COM is the new loader), byte-patches 77, runs `TEXTURE\RUNWAY.EXE`, leaves an answer file `Y`, and REPLACES FS5.INI with its default, whose `SOUND_BOARD=008` is the **Pro Audio Spectrum** ("Pro Audio Spectrum was not found"); 004 = Sound Blaster/SB Pro. The 5.0a INI also names `PILOTS\LOGBOOK.LOG`, which the 5.0 tree never had: without it every start opens "Automatic logging ... the logbook file was unusable". Verified: the Meigs cockpit in the VM through the desktop shortcut; engine sound captured in DOSBox.
- **Headless DOSBox tooling that worked (no xdotool, no python-xlib, no ImageMagick):** Xvfb on a private display; `strace -f -e trace=openat` lists the DOS program's file opens in order (that is how the failure was pinned between the splash `ICONS\SPLASH2.PIX` and the sim modules); `xwd -root` + a 20-line XWD decoder for screenshots (Pillow cannot read XWD); keys through XTEST via ctypes on `libXtst.so.6` (park the pointer on the window first - no WM means focus follows the pointer); `Ctrl+F6` wave capture + RMS per second proves sound plays.
- **A regex edit of a DOS INI ate the CR.** `re.sub(r'key=.*', ...)`: Python's `.` matches `\r`, so three lines lost theirs and FS5 read `g2d=vgb.gra` and the next line as ONE value - "Disk error, VGB.GRA G3D=FSOG3D.FSO", the shortcut closing at once with nothing on screen. Use `[^\r\n]*`, and assert the CRLF count is unchanged.
- **The real-DOS route works on `.243` itself (P166, 1997 Compaq BIOS):** one forced restart ran the armed NEXT.BAT (606 KB conventional free); through the EMS entry EMM386 gave 32 MB EMS, a 68 KB UMB and 609 KB free, and the hook put CONFIG.SYS back byte for byte. **Real DOS on `.243` has NO MOUSE:** its mouse is USB and the BIOS has no USB legacy support (CuteMouse: "device not found"). A PS/2 mouse in the Deskpro's mouse port would give the real-DOS titles one.
- **...and without a mouse most real-DOS titles stall at their first menu on `.243`.** Longbow's README lists a '100% Microsoft Compatible Mouse Driver' as a requirement and every screen is point-and-click (in the VM, Return only toggles the hotspot under the pointer: Select Pilot -> the lockers -> Exit -> back); Jane's ATF says it 'requires a Microsoft mouse'; USNF's menus assume one; Tornado and Falcon 3.0 document mouse drivers. Pacific Strike, Privateer and Righteous Fire play from keyboard/joystick. Remedy is physical: a PS/2 (or serial) mouse in the Deskpro, or the receiver on a USB->PS/2 adapter if it speaks PS/2 - CuteMouse is already loaded at boot.
- **OPEN - GAMESYNC and the favourites agent undo each other on `.243`:** `UnrealTournament436\System\UnrealTournament.ini` - retro-gameindex writes the server list into it, the next GAMESYNC copies the library's file back (`2 file(s) written` on two consecutive quiet syncs, icons re-arranged each time), gameindex writes it again. The GAMERES ledger (agent 1.93.2) covers only GAMERES's own edits. The "settled box reports 0 written" claim was measured inside a window with no gameindex pass in it.
- **Agent 1.96.1 on `.243`: "DOS shortcuts: 63 set to open full screen, 0 left as they were" on EVERY sync - expected:** Win98's shell rebuilds a `.pif` from scratch whenever its shortcut is saved, and GAMESYNC re-saves every shortcut each pass, so the bit is set again each time. It is right after every sync; the count is not churn in the files_written sense.
- **`pkill -x Xvfb` is a host-wide kill here:** it took down the Win98 build VM (86Box exited), restarted the Tribes 2 server (its Xvfb runs under Wine in the container) and left FlareSolverr without a display until `docker restart flaresolverr`. Kill the PID you started.
- **With the host on Wi-Fi (192.168.1.129) the game servers' published address 192.168.1.132 does not exist:** `healthcheck.py` reads 1/28 by default and 27/28 with `RETRO_GAMESERVER_HOST=127.0.0.1` - every server is up, the fleet just cannot reach .132 until the wired NIC is back. (CS:Source was mute before any of this; its watchdog says "needs a human".)

### 2026-09-30 (19:30) - V5 6000 AA: 2x, 4x AND 8x now run clean in-game. The fix is AA LFB READ_EN on the master chip pair. CORRECTS the 15:10 entry's mechanism

- **The measured discriminator.** Every freeze had `cfgAALfbCtrl` READ_EN (bit 28) clear on all four chips. Every clean run had it set on chips 0/1, which is what both 3dfx miniports write: RD_EN for every AA request, cleared only on chips 2/3 of the 4-chip high-sample shapes (NT `SLIAA.C:2443-2449`, `:3409-3419`).
  - Froze: 2x with the default recipe (0x4C000000); 8x with the vendor recipe (0xCE3DC000).
  - Clean: 2x vendor (0xDF8F6000, 5 launches); 4x vendor (0xDF1EE000 / 0xCF1EE000, 2 launches); **8x vendor + READ_EN on chips 0/1** (0xDE3DC000 / 0xCE3DC000, 3 launches).
  - 8x is the controlled pair: base (the real secondary buffer 0x023DC000), depth aperture, /4 and everything else were identical, and only READ_EN on chips 0/1 changed.
  - The user confirmed the picture at 2x, 4x and 8x.
- **Where the fix lives.** Kernel (clean-room lane, vcr-kmd `9fefeec`): READ_EN for every AA shape of a 4-chip board. The vendor recipe is the default (`c5faa87`).
- **WITHDRAWN - the 15:10 entry's mechanism,** "base 0 duplicated every AA LFB write into Glide's command FIFO". Glide's new level-2 trace of AA write locks (retro3dfx-glide `0401004`) shows no LFB write lock in 70 s of Quake II. The per-frame `sliCtrl` lines in the 2x trace sit inside depth clears and state validation, not LFB unlocks. There were no LFB writes for a base to misdirect, and 8x froze with a correct base.
- **What READ_EN does beyond LFB read snooping is undocumented in every source here.** A read handshake between the paired chips that the master waits on forever would fit the random, hard freezes.
- **Lesson:** when a fix changes three register fields at once (base, READ_EN, /4), credit none of them until one is changed alone. The 8x case did that by accident.
- **Also, from the user:** under AA the splash, loading and menu screens are garbled only BEFORE Quake II's first rendered game frame; after it, gameplay and menus look right. So this is a start-up state (suspect the ~9 s `SliPersistAll` AA enable), to be fixed after the multi-game AA tests.

### 2026-09-30 (18:45) - Win98 DOS titles: some cannot run in a DOS box at all; they now restart into real DOS. Every DOS shortcut was windowed. The Win9x spec was lost.

- **"Renders" is not "works".** The Win98 build VM sweep called 55 of 62 shortcuts "renders"; reading the frames found a CD-check prompt (Longbow), a fatal "Unable to lock XMS memory" dialog (MSFS 5.1, French), four text-mode questions in small windows, a wrong game (Blue Angels is Blue Angel 69, a strip board game) and start-up crashes the launcher's CLS had wiped. Run the launcher once WITHOUT its CLS (`scripts/vm/win98/trial.py`) to read the error.
- **Win98 DOS-box extenders page-fault near 2 GB**: EF2000 (FlashTek X-32VM, its own dump `C:\EF2000.$$$`, EDI 7B866000), Retribution RET8 (DOS/4GW 1.92, 227:82A6C3B1), Screamer 2's cracked STARTH.EXE (DOS/4GW 1.97, 82D30ED7). Doom and Duke (DOS/4GW 1.9x) are fine, so it is per program. Retribution's MEMCHECK also sees only 2048K XMS in a DOS box, even with the PIF's XMS set to 16 MB.
- **Real DOS fixes EF2000, Falcon 3.0 and Tornado.** Falcon 3.0 is in APPS.INF ("Program Requires MS-DOS Mode"; Yes REWRITES the shortcut). Tornado needs the boot menu's EMS + upper memory entry and `loadhigh AMP`, or "MEMORY SHORTAGE". Longbow's crack answers the CD check only in real DOS (Windows' CD support answers MSCDEX first). Screamer 2 and Retribution hang in real DOS too.
- **The route: restart with FORCE into a one-shot AUTOEXEC line.** Not an MS-DOS mode PIF: that shutdown has no force, and the agent's console (a DOS VM on Win98) stops it with a dialog. `retro-agent` `stage_win9x_dos.py` real_dos: copy to `C:\GAMES\<dir>` (real DOS sees only C: on .243), write `C:\RUNDOS\NEXT.BAT`, append `rundos v2` to AUTOEXEC.BAT once, `rundll32 shell32,SHExitWindowsEx 6`. The hook deletes a stale RAN.BAT FIRST, so a hung game runs once, not at every boot. EMS titles set CONFIG.SYS's menudefault to [EMS] for that boot (`MENUDEF9.EXE`), and the hook restores CONFIG.SYS first. Verified in the VM through the desktop icon: Falcon 3.0 (the boot menu came up on "2. With EMS" by itself), EF2000.
- **Every Win9x DOS shortcut opened WINDOWED** (the shell writes the .pif from _DEFAULT.PIF). A game that sets a graphics mode went full screen; a launcher starting in text mode sat in a window. Fixed in retro-agent 1.96.1: GAMESYNC sets bit 3 of the PIF's WINDOWS 386 3.0 flags (1ADh in shell PIFs, found by walking the sections). Quake II's `START /w` Glide launcher is unaffected.
- **Answering a DOS game's start-up questions:** MicroProse SU.EXE takes `/NJ /GM` (`/J` = stick, which then calibrates); F-117A's SETUP reads stdin (`ECHO N2| F117.COM`); Frontier reads INT 21h 07h (`ECHO 2|`). The keyboard still drives the game afterwards (INT 16h). `JOYCHK.COM` (24 bytes) reads the game port so a box with a stick answers Y.
- **Shadow Warrior (DOS) hangs on a black screen with a DATA disc in the drive**: CDAudio_Play loops asking for track 2. `SW.EXE -nocd`.
- **86Box traps:** the agent's REBOOT sometimes sticks at "Windows is shutting down" (a power cycle is safe; data is flushed). Falcon 3.0's sky-blue title screen fooled a colour test for that screen; `dostrial.py` now matches a thumbnail of the real one.
- **The Win9x DOS titles' spec and prepared trees lived in a session scratchpad** that host reboots wiped. `spec_from_library.py` rebuilt it byte-exactly from the library. It is `retro-agent/scripts/dosgames/specs/win9x-dos.json` now. Evidence and results stay in the repo or `~/.retro-fleet`, never in the scratchpad.

### 2026-09-30 (15:10) - The V5 6000 AA freezes were the kernel's AA LFB base: 0 put every AA LFB write into Glide's command FIFO. The vendor recipe fixes 2x and 4x; 8x still freezes

> **CORRECTED 19:30 (entry above):** the mechanism below is WITHDRAWN. The fix is READ_EN on the master chip pair, and 8x works too.

- **Mechanism (clean-room lane, vcr-kmd):** for every AA shape that stores ONE sample per chip (cfg 6 = 2x, cfg 7 = 4x) Glide sends a secondary colour base of 0 (`SLI_AA_REQUEST: secColor` = 0). The kernel's dos_mode.c-derived recipe wrote it, and `cfgAALfbCtrl` read back **0x4C000000** on all four chips. That is base 0 with CPU + dispatch AA writes on. So every AA LFB write was ALSO written into video memory from offset 0, and Glide keeps its command FIFO there (`hwcInitFifo`: fifoStart **0x18000**, length 0xFF000). A write that lands on commands not yet executed hangs the chips, at random, and the monitor loses sync.
- **Why it looked random:** the freezes came at the 3dfx splash (which is LFB-drawn) and at quit with Quake II's console open (the top of the screen). Three minutes of play with the HUD at the bottom survived, and the glidelab `edges` pattern never froze because it does no LFB writes. Our ICD takes 2-3 LFB write locks per frame in Quake II, AA or not.
- **Fix:** 3dfx's NT miniport points that base at the primary buffers. The kernel's vendor recipe does the same, with base = `tileMark`, AA reads on and /4; it read back **0xDF8F6000** at 2x, and 0xDF1EE000 / 0xCF1EE000 at 4x.
- **Result with the fix on .124:** 2x ran 3 launches and 4x ran 2. Every splash, console and quit was clean, and the user confirmed the picture ("smooth AA, looked right").
- **Now the default:** `Diag\SliAAVendorRecipe` absent = 1 (retro-agent `c5faa87`). The old arm survives only for A/B tests.
- **How it was found:** ICD 0.1.79 writes disk-flushed steps into the same file as Glide's disk-flushed trace, so each freeze's last line names the step (retro3dfx-gl `fb41979`, `RETROGL_SYNCTRACE=1`). Evidence: retro-agent `voodoo-cleanroom/vcr-kmd/evidence/glidelab/aa_vendor_0930/README.md`.
- **Still open, 8x (cfg 8, 2 samples per chip):**
  - Glide sends a real secondary buffer at 0x023DC000, below the primary buffer at 0x031EE000.
  - The vendor recipe wrote `cfgAALfbCtrl` = 0xCE3DC000 and the whole-tiled-range depth aperture 0x400031EE.
  - The splash completed. The box froze within about 110 ms of `winopen: done`, during the ICD's context setup and Quake II's GL init.
- **AA auto-disarm proven 3x:** after each real freeze the next boot disarmed AA by itself (`SliAAAutoOff` 49/52/55).
- **Also seen, to do:** under AA the loading, menu and splash screens are garbled until gameplay starts. Gameplay itself looks right.

### 2026-09-30 (15:00) - Win98 SE build VM (86Box): a killed Glide game freezes the Voodoo 2 passthrough on its last frame; S3 Trio64 goes black under Win98's driver; SLiRP SMB is fragile

- **A KILLED Glide game leaves the Voodoo 2 relay on its last 3D frame.** PROCKILL on Quake II (3dfx) in the VM never ran grSstWinClose/grGlideShutdown; the monitor kept showing its LOADING frame over a healthy desktop, and every later screenshot showed it (a whole sweep judged 60 titles against it before this was seen). The same happens on real Voodoo 2 hardware. `retro-agent/scripts/fleet/win9x/glreset9x` opens and closes Glide 2 on board 0 (FX_GLIDE_NO_SPLASH=1) and hands the screen back - verified in the VM. Not on a BAR0-0 board (.243 before PCIRESCAN).
- **Glide on the VM works:** 86Box Voodoo 2 + the 3dfx 3.02.02 kit ran Hexen II (Glide) to its menu and Quake II (3dfx GL) in-game. PnP did NOT find the INF from INF\OTHER (unlike .243); "Specify a location" = C:\WINDOWS\OPTIONS\CABS did.
- **86Box's S3 Trio64 went BLACK under Win98's own S3 Trio32/64 driver** (boot log: s3.vxd loaded fine, Windows running blind) - the VM uses a Cirrus GD5436, like .243.
- **SMB through 86Box SLiRP drops**: error 55 mid-read about once a minute on big files (GAMESYNC's resume copes), once a ~20 min total loss (error 53, `net use` "Disconnected", NAS still pingable), and garbled directory listings (titles "Q"/"F", a file "M") - GAMESYNC recorded each as a failure, never as success. A REBOOT after that session hung at "Windows is shutting down"; MSDOS.SYS AutoScan=2 makes the reset unattended.
- **WM_CLOSE on a running DOS box raises "terminate it now?" with No as the DEFAULT button** - RETURN keeps the game running; answer Y. "Program Requires MS-DOS Mode" is also Yes/No and Yes REWRITES the shortcut; answer N. Win9x retitles the agent's console with its last command - exclude it by pid, never by title.

### 2026-09-30 (10:50) - A frozen `.124` takes the WHOLE wired LAN down: its NIC floods 802.3x PAUSE frames. The 09-29 "wedged host NIC" was this

- **What happened:** at 09:42:42 Quake II was quit through the console on `.124` while it ran 2x AA on vcr-kmd, and `.124` froze hard within 5 s. 80 s later the dev host's `enp129s0` began logging `NETDEV WATCHDOG ... transmit queue 0 timed out`. The NAS and every wired box then stopped answering even ARP.
- **Source vs victim, from counters, no root needed:** `ethtool -I -a enp129s0` on the host read `rx_pause_frames` **91,198** and `tx_pause_frames` **3** over the boot spanning both events. The host was being PAUSED.
- **The mechanism:** a hung PC's NIC stops having its receive ring drained and keeps sending PAUSE frames. The unmanaged switches honour flow control, so every port stalls.
- **How it was pinned:** a cable bisection with the user, run by another session: switch 3 with its uplink was fine, and fine with `.243` added. Adding `.124` took the LAN down within a minute. The gateway's `devices.ha` listed `.124`'s last activity as 09:42:31, the moment of the freeze.
- **09-29 16:47 was the same event, misread as the host's RTL8125B.** `.124` froze at the Quake II 2x-AA launch at 16:32. The host lost its internet at 16:39 and was rebooted at 16:45, then its NIC "timed out on every switch". The frozen `.124` was cabled into every switch tried. The host was never powered off, yet its NIC ran 15 h clean from 18:46.
- **Consequences for the AA work:**
  - An AA freeze on `.124` costs the whole fleet, the NAS and the host's wired internet until `.124` loses power, not just `.124`.
  - Keep AA tests supervised.
  - Turn off 802.3x flow control on `.124`'s NIC (Intel, MAC OUI `00:D0:B7`).
- **Records:** retro-agent `docs/host-issues-log.md` signature 7 plus the corrected 09-29 entry, and fleetbook recipe `whole-wired-lan-down-a-hung-box-floods-pause-frames`.

### 2026-09-29 (16:15) - Halo PC LAN: `haloded.exe` needs `sv_public 0`, or every key is "invalid"

- **Six boxes (.145 .123 .195 .110 .240 .171) are in one Blood Gulch game hosted by `haloded.exe`** (1.00.10.0621, `Files\tmp\halo-build\_patch\`), with nobody at a keyboard. Details: retro-agent `docs/lan-multiplayer-status.md`.
- **Public mode (the default) checks keys against GameSpy's dead auth service, so it rejects EVERY client with "Your CD Key is invalid"**. That is the same text a bad key or a shared key produces. `sv_public 0` in the exec file fixed it at once. Do not start rotating keys when every client is rejected at the same moment.
- **A Halo client on the host box grabs UDP 2302/2303 alongside `haloded`** and takes its packets, so every box sees "Unable to join game". Start that client with `-port 2304 -cport 2305`.

### 2026-09-29 (16:15) - The monitor slept under the screensaver on most of the fleet; the agent now sets the power scheme on every start (retro-agent 1.96.0, `665c2af`)

- **Symptom:** the 10-minute Starfield screensaver started, then the monitor was switched off under it. Measured: `.123`, `.110`, `.171`, `.184` (XP) "Turn off monitor (AC) After 20 mins"; `.243` (Win98) monitor off at 900 s AC and system standby at 1200 s. The manual pass of 2026-08-17 (fleetbook #11) had set these to Never on several of the same boxes - re-images and the XP defaults brought them back, which is why it now runs at every agent start, not once.
- **Win98 has power schemes too:** fleetbook #11 said Win98 monitor blanking is `ScreenSavePowerOffActive`/`LowPowerActive`, "not powercfg". On `.243` both were already 0 while `HKCU\Control Panel\PowerCfg\PowerPolicies\0\Policies` held VideoTimeoutAc 900 (offset 56) and IdleTimeoutAc 1200 with IdleAc = sleep. Win98 SE's `powrprof.dll` has the same `GetActivePwrScheme`/`ReadPwrScheme`/`WritePwrScheme`/`SetActivePwrScheme` and the same `USER_POWER_POLICY` layout as XP - one code path serves both, verified by reading the blob back as zeros.
- **XP's "System hibernates" = standby + `mach.DozeS4Timeout`:** `.143` showed hibernate DC "After 20 mins" from IdleTimeoutDc 300 + DozeS4TimeoutDc 900. Zero both or hibernate stays.
- **`WritePwrScheme` needs the scheme's name** in the platform's own width (ANSI on 9x, UTF-16 on NT). Taking it from `EnumPwrSchemes` and handing the bytes straight back avoids ever converting it; `.184`'s scheme kept "Home/Office Desk".
- **Win7 (`.195`, High performance) was already Never on all six values** (read-only `powercfg -q`); it was in a LAN game, so the Vista `Power*ValueIndex` write path of 1.96.0 is not yet exercised on hardware.
- Code: `agent/src/monpower.c`, decision `agent/shared/monpower.h`, command `MONPOWER [apply]`, off-switch `MonitorNeverSleep=0`. Tests: `tests/native/test_monpower.c`, `tests/python/test_monpower.py`.

### 2026-09-29 (14:15) - Serious Sam "Cannot set display mode! ... OpenGL acceleration" on Windows 7 was `gfx_iRefreshRate`, not the ICD (retro-agent 1.95.1, `eefdeec`)

- **Symptom:** TFE/TSE die before any window on `.195` (ADMIN-PC, Win7 build 7600, Radeon HD 5450, Catalyst 15.7.1): `Fatal Error: Cannot set display mode! Serious Sam was unable to find display mode with OpenGL acceleration.` The driver and ICD are fine.
- **Cause:** both writers of `Scripts\Game_startup.ini` (the launcher via FLEETRES, and GAMERES) wrote `gfx_iRefreshRate=<FR_HZ>` (60 there). With a non-zero rate Serious Engine 1 calls `ChangeDisplaySettings` with `dmDisplayFlags` value 4 (`DMDISPLAYFLAGS_TEXTMODE`) plus the rate. **XP ignores the flag; Windows 7 refuses the request at every resolution.** A test program on the box failed only when flag AND rate were both set.
- **Fix:** one function, `agent/shared/gameres.h gr_se1_hz(fr_hz, os_major)` = 0 on NT major >= 6, `fr_hz` before. GAMERES writes `%SE1HZ%`, FLEETRES.EXE publishes `FR_SE1HZ` (RtlGetVersion else GetVersionEx - `>= 6` is immune to the 6.2 shim, so both writers agree), FLEETRES.BAT falls back to 0.
- **Verified:** `.195` after GAMESYNC: agent and launcher both write `gfx_iRefreshRate=0`; `SeriousSam.log` "Starting display mode: 1920x1080xDesktop ICD fullscreen ... OpenGL context created: ATI Technologies Inc., AMD Radeon HD 5450"; WINLIST `Serious Sam (FullScreen 1920x1080)` foreground; clean WM_CLOSE exit. XP CRT `.184` (GeForce2 GTS, VSC A90): `FR_SE1HZ=85`, `gfx_iRefreshRate=85`, renders fullscreen 1024x768, desktop reads 85 Hz during the game. Evidence: `retro-agent/.claude/evidence-ssam-win7/`.
- **Also wrong until now:** `sam_iDriver=1` is the **3dfx MiniGL (`3DFXVGL.DLL`)**, not Direct3D. The 2026-08-31 ".246 cannot open OpenGL, runs on Direct3D" note was this refresh fault, misattributed. Fleetbook: `serious-sam-cannot-set-display-mode-on-win7-gfx-irefreshrate`.

### 2026-09-30 (09:40) - `.124`'s last two freezes were both IN-GAME 2x AA on vcr-kmd, and the second one was caused by AA being left armed

- **Freeze 1 (boot of 16:28, box clock):** my supervised test launched `Quake II.bat` at 16:32:31 with `SSTH3_SLI_AA_CONFIGURATION`=6, `Diag\SliAA`=1, `SliPersistAll`=1. The agent log stops right there and the box vanished from the network (no ARP). Minutes earlier, glidelab `edges` at cfg 3 (the same 2-sample 4-chip AA) had run for ~60 s of AA three times, single and smooth, with no freeze.
- **Freeze 2 (boot #46, 19:29):** AA was still armed because the box froze before it could be reset. `vcrphases.py --prev` ends at `SLI_STEP SET_DONE chips 4 warn 0 (clean)` at 130.4 s, with no later phase, matching the agent log's last line (19:31:05). Nothing was launched through the agent, so a game started from the desktop opened Glide straight into AA and froze. **Lesson: a freeze in an AA test leaves AA armed for the next boot and every game after it. Restore cfg 5 and remove `SliAA` before anything else once the box returns.** Done 2026-09-30 09:25.
- **Not a general vcr-kmd problem:** BootCount 47 = GoodBoots 47, no minidumps (these are hard freezes, not bugstops), and the non-AA driver ran the whole 53-title sweep. The boot of 18:45 also ended with no recorded cause (mid-GAMESYNC, no reboot command, no driver record).
- **Candidate (unproven) for why a game froze where glidelab did not:** the SLIAA-GUARD Glide refuses LFB READ locks under multi-chip AA (`glfb.c`), but MesaFX takes WRITE_ONLY LFB locks (`fxdd.c`, `fxddspan.c`), which are unguarded. The only freeze pinned to a code path on this board (09-26) was an LFB access under AA.
- **For comparison, the 3dfx lineage fares no better with AA on this card:** AmigaMerlin (3dfx's own code) deep-wedged on cfg 1 (09-26); its OpenGL ICD never engaged AA at all (09-15); `FX_GLIDE_NUM_CHIPS=2` hard-wedges it; it stalled or froze under ordinary load on 09-04, 09-16 and 09-23; and `V56K-SLI-FINDINGS.md` records the board's own "known AA/AF bus-corruption instability".

### 2026-09-29 (13:55) - Disc titles on `.124` under DAEMON Tools, and a "driver hang" that was a circuit breaker

- **A reported vcr-kmd hard hang on `.124` (Serious Sam, 13:17:34 box time) was the 13:16:55 breaker trip.** The commands in that box log came from the dev host, which was dead from 13:16:55, so `.124`'s clock was at least 39 s fast before the power cut. After the cold boot it read 2 s slow. **A box log timestamp is not host time.** Before blaming a driver for a "hang", check `docs/host-issues-log.md` and the host's own `journalctl --list-boots`.
- **`vcrctl fbshot` never finishes under Max Payne's D3D exclusive mode.** It waits in user space, before the line loop, and is killed cleanly (PROCKILL). Under OpenGL/Glide 4-chip SLI (Serious Sam, Jedi Academy) it works, and plain `SCREENSHOT` captures Max Payne. Unexplained; worth a look before using fbshot on D3D titles.
- **Max Payne's menu ignores both synthetic keys and absolute clicks** (it follows relative mouse deltas), so it can't be driven by the agent. A plain WM_CLOSE (`taskkill` without /f) exits it cleanly and restores the desktop. System Shock 2's menu takes a click on Quit; WM_CLOSE to `shock2.exe` does nothing, because it's only the SafeDisc v1 loader and the game is `SHOCK2.ICD`.
- **Serious Sam TSE's menu logo reads "The First Encounter" on this RETAIL disc.** The staged `SE1_00.gro` is byte-identical to the disc image's `Install/SE1_00.gro`, and `GameMP.dll` loads `Textures\Logo\sam_menulogo256a.tex`, identical to TFE's. It's not a staging mix-up; don't "fix" the tree.

### 2026-09-29 (13:05) - The 3dfx Control Panel now deploys itself (retro-agent 1.94.0), and two traps on the way

- **A desktop shortcut the agent did not write is GONE after the next GAMESYNC.** `push_3dfxctl.py`'s "3dfx Control Panel" shortcut on `.124` vanished after two quiet syncs: the end-of-run sweep moves every desktop entry the run did not CLAIM. Anything that must stay on a fleet desktop has to be placed by `gs_place_tool_shortcuts()` (claimed via `gs_desk_note_lnk_kept`), not dropped there by a tool.
- **XP caches icons by PATH.** Changing the icon inside the same `3dfxctl.exe` may keep showing the old one, so the shortcut points at a NEW file, `C:\RETRO_AGENT\3dfxlogo.ico`, and the agent rewrites an existing shortcut once when it does not name that icon (a length-prefixed UTF-16 StringData match in the .lnk).
- **The only genuine 3dfx logo found as icon art** is `IDI_MAIN_ICON` in AmigaMerlin 3.1 R1's `Driver Setup.exe` (32x32, 16 colours). None of the leaked source tree's `.ICO` files is the logo (they are test-tool icons: CSIM, GLUT, conformance runners).
- **Now:** on XP/2000 with a present Banshee/V3/V4/V5 the agent copies the panel + logo from `Utility\Retro Automation\3dfx` at start when missing/different (`FxPanelBoot`), so a new panel build reaches the fleet by publishing it there. Proven on `.124` with files removed; a second start copied nothing.

### 2026-09-29 (15:58) - `.243`: a power loss made the uncapped 80 GB disk hang IO.SYS at a blinking cursor; fixed in the boot disk's MBR (`cmosmbr`), proven on the metal

- **Symptom:** after a power-off, POST (F1 pressed) then a bare blinking cursor. Disk removed: boots. The dead CMOS battery resets 1Bh to auto (44h); with the HPA gone POST types the ST380013A with the ROM's overflowing (256-head) translation, and IO.SYS dies probing BIOS unit 81h - before Windows, so agent 1.92.0's 1Bh restore never ran.
- **Fix:** `retro-agent/scripts/fleet/win9x/cmosmbr` - 440 bytes in the MBR code area, this ROM only: sane bank + valid checksum -> 1Bh=00, 2Dh|=08, read back, ONE warm reset (warm POST does not auto-type), then chain the original Win98 MBR saved at LBA 32 (LBA 1-2 carry an old DOS MBR with a stale table - found by dumping, left alone). Win9x disk stamp at 0xDA..0xDF preserved (ESDI_506 matches disks by it). Proof: `cmosw9x restore` (1Bh=44), reboot, the agent's own pass read 1Bh=00 ("00 -> 00").
- **Traps hit:** (1) an MS-DOS-mode PIF cannot be driven while the agent runs - its console is a DOS VM, Win98 asks to quit it, and after the cancel `SHExitWindowsEx` did nothing until a manual restart; (2) real-mode DOS cannot open `C:\RETRO_AGENT` (long name) - real-DOS tools write to an 8.3 dir; (3) DOSBox 0.74 answers INT 13h sector 1 with a FAKE success when no image is attached (its game-probe hack) - `imgmount 2 ... -fs none`, or the test lies.
- **Real DOS runs from AUTOEXEC.BAT, before Windows** - a flag-guarded line (`ONCE.FLG` -> `ONCE.BAT`) is the reliable remote way to run a real-mode tool on a 9x box.

### 2026-09-29 (12:55) - `.243`: never ALT+ENTER a full-screen SVGA DOS game on Win98 - it crashes WINOLDAP and can stall the agent

- **Alt+Enter windows a VGA mode-13h game fine (that is how `SCREENSHOT` gets a frame of one), but on an SVGA title it page-faulted WINOLDAP in `VGAFULL.3GR`.** During the flight-sim launch sweep on `.243` the crash dialog sat over the desktop, the DOS VM stayed half-alive, and the single-threaded Win9x agent stalled until a person dismissed it - the second agent stall of the sweep. `sweep243.py` no longer sends it; a DOS title is judged alive from its window (Win9x reports a full-screen DOS box at (3000,3000), iconic) and closed with WINKEY9X CLOSE + Yes in the 635x178 "Windows cannot shut down this program" dialog.
- **A full-screen DOS graphics screen reads back through GDI as noise** - that is a capture limit, not a render fault. Only a mode-13h title may be windowed for a picture, and only when someone could recover the box.
### 2026-09-29 (12:20) - After the ledger fix, GAMESYNC now fights the favourites agent instead

- **What was measured:** .124 on 1.93.2 settled at 0 files written. Its next pass (12:05) wrote 7 files, and GAMERES "kept" fell from 18 to 15 with 6 values changed. No staged file outside `DOS-*` changed on the share in that window. What happened was that at 10:47:17 `retro-gameindex` UPLOADed six files straight into staged trees: `CounterStrike16\config\serverbrowser.vdf`, the Q3TA and Q2 `autoexec.cfg`, `Unreal.ini`, `UT2004.ini` and `UnrealTournament.ini`. The next GAMESYNC copied the library copies back. Three of those six are GAMERES-adjusted files, which the ledger correctly treats as "changed on the box" (re-copy, then re-adjust).
- **Consequences:** each sync reverts the favourites, and the agent re-pushes them within about 5 min. A box that gameindex touches never reads 0 files written. **This is not a ledger regression.** Read the agent log's UPLOAD lines before blaming GAMESYNC.
- **Open fix (not done):** move the favourites outside the staged trees (a file the game reads that GAMESYNC does not ship), or teach the ledger/gate about gameindex's files.

### 2026-09-29 (10:50) - agent 1.93.2: GAMESYNC and GAMERES stopped undoing each other; "settled" must be proven with two SYNCS

- **No box on the fleet could ever settle.** GAMERES rewrites a title's config and registry for the box's monitor. The next GAMESYNC saw each rewritten file as "not the library's file" and copied the library copy back, and GAMERES changed it again. Every quiet sync wrote 11-27 files and changed 23-43 values, and rebuilt the icon layout (measured on .110, .145 and .124). The ".191 4 -> 0 -> 0" evidence of 2026-09-04 came from `GAMERES APPLY`, which copies nothing, so it could never have seen this.
- **Fix:** a per-box ledger `C:\RETRO_AGENT\GRLEDGER.TXT` (`agent/shared/grledger.h`) keeps a file GAMERES adjusted while both the library copy and GAMERES's result are unchanged. Registry values a GAMERES rule owns are captured before `regedit` and restored after it. A missing or damaged ledger means the old behaviour.
- **Proven on .124:** 1.93.1 wrote 21 files and changed 36 values. 1.93.2 wrote 18 once (the run that fills the ledger), then 0 files and 0 values twice, logging "18 adjusted file(s) kept". It needed one rebase fix: master's 1.93.0 `GamesDir` removed `GS_DEST`, and the ledger's owner check now uses the resolved folder.
- **Rule: prove a settled box with two consecutive `GAMESYNC RESET`+`START` runs on a quiet library. `GAMERES APPLY` alone proves nothing.**

### 2026-09-29 (10:40) - `.243`: Windows 98 caches desktop icons by FILE NAME; 39 DOS flight sims staged and deployed

- **Every Flight-* title shipped `ICON.ICO` at its own path, and all 39 desktop icons on `.243` drew F-14 Fleet Defender's art.** The PIFs recorded the right, distinct paths (`E:\GAMES\Flight-Falcon3\ICON.ICO` ...); the uniquely named `DESCENT9.ICO`, `hexen2.ico` and `Q2.ico` on the same desktop were right. Renamed per title (`FALCON3.ICO`, `WC1.ICO` ...), resynced, one desktop F5: all 39 drew their own art. `stage_win9x_dos.py` now names icons per title and `validate-staged-library.py` (`check_icon_names_9x`) FAILs 9x shortcuts whose differing icons share a name.
- **39 DOS flight sims are library titles (`Flight-*`, `max_os win9x`)** built by `scripts/dosgames/stage_win9x_dos.py` from trees whose own setup was run in DOSBox with the SB16 at A220 I5 D1 H5; deployed to `.243` (45 titles, 0 failed files). Five more (Jane's ATF, USNF: Phar Lap TNT "cannot run under Windows"; Pacific Strike, Privateer, Righteous Fire: Origin JEMM refuses EMS/VCPI) need MS-DOS mode, which cannot see `.243`'s E: - they get an MS-DOS-mode PIF (byte 1AFh bit 7) and a C:\GAMES copy.
- **Staging 39 new titles resynced the whole fleet**: `retro-autodeploy` answers any title-set change with GAMESYNC RESET+START on every box that answers, including boxes for which every new title is gated "no".
- **Lost work: the session scratchpad is deleted at session end** - the icon/stage trees for 16 3D DOS games and the 5 MS-DOS-mode titles went with it and are being rebuilt under `~/.retro-fleet/stage-work/`.


### 2026-09-29 (05:50) - One new top-level directory in the library resyncs the whole fleet (retro-autodeploy); the library generators' write backend now refuses to make one, and repairs a torn write

- **retro-autodeploy acts on a new title within one pass, on every box that answers.** Measured during the review of `scripts/fleet/libwrite.py` (retro-agent): another session created `Games-Library\Flight-MSFS51` at 05:40:44; autodeploy logged `.123 needs a sync: 1 new title(s)` at 05:41:50 and ran GAMESYNC RESET + START on `.123`, `.124`, `.145`, `.195`, `.240` and `.243` one after another (~40-60 s each) - boxes other sessions were testing on included. A change of `_deploy_generation.txt` does the same. Any tool that writes the library can start a fleet-wide sync by accident.
- **`sharewrite.py put` makes that accident one typo away**: it `mkdir`s every missing parent, so a mistyped title in a destination path IS a new title. libwrite (the backend of stage-fleetres / make-mount-launcher / stage-serioussam / stage-dosnative) now refuses, before sending anything, a path outside `Files/Games-Library`, a library-root file, a title directory itself, and anything under a title that is not already staged; `_` support dirs stay writable. The `sharewrite.py` CLI used by hand has no such guard.
- **A failed put can leave a TORN file**, and a launcher that stage-fleetres patches in place has no other copy. libwrite reads the previous bytes first; after a failure it waits out /mnt's caches (`actimeo=1,closetimeo=1`) and leaves the share holding the new bytes or the previous ones - previous version put back and verified, a partial NEW file deleted, else a copy under `~/.retro-fleet/libwrite-rescue/` named with its restore command. Drilled live: a really torn 20-byte file on the NAS was put back to its 50-byte previous version, md5 verified. A same-size overwrite through smbclient read back correctly through /mnt (write time 05:43:05 -> 05:43:08).
- **`.124`'s GAMERES rewrote the same 36 values on two syncs a minute apart (05:41, 05:42)** - the GAMESYNC/GAMERES fight whose fix (a per-box ledger, branch `fix-gameres-sync-fight`, 64baa19) is NOT on master. Until it lands, `0 value(s) changed` is not a usable settled-box signal on any box GAMERES adjusts.

### 2026-09-29 (05:00) - `.243` (Win98, P166, Voodoo 2): GAMESYNC swept every DOS-launcher icon; a DOS box that will not close; 32-bit icons are blank on 9x; UT on Glide verified

- **GAMESYNC's end-of-run sweep took every game icon off `.243`** (agent <= 1.93.0, fixed in **1.93.1**). Asked to save `<name>.lnk` for a `.bat` or DOS `.exe`, the Win98 shell writes `<name>.pif`; the run claimed the `.lnk` name, so each `.pif` it had just rewritten looked unclaimed. It struck every OTHER sync: 00:51 swept six, 02:52 recreated them (counted "6 new"), 02:57 swept them again ("12 new/removed shortcut(s)" for a desktop that should not have changed). Verified on 1.93.1: a full sync -> `0 new/removed`, nothing moved to `C:\retro-desktop-backup`. Any tool that looks for a game's shortcut on 9x must look for `.pif` too (`gameindex.c` scans `*.lnk` only).
- **A Win9x DOS box closes on exit only when its screen is empty.** Descent's quit left "Finished - Descent - DOS" open. Three marker-proven PIFs side by side: text left on screen -> stays; PIF byte 63h bit 4 set -> closes (so that bit IS "Close on exit"); `CLS` as the batch's last command -> closes. Staged Win9x DOS launchers now end with `cls`.
- **Windows 9x cannot draw a 32-bit-only `.ico`**, which XP draws fine: `d1x-rebirth.ico` (four 32-bit images) was the generic MS-DOS icon on `.243`; side by side, an 8-bit and a 24-bit-only icon both drew. The validator (`icon_9x_problem`) now FAILs it for a `max_os win9x` shortcut, warns for 7 titles a 9x box could receive.
- **A full-screen DOS game reads back through GDI as noise** - the Cirrus is in the game's VGA mode. `UIKEY ALT+RETURN` puts it in a window, which Win98 renders and `SCREENSHOT` captures: that is how Descent's pilot screen and menu were seen. The garbled captures earlier the same night were the same thing's aftermath; a reboot cleared them, and after UT the launcher's DESKFIX9 left the desktop clean.
- **UT 436 on GlideDrv, verified**: `INI=Voodoo.ini` without the dash is taken by UE1 as a URL (it tried to connect to a host of that name); `-INI=Voodoo.ini` -> Glide 2.56.00.0459, 2 TMUs x 4 MB, 640x480, "Game engine initialized" (~140 s wall on the P166), quit cleanly from the console.
- **Descent 1 runs natively in a Win98 DOS box** (DESCENTR.EXE, DOS/4G bound in), and that is the only Descent this box can run - the library's other launchers need ~350 MHz (DOSBox) or CMOV (DXX-Rebirth). The tree's `DESCENT.CFG` is DOSBox's (IRQ 7); the SB16 here is IRQ 5, so the new "Descent - DOS" launcher copies `DESCENT.SB5` over while the config still says 7.
- **The 80 GB disk now belongs to Windows** (host protected area removed, CMOS 1Bh=00 so POST never types it, ESDI_506 drives it natively): D: 4016 MB (P1) + E: 72277 MB (P2, FAT32, 32 KB clusters); real-mode DOS sees neither. A power loss resets 1Bh to 44h and Windows then drops the channel, so agent **1.92.0** puts 1Bh back and reboots once (never twice within 20 minutes); agent **1.93.0** `GamesDir`=E:\GAMES puts GAMESYNC's titles there and REFUSES to run if E: is missing rather than filling the 1.2 GB C:.

### 2026-09-29 (04:00) - The V5 6000's graphics clock set LIVE (vcr-kmd, clean-room lane) - and how its slave chips are really clocked

Clean-room lane (`voodoo-cleanroom/vcr-kmd`, `IOCTL_VCR_CLOCK`; the 3dfx Control Panel 2.1.0's
Clock tab), `.124` (V5 6000). Evidence: `retro-agent/voodoo-cleanroom/vcr-kmd/evidence/2026-09-29-clock-*`,
`retro-agent/scripts/3dfx/3dfxctl/evidence/20260929/`.

- **The master's clock, as the VBIOS leaves it:** `pllCtrl1` 0xE721 = N 231 M 8 K 1 =
  166.8 MHz (core AND SDRAM - one clock), `pllCtrl0` 0x4005 = 157.5 MHz (1280x1024@85),
  `pllCtrl2` 0xBF01 = 691 MHz by the same formula - NOT a memory clock (the vendor W2K
  miniport programs only pllCtrl1 on Napalm).
- **THE SLAVES ARE NOT CLOCKED UNTIL A GAME ASKS FOR SLI.** At boot chips 1-3 read
  `pllCtrl0` = `pllCtrl1` = **0x0C01 (50.1 MHz, the reset word)**, dramInit0 0x58579d29
  (master 0x607eadf9), tmuGbeInit 0xffb (master 0xff0). Every SLI enable copies the
  master's pllCtrl1 + DRAM timings into each slave - vcr-kmd `vcrmp_sli.c` `init_slave`,
  exactly as the vendor's `H3InitializeSecondaryDevice` (`RegisterMap->pllCtrl1 =
  HwDeviceExtension->pllCtrl1`, called per slave from `InitializeSlaveChipsInitRegs`) and
  Glide's Linux/DOS `initSlave` do. So a live clock change writes the MASTER only and the
  next game start carries it to all four; it must never happen under a running Glide
  program (refused: `VCR_CLOCK_R_EXCLUSIVE`). The first build wrote all four chips - it
  would have jumped an uninitialized slave's PLL 50 -> 162 MHz for nothing.
- **A live pllCtrl1 change works on a running desktop:** 166.8 -> 150 MHz in 4 steps of
  <= 5 MHz, each written with the IRQL raised after an idle re-check, 0 idle retries, the
  word read back (0xF929 = 149.7 MHz), desktop drawn normally; RESTORE -> 0xE721 exactly;
  175.0 MHz (0xDA1D) held on the desktop. **The fill rate follows it exactly** (glidelab
  fill, 640x480, 4-chip SLI): 1110.7 Mpix/s at stock, 997.1 at 149.7 MHz, 1110.7 again -
  0.8977 = 149.744 / 166.806 - and after that SLI run all four chips read 0xF929: the
  slaves took the master's word at the SLI enable.
- **The SDRAM refresh count is not a floor worry:** dramInit1 bits 9:1 = 0x18, the value
  the vendor programs at EVERY clock from Banshee's 100 MHz to the Voodoo3 3500's 183 MHz
  (cinit `h3InitSgram`, xf86-video-tdfx). DATABOOK strapInfo0 bit 11 = `pll_bypass`
  (0 on all four chips here).
- **XP writes `HKLM\SYSTEM\CurrentControlSet\Control\Windows` `ShutdownTime` at every
  ORDERLY shutdown - an agent REBOOT through `safe-reboot.py` included** (04:50:56 and
  05:01:18 UTC, two reboots). A crash, a hang or a power loss leaves it unchanged, so
  "did the stamp move since X?" is a clean-shutdown proof - compare for EQUALITY only,
  never order, because `.124`'s RTC resets after a power loss. The panel's "use this
  clock again after Windows restarts" is built on it.

### 2026-09-28 (23:50) - Halo and Thief II on the V5 6000 (vcr-kmd, clean-room lane), and the fleet defects the party prep exposed

Clean-room lane (`voodoo-cleanroom/vcr-kmd`), `.124` (V5 6000, Athlon XP 2400+, no SSE2).
Evidence: `retro-agent/scripts/benchmarks/results/v56k_lan_192.168.1.124/day/fbshots/halo_*`.

- **Halo 1.10 reaches a textured main menu from the LIBRARY tree** (purged, GAMESYNC'd,
  119 files / 1,496,651,991 bytes = the library) with `Diag\D3D32`=1 + `Diag\D3DBigTex`=7
  armed and the staged `config.txt` giving `0x121a:0x0009` `DisableRenderTargets`. Its
  FATAL dialog 105 (0x52cb57) is render-target creation failing - that switch avoids it;
  registry pre-answers only silence the NON-fatal dialogs and are not needed once it is
  set (all purged, no dialog appeared). A white menu = DXT2/DXT4 not offered (vcrdd lists
  them as the DXT3/DXT5 hardware formats since the integration build). The operator
  chose to keep both switches armed for the LAN party; Rainbow Six fails with them.
- **The SSE2 floor in Halo's `requires.json` is at least partly wrong**: halo.exe 1.10
  ran to the menu on a CPU with no SSE2, so its SSE2 code is cpuid-guarded that far.
  Gameplay is NOT yet seen - do not relax the floor until it is.
- **Halo's Bink intros play ~10x slow on vcr-kmd**: MGS -> Bungie -> Gearbox were still
  playing 13 minutes after launch, halo.exe ~100% CPU; Escape skips each. The staged
  launcher now passes `-novideo` where the `vcrmp` service is RUNNING
  (`stage-fleetres.py halo_novideo`); menu in <40 s. WHY the movie path is that slow on
  our driver is not explained yet (texture Lock path is the first suspect).
- **Halo exits cleanly on WM_CLOSE** (`taskkill` without `/f`): `ExitFlag=clean`, desktop
  restored, no crash-recovery dialog next launch.
- **Agent 1.90.2: the shortcut gate ignored the published verdict.** The copy honoured
  `_gamegate\<hash>.txt` (Halo=run, an operator override in
  `scripts/gamegate/overrides.txt`), then the shortcut gate re-ran the local rules and
  logged `SHORTCUT SUPPRESSED ... cpu_features: CPU lacks sse2` - an installed game with
  no icon, the Far Cry `disk` defect at the same second call site.
  `gg_shortcut_no_stands()` (agent/shared/gamegate.h) now drops a "no" only when the
  host's title verdict is not "no" and the "no" is the title's own (same limiting field).
- **Halo keys drift back after EVERY sync, not once**: GAMESYNC merges install.reg each
  time it walks a title, and Halo's carries the library key - `.145`/`.240` (distinct on
  09-01) were measured back on one key. The 09-01 entry below named the mechanism;
  nothing fixed it. Now `assign_keys.py` keeps the box's key in
  `%ALLUSERSPROFILE%\RetroFleet\halo-key.reg` and `Play Halo.bat` `reg import`s it at
  every launch (verified on `.124`: registry = library key after the sync, the box's own
  key after the launch). `audit_keys.py` reports the key a box PLAYS on.
- **Thief II runs NewDark's Direct3D 9 display at 1280x960x32 on vcr-kmd** once
  `D3D32`=1 and `D3DBigTex` bits 0+2 are armed - in mission ("Running
  Interference": sky, lightmaps, HUD), menu Quit back to the desktop. The DX6
  fallback (cam_ext.cfg aside) only ever reached 640x480. The staged launcher now
  keeps cam_ext.cfg where vcrmp runs AND both switches are armed (one `findstr`
  per switch on `reg query ...\vcrmp\Diag`, measured on XP).
- **A test harness restarted `.124`, not the driver.** A sweep closing Aliens vs
  Predator sent ALT+F4 while the game was alive but NOT focused: it reached the
  desktop ("Shut Down Windows"), its console-quit RETURN confirmed it - agent log
  `console control event 5`, EventLog 6006 (clean shutdown) at 23:24:43, boot
  23:26:18. No bugcheck: the only minidump on the box (`Mini040203-02.dmp`,
  0xEA) has **3dfxvs.dll** on its stack and no vcr-kmd module loaded - an OLD
  crash from the vintage driver, dated 2003 because `.124`'s RTC resets and
  Windows logs Save Dump before clockfix runs. Read the module list before
  blaming a minidump on today's driver. Agent **1.91.0** refuses ALT+F4 with the
  shell focused and any key but ESCAPE into the shut-down dialog
  (`agent/shared/uiguard.h`); WINLIST names the focused window's pid and
  `lan_sweep.py` types only into the game's own focused window.
- **Agent 1.90.x flooded its own log**: "a console write returned after 4294967
  s" - the busy stamp `GetTickCount()|1` read 1 ms in the future inside one tick
  (0xFFFFFFFF), and each report was echoed into another: 4,514 lines in ten
  minutes, agent.log rotated away every few minutes. Fixed in 1.91.0
  (`agent/shared/busytick.h`).
- **OPEN - GAMESYNC and GAMERES rewrite each other's files on every sync** on a box whose
  target differs from the staged configs: the size+mtime test sees every GAMERES-edited
  config as changed, copies the library version back, and GAMERES rewrites it - 22 files
  and 36 values on EVERY sync on `.124` (target 1280x960). `files_written` is therefore
  never 0 there and every sync re-arranges the icons; the "settled box reports 0" signal
  is dead on such boxes. Not fixed (GAMESYNC-core; its owner is mid-change).
- **`.124`'s `Z:` had dropped to `Unavailable`**, so `publish_all.py` found no writer;
  one `NETMAP \\192.168.1.122\files Z:` fixed it. `.124` <-> NAS SMB still reads at
  0.55-0.83 MB/s with ZERO NIC errors/discards (Intel PRO/100+, E100B 8.0.47,
  SpeedDuplex=auto) while host -> `.124` runs 11 MB/s - a 1.4 GB title takes ~30 min.
  Physical path (cable/switch port) not yet checked.

---

### 2026-09-28 (23:40) - `.243` (Win98, P166, Voodoo 2): Quake II's Voodoo shortcut proven end to end; DOS Quake's scripted quit; a LAUNCH line over 127 chars; a stale buffer that made a USB card "3dfx"; the SB16 gameport

Fleet/agent findings from the Win98 Pentium 1, not driver-lane code.

- **Quake II plays on the Voodoo 2 from the desktop shortcut** (`Games-Library/Quake2Win9x`,
  `Play Quake II - Voodoo.bat`: `vid_ref gl`, `gl_driver 3dfxgl`, `gl_mode 3`). Proven by launching
  the `.pif` the way a double-click does and reading the running game's console with `condump`:
  `GL_VENDOR: 3Dfx Interactive Inc.`, `GL_RENDERER: 3Dfx Interactive Voodoo(tm)`, 640x480 FS,
  `GL_SGIS_multitexture`, DirectSound on the SB16. **Synthetic keys (`UIKEY TILDE`, `UIKEY TEXT:`)
  DO reach fullscreen Quake II's console on Win98** - unlike id Tech 3 in exclusive fullscreen on XP.
- **Win98 `PROCLIST` names carry the full path** (`C:\GAMES\...\QUAKE2.EXE`): match a process by
  suffix/substring, never equality - an exact-name check reported a running Quake II as "never started".
- **Agent 1.89.1's own-console LAUNCH made Win98 refuse any `command.com /c` line over 127 chars**
  (CreateProcess error 31 - every Quake II bench launch). 1.90.1 starts an existing `.exe` directly.
- **DOS Quake from a script needs TWO things to end cleanly**: a bare `startdemos` first (demonum -1,
  or the demo's svc_disconnect goes to CL_NextDemo and no score is printed), and `toggleconsole`
  right before `quit` - `Host_Quit_f` exits only from the console, and from a script it opened the
  "really quit? Y/N" menu. A/B in headless DOSBox (same QUAKE.EXE): plain `quit` sat in the menu,
  toggleconsole+quit exited rc 0 after `969 frames ... fps`. **A DOS box stuck like that on Win98
  cannot be ended remotely**: `PROCKILL` answered OK and the VM lived on, `WM_CLOSE` was ignored, and
  keys do not reach an ICONIC graphics-mode DOS box (winkey9x tried) - a key at the box or a reboot.
- **LAUNCHed DOS programs on .243 run in a MINIMIZED DOS box** (console windows start iconic there),
  i.e. a background VM with virtualized video. The DOS Doom/Hexen/Quake timedemos were measured that
  way; they are not real-DOS numbers.
- **A REG_SZ id list read into a reused buffer must be double-NUL terminated.** `drvsafe_ids_3dfx()`
  walks strings up to an EMPTY one; `drv9x.c` reset only `out[0]`, so the VIA USB controller -
  enumerated right after the Voodoo 2 - carried the Voodoo's `VEN_121A` tail past its own NUL and
  `DRIVERS STATUS` reported it `excluded_3dfx` (a false positive, the safe direction). Fixed in source
  (retro-agent `c7b244a`), rides the next agent release.
- **SB16 PnP gameport on Win98**: Windows binds `ISAPNP\CTL0024_DEV0003` (`*CTL7001`) to "Gameport
  Joystick" (`vjoyd.vxd`, I/O 200-207) by itself, but configures NO joystick type, and winmm then
  answers `JOYERR_PARMS` (165) for joystick 1 - every Windows game reports "no joystick". DirectInput's
  `IDirectInputJoyConfig::SetConfig` fixes that without Game Controllers; its predefined type names are
  `'#' + ('0' + n)` - `#2`..`#9`, then `#:` and `#;` - plus OEM keys (CH_1 = CH Flightstick Pro,
  ThrustMaster_1, LogitechWingManExtreme, SideWinder 3D Pro/Precision Pro with `MSGAME.VXD`).
  After `set #3` winmm reports `JOYERR_UNPLUGGED` (167) until a stick is attached. A raw 201h read of
  `FF` with every axis timing out is IDENTICAL for "no stick" and "port not decoded". Tool:
  `retro-agent/scripts/fleet/win9x/joy9x.c`.

### 2026-09-28 (12:35, CORRECTED same day) - Win7 ADMIN-PC (.195, ex-.246) "crashing" = two display TDRs + two power-button resets + a wedged agent; the GPU hang's cause is NOT proven

> **CORRECTION (2026-09-28, after two independent reviews).** The original entry
> below overclaimed. It is kept as written, and each corrected claim is marked
> **[CORRECTED n]**. The corrected write-up, with the evidence md5s, is
> `retro-agent/docs/case-studies/2026-09-win7-admin-pc-freezes.md` (tracked in
> git). Fleetbook recipe: `win7-box-crashes-check-for-a-tdr-before-calling-it-a-bsod`.
>
> **Honest headline:**
> - **PROVEN:** two TDRs (0x117 live dumps), two power-button resets, and an agent
>   that wedged from about 23:47 on 09-26.
> - **LIKELY, NOT PROVEN:** the cause is AMD Catalyst 15.7.1 (a Win7 **SP1**
>   driver) on Win7 **RTM**, and/or a GPU hardware, thermal or power fault.
>
> 1. `atikmpag.sys+0x9F24` is the driver's **`DxgkDdiCollectDbgInfo` callback
>    pointer**. It is identical for **every** TDR on this driver build, so it is
>    **not a bug signature**. "The same offset both times" does not show one
>    driver bug, and it cannot separate a driver bug from a GPU, thermal, PCIe or
>    power fault.
> 2. A missing Display **4101** does **not** prove the TDR never recovered. 4101
>    is written by user-mode `DispCI.dll`, which a stuck session cannot run. The
>    SPP 8197 / DCOM 10010 series shows the **session** was unusable; it does not
>    show whether the GPU reset completed.
> 3. The agent logged, and so echoed to its console, normally until
>    **23:46:37**, which is **3.5 min after** TDR #2 (23:43:06). The wedge is
>    bracketed 23:46:37 to about 23:47:56. So "the hung display blocked the
>    console write" is **not shown**: a later session hang, or a click into the
>    console, fits the evidence equally well. The `raw_out()`-under-`g_log_cs`
>    mechanism is real and worth fixing, but it is a hypothesis for this event.
> 4. The box-to-host clock offset is **6h05m02s**, not 6h04m41s. A 21.23 s
>    step-back followed the clockfix, and two host-side daemon events confirm the
>    corrected value. So TDR #1 was about **15:11:27 EDT** on 09-26 (power button
>    15:11:33).
> 5. The chat daemon's **09-27 22:56** long-poll loss hit **six agents within
>    4 min**. It was host-side and says nothing about this box.
> 6. **Unexplained** (the original entry did not mention these):
>    - on 08-31 at 10:51 about 32 services terminated at once (7031), with no dump;
>    - Kernel-Power 41 with **PowerButtonTimestamp 0** on 08-09 and 08-31 (14:27);
>    - PSU, RAM and thermal are not excluded;
>    - what triggered TDR #2 with no game running is unknown (the 600-s
>      screensaver starting about 90-100 s earlier is an untested candidate).

Original entry (12:35), kept for the record. Its original heading was "Win7 ADMIN-PC (.195, ex-.246)
"crashing" = two AMD TDR hangs + a power button; the agent wedges behind its own console echo":

Not a 3dfx-lane finding; it is fleet/agent. Full write-up with dumps and event exports is in
`retro-agent/.claude/evidence-icons/192.168.1.195/crash/DIAGNOSIS.md` (untracked evidence dir).
**[CORRECTED: superseded by `retro-agent/docs/case-studies/2026-09-win7-admin-pc-freezes.md`.]**

- **No BSOD ever.** All five Kernel-Power 41 events carry BugcheckCode 0, and there is no Minidump.
  The two 09-26 freezes left **`C:\Windows\LiveKernelReports\WATCHDOG\WD-*.dmp`**: bugcheck
  **0x117** (TDR), P2 = **`atikmpag.sys+0x9F24`** both times **[CORRECTED 1: that is the
  DxgkDdiCollectDbgInfo pointer, the same for every TDR on this build, not a bug signature]**
  (Radeon HD 5450, Catalyst 15.7.1 on
  Win7 **RTM**, no SP1). The first was 5 min into Yuri's Revenge (Prefetch + DWM 9010). **Look in
  LiveKernelReports, not Minidump, for a Win7 display freeze**, and read the 41's
  **PowerButtonTimestamp**: it was set on both, meaning a person held the button, not a crash or a power cut.
- **A Win7 TDR can hang WITHOUT recovering or bugchecking.** **[CORRECTED 2: not shown; the
  missing 4101 is written by user mode, so its absence does not prove the recovery failed. What
  is shown is a session that could not start COM servers for 35 h.]** There was no Display 4101 and no
  0x116. The kernel, services and SMB ran for 35 h while the session could not start a GUI
  process. The tell is **Security-SPP 8197 "Failure displaying Software Licensing notification
  0x80080005" every 15 min** (142 in a row), plus DCOM 10010. On a non-activated Win7 box
  (Notification mode) that is a free "desktop is dead" heartbeat.
- **The agent wedged, it did not crash.** `agent/src/log.c raw_out()` does the console echo
  `WriteFile(STD_ERROR_HANDLE)` **inside `g_log_cs`** (still in v1.89.1). On NT a hung display
  (conhost) or a console in Mark mode can block that write forever, and every logging thread then
  queues behind it. The signature: no log line after 23:46:37 (not even the 15-s flusher), new
  connections time out and then get refused, while the un-logged PROMPT_WAIT long-poll kept the chat
  daemon "connected" for 23 h **[CORRECTED 5: that long-poll's 09-27 22:56 loss was host-side, six
  agents at once]**. Likely, not proven on the box; the fix is to move the echo outside the lock.
  **[CORRECTED 3: the agent logged normally for 3.5 min after the TDR, so the display hang did not
  block the echo at once. The wedge is bracketed 23:46:37 to about 23:47:56, and its trigger is
  unknown.]**
- The box clock read **2013** (6h04m41s ahead **[CORRECTED 4: 6h05m02s]**) from 09-24 until clockfix on 09-26. `InstallDate`
  is 2013-09-26: Windows was installed on a wrong RTC, which suggests the CMOS cell. Win7 answers
  an expired grace with Notification mode (hourly black wallpaper), **not** a logon lockout.

### 2026-09-28 (11:30) - V5 6000 on the all-ours stack: GDI gamma, a synthesized GL stub, and three test traps

Clean-room lane (retro-agent `c904377`, `5669310`; vcr-kmd GDI gamma, MesaFX 0.1.77/0.1.78). Box `.124`, Athlon XP 2400+.

- **vcr-kmd refused every `SetDeviceGammaRamp`** (no `GCAPS2_CHANGEGAMMARAMP`):
  Jedi Academy logged "SetDeviceGammaRamp failed." and the id Tech 3 family ran on
  software gamma with overbright forced to 0. `DrvIcmSetDeviceGammaRamp` now loads
  colour-table bank 0 (the overlay reads it too); `Diag\GdiGamma`=0 refuses. Probe:
  `vcr-kmd/tools/gammaprobe.c`. NB: a probe that opens a window steals focus from a
  fullscreen game (DirectDraw exclusive 0) - run it with no game up.
- **SoF2 "very dark" = the engine default `r_overBrightBits 0`**, not a driver bug.
  Its startup `GAMMA: ... 0 overbright bits` line is printed BEFORE R_InitImages
  computes the value, so it reads 0 on every card and every config - three
  "failed" attempts to set it had probably worked. Fixed in the staged
  `base\mp\autoexec.cfg` (overbright 1, picmip 0). `sof2mp.exe`'s `r_mode` range is
  [3,10], which is why `r_mode -1` lands at 640x480.
- **ICD 0.1.77:** `wglGetDeviceGammaRamp3DFX` returned zeros until the first Set;
  id Tech 3 restores that at shutdown = an all-zero CLUT at every quit/vid_restart.
- **ICD 0.1.78:** Mesa glapi SYNTHESIZES a stub for any unknown `gl*` name and we
  handed it out. WON Half-Life calls `glPNTrianglesiATI` (TruForm, 0x87F0-0x87F7)
  whenever the pointer is non-NULL -> DMC crash (eip in the heap). A crashed GoldSrc
  then took DirectDraw exclusive at 640x480x16, and while Dr. Watson held it the
  process was MISSING from tasklist, so the harness launched the next title over it
  (WON HL is single-instance: that run watched the corpse for 5 minutes).
- **Jedi Academy:** "needs DAEMON Tools" was a harness bug - `cmd /c "a" "b"` strips
  the outer quotes and ran `C:\Program`; WinCDEmu mounts the ISO fine. JA opens a
  Player Configuration menu on joining that swallows bound keys (ESC first), and
  never prints "entered the game" - prove the join with the SERVER's player list.
- **GAMESYNC on `.124` copies at ~0.8 MB/s** over a 100 Mbit link with no read
  errors (the host reads the same file at 54 MB/s). Not diagnosed; a 1.7 GB title
  takes ~35 min.
- `hwcext 0x17` (`HWCEXT_CONTEXT_DWORD_NT`) is unimplemented in vcr-kmd and logged as
  a warning per Glide session; Glide falls back to a dummy context DWORD. Harmless
  except alt-tab lost-context detection.

### 2026-09-28 (09:45) - A Win9x agent that LAUNCHes a DOS batch goes deaf until it ends; a USB mouse "connected, never enabled"

Agent lane (retro-agent `842d9db`, agent 1.89.1).

- **The "dead agent" port signature (9898 refused, 9897 accepts and never
  answers) is also a STALLED agent.** `LAUNCH` ran `command.com /c FILL.BAT` with
  creation flags 0, so on Win98 the DOS child ran inside the agent's own console
  - a DOS VM - and the single thread serving every client blocked in its next
  console write (`printf("Connection from")`) for the 74 minutes the batch ran.
  It resumed by itself when the batch ended. Evidence: the agent log shows a
  74-minute gap with no restart, and FILL.LOG's END is the resume second.
  1.89.1: a 9x LAUNCH child gets CREATE_NEW_CONSOLE; no console write on the
  multiplex serving path. EXEC unchanged (a new console for a 16-bit child with
  pipes is unproven). The 08-31 "EXEC find killed .243" was very likely this.
- **Win98 USB: `PORTSC` connected=1, enabled=0, connect-change already 0** means
  the hub consumed the connect event and never reset the port - Win98's hub acts
  on change bits and will not retry. A root-hub restart does nothing; a
  **controller** restart re-detects the device. Found with `usb9x`, a read-only
  UHCI probe (`scripts/fleet/win9x/usb9x.c`).
- A cheap wireless receiver is a **composite** device (class 0): Win98 matches
  `USB\COMPOSITE` only by compatible id, so it opens the wizard; its HID
  collections need `HIDCI.DLL`/`MOUSE.DRV`/`MSMOUSE.VXD` in `SourcePath`, and
  `hidserv.exe` (consumer control) can be skipped.

### 2026-09-28 (07:30) - `.124` overnight: 32 bpp D3D verified on silicon; a GDI screenshot is not the screen; three harness faults that each said PASS

All on `.124` (V5 6000, all-ours stack). Detail: `retro-agent/docs/v56k-benchmark-plan.md`
(resume point 07:30).

- **vcr-kmd 32 bpp Direct3D works on silicon** (`Diag\D3D32` = 1 for one boot):
  d3dprobe 40/40 fullscreen 640x480x32 and 1024x768x32 with D24X8, 42/42
  windowed, 16 bpp 40/40, perf 84.2 fps at 85 Hz; Hidden & Dangerous Deluxe
  starts. Left OFF by default: Rainbow Six errored with it armed (confounded:
  Thief II had just stranded the desktop at 640x480), Thief II NewDark (D3D9)
  still refuses. UT2004's device opens and dies at CreateTexture - the HAL
  still says 256x256 max and no FOURCC.
- **`vcrctl fbshot` reads what the video processor scans out**, because a GDI
  screenshot of a fullscreen Glide/GL/D3D/DirectDraw game on our driver shows
  the old desktop memory. Warcraft II BNE photographs SOLID BLACK through GDI;
  fbshot showed its main menu. Two traps on the way, both in the first build:
  vidDesktopStartAddr needs more than 24 bits on a 64 MB VSA-100 (0x3b00000
  read as 0xb00000 = texture memory, a "desktop" made of RtCW textures), and a
  fullscreen Glide game has the DESKTOP layer off - it is scanned out through
  the overlay (vidProcCfg 026c0101, vidCurrOverlayStartAddr, tiled). The overlay
  decode is not right yet (SLI bands / tile layout).
- **Three harness faults, each reported PASS or FAIL wrongly:** (1) a GoldSrc
  soak with its quit behind a wait chain cannot survive a map change - GoldSrc's
  single command buffer puts the server's `reconnect` behind it (17,474
  overflows; v2 drained the script: 4 maps in 30 min); (2) RtCW reuses
  screenshot names every session, so a name diff found none of nine new shots
  (now size+mtime); (3) GLQuake's bound `quit` opens the "really quit?" menu
  and WM_CLOSE adds WinQuake's own "Confirm Exit" box - the next step then
  launched SoF on top of it (the harness now refuses to start over a game).
- **Unreal Gold on GlideDrv** (after `GlideRender` = 1) opens Glide 2.70 through
  the Glide2->Glide3 translator at 320x200 (`Res=0`), shuts down, and hangs in
  the second open; unresolved. **SoF loads no level at all** - the WON CD wall
  covers single player too (library, not driver; `requires.json` corrected).
- **3dfx Control Panel**: default-on 2D rows showed unticked while ON (the tick
  was hard-wired to choices[1]) - fixed, deployed, Apply-without-reboot verified.

### 2026-09-28 (03:30) - The Voodoo 1/2 MiniGL cannot drive a VSA-100; H&D Deluxe needs 32 bpp Direct3D, which vcr-kmd ships OFF; a title-only error test passes an error dialog

All on `.124` (V5 6000, all-ours stack), found by the desktop sweep
(`retro-agent/scripts/benchmarks/lan_sweep.py`).

- **The staged 3dfx MiniGL (Quake II 3.20 build, `Quake1\VOODOO\OPENGL32.DLL`,
  also `HexenII\VOODOO\`) cannot drive a Voodoo 4/5.** Its wglCreateContext
  fails before it ever calls grSstWinOpen, while the Glide 2 path under it
  (AmigaMerlin's Glide2->Glide3 translator over our glide3x) opens the board
  fine (`glide2probe`). The "- 3dfx Voodoo" shortcuts exist for Voodoo 1/2 boxes
  whose desktop is a 2D chip; on a VSA-100 the system ICD is Glide-backed
  anyway. **Library fix:** both launchers now `reg query` for
  `Enum\PCI\VEN_121A&DEV_0009` (NT only - Win98 has no reg.exe and keeps the
  MiniGL) and `call` the title's main launcher.
- **Hidden & Dangerous Deluxe: "Unable to initialize graphics. This program
  requires DirectX 8".** Not DirectX: its launcher forces
  `Display bitdepth = 32`, and vcr-kmd offers 32 bpp Direct3D targets only with
  `Services\vcrmp\Diag\D3D32 = 1` (default OFF, untested on silicon - V5
  plan step 16). AmigaMerlin's HAL does 32 bpp D3D on this card, so this is our
  gap, not the title's. 16 bpp D3D works: Jedi Knight / MotS render their
  intros.
- **An error dialog titled with the game's name passes a title-regex error
  test.** That dialog was titled just "Hidden & Dangerous Deluxe" and the sweep
  scored the title PASS (process alive, no "error" in any window title). The
  sweep now reports any `#32770` that appeared during the run. Its skip list
  also matched "3dfx", which silently dropped the two Glide shortcuts along
  with the 3dfx Control Panel.
- **Not driver faults, for the record:** Blue Shift dies at startup
  (`could not link client.dll function HUD_PlayerMove` - the staged
  `bshift\cl_dlls\client.dll` exports 6 functions; known library-wide, see
  `HalfLife1\KNOWN-BROKEN-bshift-and-gearbox.txt`). Descent (DOSBox
  `output=ddraw`) photographs solid black, unexplained yet - the only ddraw
  DOSBox title; the recorder ring had wrapped before it was read.
- **Performance, same demos, 1280x960x32, all-ours vs AmigaMerlin 3.1-R11:**
  Quake III 84.7 vs 75.1-78.5, Quake II 138.5 vs 84.7, CS 1.6 93.1 vs 52.7-54.5.
- **Correction, 03:30: the first launcher fix never fired.** `Enum\PCI`'s subkeys
  are the WHOLE id (`VEN_121A&DEV_0009&SUBSYS_0001121A&REV_01`), so
  `reg query ...\Enum\PCI\VEN_121A&DEV_0009` finds no key and errorlevel 1 sent
  both shortcuts down the MiniGL path again ("Quake Error", "Hexen II Error" in
  the re-test). Measured on `.124`: the old test 1, `reg query ...\Enum\PCI |
  find /i "VEN_121A&DEV_0009"` 0, a made-up id 1. Both launchers republished
  with the prefix match. Lesson: test a detection line ON THE BOX, with a
  negative control, before shipping the launcher around it.
- **A GoldSrc soak that keeps a script pending cannot survive a map change,
  and ours said PASS anyway.** GoldSrc has one command buffer; the server's
  map-change `reconnect` is APPENDED behind whatever script is still queued. A
  30-minute wait chain ahead of the quit meant the client sat at "Loading..."
  from the first map change on (12 identical snapshots), and the chain
  overflowed the buffer 17,474 times (`Cbuf_InsertText: overflow`), which also
  cut the soak to 10.5 minutes. The render on `cs_747` was fine - the harness
  was the fault. `lan_check.py` now drains the script in two minutes, closes the
  game itself at the deadline, counts serverinfos, and fails an overflow.
- **Not every Direct3D title is the D3D32 gap.** UT2004's device DOES open on
  our HAL ("Video: vcr-kmd Voodoo 5 6000 (open driver)") and then dies at
  `CreateTexture failed (D3DERR_INVALIDCALL)`: the HAL still reports the
  Voodoo 3's 256x256 texture limit and no FOURCC formats; the VSA-100 does
  2048x2048 and DXTn/FXT1. Thief II is NewDark 1.26 (Direct3D 9, 32-bit only):
  "no supported video mode" - the D3D32 gap. Unreal Gold's "Assertion failed:
  RenDev" was the box, not the driver: `HKLM\Software\RetroAgent\GlideRender`
  was unset on `.124`, so FLEETRES wrote D3DDrv; set to 1 (only Unreal Gold's
  launcher reads `FR_UE1DEV`).

### 2026-09-28 - The staged DJGPP UnZip exits 1 on EVERY run unless TZ is set - it is not a failure

DOS lane (retro-agent `cf60c6b`). `C:\DOSGAME\UNZIP.EXE` is Info-ZIP UnZip 6.00
built with DJGPP and `USE_EF_UT_TIME`. With no `TZ` in the environment it
prints `Warning: TZ environment variable not found, cannot use UTC times!!`
and returns **1 - Info-ZIP's WARNING** - even after extracting every file
perfectly. Reproduced in DOSBox (`/usr/bin/dosbox` with `SDL_VIDEODRIVER=dummy`
works headless on the dev host; the DOSBox-X-under-Wine toolchain is not
installed here any more): ARKAN2E6's 11 files inflated, errorlevel 1; with
`set TZ=EST5EDT`, 0; a missing zip, 9.

- The first `.243` fill (`FILL.BAT`, `if errorlevel 1 ... FAIL`) therefore
  logged **every** title FAIL, with the files sitting in `D:\GAMES`.
- DOSGAME hit the same thing and wrote it down as an errorlevel that "cried
  wolf on every successful install", then stopped testing it. The cause was
  this one missing variable.
- Info-ZIP's scale: 0 ok, 1 warning (files extracted), 2+ error (9 zip not
  found, 50 disk full). Set TZ and fail on 2+, never on 1.

### 2026-09-28 (night) - LAN-party pass on `.124` (V5 6000, all-ours stack): five real faults, none of them in the render path of the games that worked

Every priority title was run the way its DESKTOP SHORTCUT runs it (the box's
own FLEETRES values, the launcher's exe and renderer) with retro-agent's new
`scripts/benchmarks/lan_check.py` (timedemo + ENGINE screenshots + a
multiplayer soak on the fleet server) and `lan_sweep.py` (every other
shortcut). Stack: vcr-kmd + our guarded h5 Glide (system32, md5 38a891e8) +
MesaFX ICD 0.1.76 (system ICD). Quake III (ioquake3), Quake II, CS 1.6, RtCW MP,
UT99 and GLQuake render and play multiplayer on the fleet servers; Turok 2 MP
and Carmageddon 2 open Glide on four chips. What was actually broken:

- **UT99 took 220 s to start** - the ICD's context-creation pump spun on
  WM_PAINT (`paints-validated=87500081` in `C:\retrogl.log`; 0.1.65 bounded
  dispatched messages, not validated paints). ICD **0.1.76** bounds both:
  5.9 s. Diagnosed from the driver flight recorder: 195 s of NOTHING between
  UT's mode set and `grSstWinOpen` points at user mode, not the kernel.
- **GLQuake's own "Quake" shortcut died "Specified video mode not
  available"** - GLQuake keeps 30 modes (MAX_MODE_LIST); our depth-major mode
  listing put 1280x960x32 31st. vcr-kmd now lists 4:3/5:4 modes first at every
  depth (order only).
- **Carmageddon 2: "Unable to allocate Main Front Screen"** - the launcher
  moved nGlide's glide2x.dll aside, and system32's glide2x (AmigaMerlin's
  Glide2-to-Glide3 TRANSLATOR on a V4/5) loaded nGlide's game-local glide3x.dll
  (application directory first). A tree that ships a Glide wrapper must move
  EVERY wrapper DLL aside on a box with silicon.
- **SoF crashed on F11** (its staged screenshot bind): ref_gl.dll fwrite()s
  through an unchecked NULL when `user\scrnshot\` is missing. Staged the dir.
- **The dev host is on 192.168.1.196, not .132** (since 2026-09-26): the
  game-server watchdog restarted healthy servers 528x in 6 h and the CS/HLDM
  A2S relays forwarded to .132 - both repointed at loopback. The host address
  itself is the operator's call.

Traps the harness encodes (each cost a run): id Tech 2 and GoldSrc take the
server's precache/begin through the SAME command buffer as an exec'd script,
so a `wait` chain keeps a joining client on the loading console; this CS 1.6
(BCShield) ignores injected keys; a one-line `cmd /c cd /d X && Y` under the
agent's EXEC/LAUNCH never changes directory; agent 1.89.0 refuses a 3dfx
DRVUPDATE without `ALLOW3DFX` (and vcr-kmd's deploy_box printed the refusal
and rebooted anyway - fixed); on this box our Glide reads
`Services\3dfxvs\Device0\glide` (AmigaMerlin's leftover key: cfg 5,
FX_GLIDE_REFRESH 75), so a reinstall of our driver does not touch it.

Still open: the "Quake - 3dfx Voodoo" shortcut (VOODOO\OPENGL32.DLL, the 3dfx
MiniGL) fails `wglCreateContext` before any grSstWinOpen, although the Glide 2
path itself works (retro-agent `voodoo-cleanroom/tools/glide2probe.c`: open,
60 swaps, clean close on four chips).

### 2026-09-28 - Fleet drivers (agent 1.89.0): `newimage.flag` is never deleted, so every boot of an imaged box is "fresh"; the share's driver store can install without C:\D

Agent lane (retro-agent, not a 3dfx driver change - the 3dfx rule it obeys is
`agent/shared/drvsafe.h`). User directive 2026-09-27: keep every driver current
except 3dfx.

- **`C:\RETRO_AGENT\newimage.flag` is written by `stage-oem.sh` and deleted by
  NOTHING.** `.110`, imaged weeks earlier, still logs `image flag: ...` at every
  start, so `fresh` is true on every boot of every PXE-imaged box. A new startup
  pass first gated on `!fresh` would never have run on exactly the boxes it was
  for - caught on `.110` before release. Anything keyed on "fresh image" is
  really keyed on "was ever PXE-imaged".
- **A box whose `C:\D` was reclaimed can still be served from the image's own
  driver tree on the share**, without scanning 3,700 INFs over SMB:
  `scripts/fleet/drvindex.c` indexes it with the agent's own matcher and 3dfx
  rule into `Files\OS\XPSP3-FLEET\DRVINDEX\<vendor bucket>.TXT` (46,468 lines,
  183 buckets), and the agent copies only the chosen INF's directory. Proven in
  a throwaway overlay of the build VM with an extra e1000 (retail XP has no
  driver for it): `L025\e1000325.inf` found, fetched, Windows-confirmed and
  installed in 3 s with no UI.
- **Match an index on the WHOLE id.** `PCI\VEN_10DE&DEV_0150` is a prefix of
  `...DEV_0150&SUBSYS_...` and of `...DEV_01500`; a prefix match hands a device
  an INF that does not serve it.
- **A `LegacyDriver` devnode with a problem is a stopped service, not a missing
  driver** (`ROOT\LEGACY_VGASAVE`, problem 24, in the VM).
- **Adaptec's RAID INFs (`arcsas.inf`) carry the codename "Voodoo"** - INF text
  is judged 3dfx without that word, or they are skipped as 3dfx.
- **A video card with NO driver is not class `Display`** - XP files it under
  "Other devices" as "Video Controller (VGA Compatible)". "Never touch display
  automatically" has to test the `PCI\CC_03xx` id and the candidate INF's
  `Class=`, not the device class. Found by the pre-release review.
- **After a forced install hangs, never `FreeLibrary(newdev)` and never turn
  SetupAPI prompts back on** - the stuck thread is still inside newdev and
  returns into unmapped code when the dialog is dismissed, killing the agent.
  The old image pass already knew this; the first cut of the new pass did not.
- **`{GUID}\NVNET_DEV0057` is ONE hardware id.** `drvmatch_idch` has no braces,
  so an indexer that tokenised by it indexed `\NVNET_DEV0057`, which no device
  carries.

### 2026-09-27 - vcr-kmd text on the 2D engine is correct but SLOWER than software on the 86Box bed - it ships opt-in

Clean-room lane (retro-agent `e7ff9ee`). DrvTextOut by monochrome expansion - the
string's glyphs OR-ed on the CPU into one 1 bpp mask per clip rectangle, sent as
one host-to-screen blit - is 0 bad at 8/16/32 bpp over 87 gdilab cases. But on
the 86Box Voodoo3 it drew ~115k glyphs/s (mssans8 opaque, 16 bpp) against ~139k
for the software path it replaces and ~275k for XP's in-box 3dfx driver on the
same emulated card; every engine call waits for PCI FIFO room (13-20k waits per
2 s bench). So it is `Diag\Accel2DText = 1` only (a positive vcr_info flag, so a
miniport that predates it never arms it).
- An engine path that beats neither software nor the vendor is not a win yet:
  the in-box driver's 2.4x says the data path is the problem (it does not stall
  on PCI FIFO room per blit - a command FIFO in memory is the obvious suspect,
  still to be measured), not the mask packing.
- Emulator throughput is not silicon throughput: measure on `.124` (P3 host,
  AGP V5) with the user present before arming it there.
- gdilab's BASE tests report bad pixels at 8 bpp with the engine on
  (`evidence/86box_v3/2d_a6_diag_off`); unresolved whether that is gdilab's
  palette-mapped reference or the driver's 8 bpp fill/copy.

### 2026-09-27 - V5 6000 AA: cfg 1 was a malformed 4-chip request, and an SLI/AA guard must judge what a write turns ON

Lane: **clean-room** (retro-agent `vcr-kmd` + our h5 Glide fork; offline and
on the 86Box Voodoo3 bed, NOT yet on silicon). Plan:
retro-agent `docs/v56k-benchmark-plan.md`.

- **The cfg 1 freeze was read back** from the miniport's `Prev*` phase history
  (boot #18): `HWC_SLIAA a=4 b=0x102` = **4 chips**, SLI off, AA on, 2-sample,
  analog - not a 1-chip request. `SET_BEGIN` 115.750 s -> clock -> slave init
  -> `SET_DONE` 116.328 s, then nothing; glidelab's step log ends at
  `grSstWinOpen` with no context line. The box froze inside Glide's open,
  after the kernel reported success.
- **Why it was malformed:** Glide lays out the samples for all 4 chips,
  applies `forceSingleChip` only afterwards, and sends `dwChips =
  pciInfo.numChips = 4` (fork `d161bd4`). No kernel has a video-mux branch for
  `{4,0,1,0,1}`: vcr-kmd wrote ~430 registers and reported NOCLOCK|NOMUX as
  success, AmigaMerlin's kernel wedged on the same request, and 3dfx's own
  display driver never sends it (it rewrites cfg 1-4 to 0 on a 4-chip board).
  Fixed without knowing the freeze mechanism: vcr-kmd refuses any shape with
  no video mux before its first write, and our Glide refuses cfg 1 on more
  than 2 chips.
- **The VSA-100 AA secondary base (cfgAALfbCtrl) is a BYTE address in bits
  4-25.** Glide writes it unshifted and decodes it as `cfgAALfbCtrl &
  ~0xfc00000f`. `dos_mode.c:871`'s `<< 4` spills a real base into the control
  bits: 0x01a00000 << 4 sets READ_EN, 0x06000000 << 4 sets read format 3. It
  never mattered on `.124` only because Glide sends base 0 for cfg 3/7; it
  would break cfg 8. vcr-kmd's vendor recipe (`Diag\SliAAVendorRecipe`)
  writes the byte address; the default keeps the shift, byte-identical to
  what ran, as the A/B control arm.
- **dos_mode.c's video mux programs two shapes as a different sample count
  than asked:** the 1-chip AA branch ignores the sample field (4 or 8 becomes
  2), and the 2-chip 4-sample branches test `aaSampleHigh` as a boolean (8
  becomes 4). Glide's tuple table and vcr-kmd's `vcr_sli_combo_ok` refuse both.
- **Glide's cfg 0 close makes 24 zero writes through HWCEXT PCI_OP**
  (hwcRestoreVideo, every Napalm close that is not multi-chip SLI/AA):
  cfgSliLfbCtrl, cfgAADepthBufferAperture, cfgAALfbCtrl, cfgVideoCtrl0 and
  cfgVideoCtrl2 (twice) on all 4 chips, result ignored. The first kernel guard
  refused writes by REGISTER, and so changed the proven cfg 0: the slaves'
  cfgVideoCtrl0 stayed 0x03000000 (syncs tristated) where it used to end at 0,
  and each boot's first close flushed 20 phases. **Guard against what a write
  turns on, never the register it lands on** - zero writes and READ_EN-only
  toggles pass; an AA or video-merge value needs `Diag\SliAA`.
- **A slave's raw 0xCF8 config cycle keeps only offset bits 2-7**, so an
  unbounded PCI_OP offset of 0x140 reached cfgVideoCtrl0 past the `< 0x40`
  header guard. Bound offsets to 0x00-0xFF and check alignment.
- **pciInit0 cannot be read by a PCI config cycle** (0x4C is the status
  register). A config-cycle read-back (`Diag\SliAAState`) records the value
  the kernel wrote.
- **A kernel refusal does not stop a Glide that ignores it.** The pre-guard
  Glide (origin `d161bd4`) records the SLI_AA_REQUEST answer and opens its
  multi-chip AA layout anyway, and the kernel cannot abort that open: the
  request comes after HWCSETEXCLUSIVE, and the escapes after it (GETAGPINFO,
  CONTEXT_DWORD) are unchecked. The kernel's AA refusal protects `.124` only
  together with the SLIAA-GUARD `glide3x.dll` (fork `631221b` + `7736039` +
  `e767d89`, local only - push before any deploy).
- **A refused open after HWCSETEXCLUSIVE must give the display back.** The
  first guard returned FXFALSE there, and `grSstWinOpen` does not call
  hwcRestoreVideo when hwcInitVideo fails: vcr-kmd kept the exclusive owner (no
  2D, no hardware pointer, no D3D) and the CRT kept the Glide mode until the
  process exited. `e767d89` releases (HWCRLSEXCLUSIVE + hwcResetVideo) after a
  3 s hold, because a release milliseconds after the mode set would re-sync
  the CRT twice inside one call, where `vcr_pace` cannot see it.
- **Since `631221b` a close that finds a multi-chip SLI/AA board busy skips
  the SLI/AA disable escape** (cfg 5 included). On vcr-kmd the release's mode
  restore turns SLI off anyway (RESTORE_MODE -> VcrHwSetMode -> VcrSliOff); on
  AmigaMerlin that is unknown. RETRO_GLIDE_MAPLOG says "close: board not idle
  - SLI/AA disable escape NOT sent".

### 2026-09-27 - vcr-kmd: any process can release exclusive mode, and the DirectDraw heap starts at offset 0

Lane: **clean-room** (retro-agent `vcr-kmd` display driver; offline and on the
86Box Voodoo3 bed).

- **Any process can send HWCRLSEXCLUSIVE** - a second Glide program's failed
  open does. A release that does not come from the owner is a mode set under a
  live Glide client. vcr-kmd refuses a non-owner release while there is an
  owner (`967b4aa`, event 604 a=4), so a tool that releases from a separate
  process (`vcrctl sliaa off`) must take exclusive first (`5e4ca36`). On 86Box
  a stale owner (pid 1844) refused a plain release; `sliaa off` took over and
  gave the desktop back.
- **Glide's hwcRestoreVideo sends HWCRLSEXCLUSIVE even when its own idle wait
  failed**, then skips its register restore and leaves cmdFifo0 enabled, and
  the kernel's RESTORE_MODE resets a busy engine but reports success even
  when the reset leaves it "STILL BUSY". Anything written after a release
  must check idle and SST_CMDFIFOEN itself (`Diag\Reset3D` does).
- **The DirectDraw heap starts at video-memory offset 0** on `.124` and on
  86Box, because the desktop sits at the top. Any "offset 0 = no surface"
  test in the HAL is a latent bug: `4a9793b` refused a Z buffer at offset 0,
  and the drawable tests silently skipped a target there. Carry an explicit
  flag.
- **32 bpp D3D on the VSA-100 must disable stencil explicitly:** with
  SST_STENCIL_ENABLE clear the chip still does REPLACE under stencilMode's
  write mask, and vcr-kmd had never written stencilMode or stencilOp.
  zaColor[31:24] is SST_ZACOLOR_ALPHA, not the stencil clear value; Glide's
  `(stencil<<24)|depth` is its 2D-blit clear. Written at 32 bpp targets only;
  that the chip ignores a stale enable at 16 bpp is UNPROVEN.
- **On a Voodoo3 the D3D8 runtime refuses a 32 bpp device, and a 16 bpp
  device with D24S8, from the caps** - before the driver. The HAL's own
  CanCreateSurface guard is reachable only the DirectDraw 7 way (86Box,
  `ddlab zsurf`).

### 2026-09-27 - `.124`'s 16 bpp flip half rate is NOT the completion rule, and vidCurrentLine is no blank test

Lane: **clean-room** (retro-agent `vcr-kmd/include/vcr_flip.h`).

- **flip_done's own deadline (1.125 nominal frames) guarantees ~77 flips/s**
  for a 60-frame ddlab run at 85 Hz even if every retrace were missed. The
  16 bpp runs measured 46.9 and 42.1, so 0.5-0.64 s went outside the rule;
  32 bpp on the same box, build and timing ran 87.4 / 86.3. The 16 bpp run is
  confounded (always the battery's first fullscreen flip run and its only
  depth change). The integration build on 86Box: no half rate at 16 or 32 bpp,
  on either desktop depth, in either order.
- **vidCurrentLine (0x94) cannot tell the blank.** 86Box does not emulate it
  and reads 0xffffffff (0x7ff after the mask), so "in blank = line >= vdisp"
  would be true forever and every flip would complete by deadline on the only
  bed. On the VSA-100, 32 golden readings (4 zeros, none >= vdisp) suggest it
  reads 0 through the blank (HYPOTHESIS). A deadline from the scanline needs
  33 bits of CRTC data in a 32-bit field and cannot tell line 0 from the
  blank. GetScanLine's blank is now `status[6]` alone, with `dwScanLine` 0 on
  every non-OK path (ddlab had read 2293576 of stack garbage).
- **Sample the retrace AFTER the start-address write**: a sample taken before
  it completes a flip a frame early (the native test shows both).
- The rule's one unproven silicon assumption: `status[6]` does not rise before
  the start-address latch.
- **An achieved-refresh deadline's trust band must be narrower than its
  margin** (1/64 vs 1/32): the first 1/16 band trusted rates 4-5.5 % high,
  which completed flips early. Nine 2X modes scan a line 8 px shorter than the
  timing table (the halved total truncates to whole characters): the safe
  direction, now pinned for every timing.
- Open, from 86Box: a same-mode DirectDraw session's flip counters are not
  logged at its end (XP never calls SetExclusiveMode(0) at the release), and
  completions outrun the refresh by 2-3 % at 600 frames (`fast_frames`), on
  the previous build too.

### 2026-09-27 - Our h5 Glide's AA trace: what each level really does, the splash plugin, and the registry key Glide actually reads

Lane: **clean-room** (h5 Glide fork `0b21976` + `e767d89`, retro-agent
glidelab `b811d37` + `c2bde54`; not yet on silicon).

- **`FX_GLIDE_TRACE` is read from the process environment only** (plain
  getenv). A value in the glide registry key does nothing, by design;
  `glidelab --trace N` sets it.
- **Level 1 is file writes only - since `e767d89`.** Before it, hwcTraceCfg
  made 36 PCI_OP config reads per dump on the V5 6000, right after the SLI/AA
  escape and in every READ lock: hardware traffic in exactly the windows being
  diagnosed. The dumps now need `FX_GLIDE_TRACE_CFG=1` (`glidelab
  --trace-cfg`).
- **Level 2 adds a bounded grFinish (a nopCMD and a bump) after each FIFO
  step, only inside `grSstWinOpen`.** It used to fire in
  `_grAAOffsetValue`/`_grEnableSliCtrl` wherever those ran (grEnable AA,
  texture buffers, SLI LFB lock/unlock, close). It is not byte-identical to an
  untraced open: a wedge that vanishes at level 2 is timing-sensitive, and
  that is itself a result.
- **`FX_GLIDE_NO_SPLASH` does not keep the third-party splash plugin out**:
  doSplash still loads `3dfxspl3.dll`, whose initProc draws through Glide
  inside the open. `FX_GLIDE_NO_PLUGIN=1` does; glidelab sets both for an AA
  open.
- The gamma DAC loop (hwcGammaTable) runs AFTER hwcInitVideo's SLI/AA escape -
  the first video-clock-domain MMIO under the kernel's new mux - and is
  bracketed.
- **Registry trap:** `v56k_bench.apply_aa_config` and `glidelab_run --cfg`
  write `SSTH3_SLI_AA_CONFIGURATION` under the display class key
  (`Class\{4D36E968-...}\<inst>\Settings\Glide`), but our Glide's getRegPath
  on XP reads `Services\3dfxvs\Device0\glide` (when `Services\3dfxvs\Device0`
  exists) or else `Services\banshee\Device0\glide`. The class-key write never
  reaches our Glide; only the in-process env from `--cfg` does - consistent
  with the `sli_golden` captures that all ran Glide's default. Unverified on
  the box; `glidelab_run --collect` reads every location.
- **Build trap:** `build-stack.sh` with no workdir clones a fresh fork from
  origin, which has none of this (`glide-devel-sezero` is ahead 4 of origin).
  Rebuild with an explicit workdir, and check the md5 of
  `C:\Games\Quake2Complete\glide3x.dll` (what glidelab loads) before a traced
  run.

### 2026-09-27 (night) - .243: POST 163 is sticky - 0Eh bit 2 is set by POST and cleared by nothing; agent 1.86.1 clears it

- **After one power loss every reboot stopped at POST, warm ones included,
  despite skip-F1 (2Dh bit 3) and a valid checksum.** The cause was CMOS 0Eh
  bit 2 ("time invalid"): POST's RTC check (F000:2180 -> F000:227C: date and
  month nonzero, every field valid BCD) sets it when the RTC lost power, and
  **no code in the ROM clears it** - the other `and al,0FBh` sites are PIC
  masks. So every later POST said 163-Time & Date Not Set, reset the clock to
  1980 and the CMOS to defaults (2Dh=00, wiping skip-F1 BEFORE its F1
  decision) and waited: five boots in a row, the agent logging `set now; 2Dh
  00 -> 08` at each. Windows' SetSystemTime (clockfix) writes the RTC but
  never 0Eh.
- **Agent 1.86.1 clears only bit 2**, only when the RTC passes that same check
  AND reads 2024+ (i.e. clockfix has set it; the 1980 default never
  qualifies). Verified on .243: `0Eh 04 -> 00`, independent re-read 0Eh=00,
  2Dh=08, checksum 043C. A real power loss still costs one F1 while the
  battery is dead.
- **The NEC uPD720101 USB card froze .243 ~2 minutes after every BOOT** (Num
  Lock dead, no ARP) - yet ran 15 minutes live after a runtime re-enumeration.
  Disabled at boot (Enum ConfigFlags=01, written + RegFlushKey by `devctl9x
  persistoff`: a REGEDIT change did not survive the freeze); the box then
  stayed up. The difference is how Windows sets the card up at boot on a BIOS
  that never configures it - cause not proven.
### 2026-09-27 (later) - .243: a power loss resets the CMOS to defaults with a VALID checksum; the agent now puts skip-F1 back (1.86.0); USB on Win98 SE with no CD

- **A power-off on the dead battery rebuilt the CMOS from Compaq defaults** -
  2Dh=00 (skip-F1 off), 1Bh=44 (the 80 GB disk auto-typed), 0Eh=04 - **with a
  valid checksum (0434h)**, so the next POST waited at 301 for F1. Because the
  checksum is valid, the agent can put the bit straight back: agent **1.86.0**
  (`agent/src/postskip.c`, loop in `agent/shared/postskip.h`) does at every
  start, Win9x + the Deskpro 2000 04/25/97 ROM only. Verified live on .243:
  `set now; 2Dh 00 -> 08`, and an independent re-read shows only 2Dh and 2Fh
  changed. A bad checksum (162) is still refused - one F1, then it self-heals.
- **Three adversarial reviews reshaped the CMOS writer before it shipped.**
  A "restore every differing register from the snapshot" repair turns ONE torn
  read (another RTC access moving the index between our 70h and 71h) into a
  corrupted 0Bh; comparing 0Ah's UIP bit cries "do not reboot" on an untouched
  CMOS; and a retry re-reads a lost restore byte as the new truth and reports
  success. Final shape: double reads, UIP masked, ONE write per run, every byte
  written logged and only those taken back out of other registers, never race
  clockfix. The same flaw remains in the hand tool `cmosw9x` (documented).
- **After that power-on, Windows' time of day froze for 8.5 hours** (clockfix's
  "from" time was 1 s after its own start) and every agent thread stalled with
  it, so the box refused 9898 all day while SMB answered. Cause UNPROVEN.
- **USB on Win98 SE with no CD:** NUSB 3.3 carries only the USB 2.0 layer (no
  OPENHCI/UHCD/USBD/USBHUB/HIDUSB). The unofficial SP3.56's `SP3.CAB` holds
  `U98SEUSB.EXE` - the whole stack - plus `MOUHID.VXD`/`KBDHID.VXD`, which a
  USB mouse needs (MSMOUSE.INF) and the box lacked. Installed a trimmed INF
  (NOT its PCI VxD `Options` change); the NEC uPD720101 card (1033:0035 x2 +
  1033:00E0) then came up problem 0 after a forced PCI re-enumeration - this
  BIOS leaves the card unconfigured, like the Voodoo 2.
- Detail: retro-agent CLAUDE.md (.243 sections) and `scripts/fleet/win9x/README.md`.
### 2026-09-27 - .243 (Voodoo 2 box, Compaq Deskpro 2000): a 1997 BIOS, an 80 GB disk, and POST halts

- **The Compaq 586C BIOS (04/25/97) doubles heads while cylinders > 1024**, so
  a drive reporting > 8,191 cylinders overflows to 256 heads (table heads byte
  00): every BIOS read above head 0 fails and Win98's ESDI_506 tears down the
  whole secondary channel ("ESDI BIOS read failure", Problem 10). Fix used: an
  ATA Host Protected Area (SET MAX ADDRESS) so the drive REPORTS 8,191
  cylinders (4.2 GB), FAT32 type 0Bh ending at cylinder 1021. ROMPaq SP15800
  fixes the translation itself (by ROM disassembly; not flashed).
- **A warm POST does not auto-type a drive; only a power-on does.** With CMOS
  1Bh=00 a warm reboot gives Windows a native ESDI claim (D:) that real DOS
  cannot see.
- **Never send raw IDE commands to a channel Windows owns.** One IDENTIFY did
  it: D: I/O stalled ~30 s per call and the next reboot never completed. The
  port tools now refuse by reading HKEY_DYN_DATA.
- **POST waited for F1 on "301-Keyboard Error" at every boot** (PS/2 keyboard
  attached). CMOS 2Dh bit 3 (Compaq "skip F1 message") fixes it - verified on a
  warm reboot. The CMOS battery is soldered and dead (clock resets to
  1980-01-04 at each power-on); Compaq's plug-in 4.5 V pack goes on header E9.
- **Win98 REBOOT from the agent never worked** until 1.85.4: it killed
  retro_chat, orphaning its console's DOS VM (WINOA386.MOD), which Win98 will
  not shut down over. Now `rundll32 shell32.dll,SHExitWindowsEx`, no kills.
- Detail: retro-agent `scripts/fleet/win9x/README.md` and CLAUDE.md.
### 2026-09-26 - VSA-100 needs PARMADJUST in fbzColorPath, or falling parameters do not iterate

Lane: **clean-room** (retro-agent `vcr-kmd` D3D HAL, V5 6000 on `.124`).

- **Without `SST_PARMADJUST` (fbzColorPath bit 26) the VSA-100 silicon
  iterated every DECREASING parameter as a constant.** A gouraud triangle
  kept the first vertex's value in any channel that fell across it (red
  falling from ff stayed ff: fffb00 at the green corner, ff00ff at the blue)
  while rising channels were exact; rotating the corners moved the fault to
  whichever channel fell. 86Box's Voodoo3 reproduced none of it. 3dfx's h5
  Glide initialises every context with `fbzColorPath = SST_PARMADJUST`
  (gsst.c) and never clears it. With it: d3dprobe 40/40 fullscreen at
  640x480 and 1024x768 on silicon.
- **Test for falling slopes, not only rising ones.** Every d3dprobe quad
  but gouraud had parameters that only increase across it (S, T, Z, colour),
  so the fault showed in one test of 36. `gouraudb` (the quad rotated) is now
  in the default list.
- **The packed `sARGB` register was a red herring**: the vendor's D3D HAL
  sends the packed D3DCOLOR and h5 Glide the four floats (GLIDE_PACKED_RGB=0);
  both work. Isolate with a fresh device first - it ruled out state from the
  preceding test in one run.

### 2026-09-26 - Test tooling must pace mode switches: a CRT hears every one

Lane: **clean-room** (retro-agent `vcr-kmd` on the V5 6000, `.124`, Sony CPD-G200).

- **A mode sweep is a monitor event, not a register test.** The first silicon
  battery switched through all 123 vendor modes with a return to the desktop
  after each (a CDS_FULLSCREEN mode reverts when its process exits): ~250
  re-syncs at two a second, and the user heard every relay click. The
  register comparison of every mode needs no monitor at all -
  `golden_compare.py` runs the driver's own mode math against the vendor
  capture on the host (123/123 identical). Live runs now go through ONE gate
  (`tools/vcr_pace.h`): >= 3 s between switches across processes (a stamp
  file on the box), a temporary mode held >= 3 s, a lock, a paced kill;
  sweeps are one process, capped, EDID-gated on the host. Measured after:
  5.2-5.4 s between switches (was 0.55 s).
- **RESET_DEVICE is also the VgaSave hand-off - keep the full VGA reset.**
  NT's mode change calls DrvAssertMode(FALSE) -> RESET_DEVICE, so every
  switch dips to VGA text (31.5 kHz) and back (~30-170 ms): two sync changes
  per switch. Skipping the reset looks free and is not: the same IOCTL hands
  the card to VgaSave for a full-screen console, and the desktop's extension
  state (CR1A/CR1B overflow, 2X, PLL) under a VGA text writer computes to
  ~9 kHz / ~21 Hz - below any CRT's floor. The vendor does int10 mode 3 too.
- **No EDID must not mean no filter.** A failed DDC read (monitor off at
  boot, KVM, bad checksum) left the mode list unfiltered: 1600x1200@85
  (106 kHz) and 1920x1440@75 (297 MHz) became settable on a 96 kHz / 260 MHz
  tube. Fallback order now: this monitor's own EDID range; the same
  monitor's persisted range; else the envelope of monitors seen INTERSECTED
  with a conservative default (H 30-48 kHz, V 50-75 Hz, 80 MHz). A persisted
  desktop mode that the narrower list lacks must fall back to the largest
  listed mode, or the PDEV fails and XP drops to its VGA driver.
- **A bugcheck during 4-chip SLI leaves the master's video clock on the
  external synthesizer** (cfgVideoCtrl0 VIDPLL_SEL, at the SLI clock / 4):
  the text screen after a blue screen could scan below 30 kHz. HwResetHw must
  give the master its own PLL back (raw config cycles - HalGetBusData is
  IRQL <= DISPATCH) before restoring pllCtrl0.

### 2026-09-26 - D3D on the Voodoo 3D engine: textures the CPU writes, and VSA-100 renderMode

Lane: **clean-room** (retro-agent `vcr-kmd`, 86Box Voodoo3 bed; d3dprobe 38/38).

- **The D3D8 runtime uploads managed textures by Lock + CPU writes** (no DP2
  TEXBLT - logged), and **the TMU's texture cache does not see LFB writes**: a
  new texture that landed where an old one had been sampled the OLD texels.
  Before sampling a texture the CPU wrote, run Glide's download-coherency
  sequence (2D NOP, texBaseAddr away and back, nopCMD). On 86Box the cache
  is only invalidated by texture-port / CMDFIFO-PKT5 / AGP writes, so one dword
  is written back through the texture port too (linear from texBaseAddr on
  Banshee+).
- **CreateSurfaceEx doubles as the destroy notice** (fpVidMem 0): handles are
  reused at once, across system- and video-memory surfaces.
- **VSA-100 moved the 3D pixel depth, the channel WRITE ENABLES and the Y
  origin into `renderMode` (0x1e0)** - reserved on Banshee/Voodoo3. A D3D
  driver that ports its Voodoo3 register set without writing it draws nothing
  (write enables 0) or in a Glide session's leftover 32 bpp.
- The D3D runtime asks for **two stages**; TMU1 feeds TMU0 feeds the colour
  combine, so stage 0 goes on TMU1 and stage 1 (with its combine) on TMU0.

### 2026-09-26 - Our own Direct3D HAL: 26/26 on the 86Box Voodoo3, and the two NT traps

Lane: **clean-room** (retro-agent `vcr-kmd/display/vcrdd_d3d.c`, `vcrdd_3d.c`).
A DX7-level NT D3D HAL on the Voodoo 3D engine (triangle setup unit, PCI-FIFO
writes) passes d3dprobe render 26/26 windowed and fullscreen - the matrix XP's
in-box Voodoo3 driver passes on the same emulated card. Two traps, both silent:

- **XP does not move video memory between a flip chain's surfaces.** The
  surfaces keep their memory; after each flip the runtime re-targets rendering
  with DP2 `SETRENDERTARGET` **by surface handle** - and `CreateSurfaceEx`
  names a complex surface only by its ROOT. The driver must walk
  `lpAttachList` (a ring for a flip chain) to learn the back buffer's handle,
  or the retarget silently fails and every other fullscreen frame is drawn into
  the front buffer.
- **An NT Direct3D texture's `DD_SURFACE_LOCAL` does not carry
  `DDRAWISURF_HASPIXELFORMAT`** although `ddpfSurface` is filled in. A driver
  that trusts the flag refuses every texture and draws the diffuse colour.
- The TMU addresses a texture as a mipmap whose LOD 0 is 256 wide: a 64x64
  texture's `texBaseAddr` is its address minus 160 KB.

### 2026-09-26 - A Voodoo3 you can wedge for free: 86Box, and what it found in vcr-kmd

Lane: **clean-room** (retro-agent `voodoo-cleanroom/vcr-kmd`, `tools/86box/`).
86Box v6.0 emulates a real **Voodoo3 3000 AGP** (and Banshee, Voodoo 1/2 - no
VSA-100) register for register: video processor, 2D engine, command FIFO, 3D.
With the XP build VM's disk on its ASUS P3B-F our driver's Voodoo paths run
with no card in any box, and a wedge costs a script restart. **XP ships its
own Voodoo3 driver** (`3dfxvs2k.inf`, 5.1.2001.0) and binds it on first boot:
that is a DirectDraw + Direct3D reference on the same emulated card (d3dprobe
render 26/26; ddlab blt 77.6 Mpix/s). It turns DirectDraw off entirely at 24 bpp.

What the bed's labs (gdilab, ddlab, d3dprobe - all self-checking) caught:

- **Vertical retrace is `status[6]` CLEAR**, not set (Glide `grSstVRetraceOn`
  returns `(status & SST_VRETRACE) == 0`). vcr-kmd had it inverted -
  `WaitForVerticalBlank` waited for the END of the blank. Real on silicon.
- **A 2D RECTFILL fills from the SOURCE operand** (colorFore); PATCOPY (0xF0)
  fills from the pattern registers. Fill = SRCCOPY. A source colour key takes
  its ROP from the `rop` register, byte 1 (0xAA = keep the destination).
- **Sync = busy clear AND the PCI FIFO drained.** 86Box's status busy bit does
  not count 2D writes still queued in its FIFO; only `status[4:0]` shows them,
  so a busy-only wait let the CPU read pixels a queued copy had not written yet.
- **A DirectDraw flip is pending until the next retrace** - answer
  WASSTILLDRAWING until then, or the app draws into the visible buffer.
- Setup traps: `-smp 2` QEMU installs need the UP ACPI kernel+HAL (`boot.ini
  /kernel= /hal=`) on this one-CPU board, PIIX4 IDE (8086:7111) must be in the
  critical device database, the BIOS halts without a floppy drive configured,
  and Xvfb depth 24 packs 3 bytes a pixel (an `xwd` decoded as 32-bit turns
  everything, 86Box's own toolbar included, into rainbow columns).

### 2026-09-26 - XP DirectDraw HAL traps (vcr-kmd, proven in the QEMU test bed)

Lane: **clean-room** (retro-agent `voodoo-cleanroom/vcr-kmd/display/vcrdd_ddraw.c`).
Every one of these fails SILENTLY: the application just gets `DDCAPS_NOHARDWARE`
and the HEL (surfaces in system memory, **the primary not lockable at all** -
`DDERR_CANTLOCKSURFACE`), with nothing in any log.

- **Never set `DDCAPS_GDI` in the HAL's core caps.** XP probes the HAL at every
  PDEV (DrvGetDirectDrawInfo x2, DrvEnableDirectDraw, ten DdGetDriverInfo
  queries) and then calls DrvDisableDirectDraw - and no DirectDrawCreate ever
  re-enables it. Found by bisection against VirtualBox's minimal HAL; XP's own
  Cirrus driver reports `BLT | READSCANLINE | BLTCOLORFILL` (0x04020040).
  `GCAPS_DIRECTDRAW` in the DEVINFO is required as well.
- **Blt gets its raster op as `0x00CC0000`**, not GDI's `SRCCOPY` (0x00CC0020).
  Compare the ROP byte. A HAL that claims `DDCAPS_BLT` and declines a blit gets
  the application `E_NOTIMPL` - there is no HEL fallback for that case.
- `EngModifySurface(..., MS_NOTSYSTEMMEMORY, ...)` fails unless the surface
  hooks something; the working shape (DDK samples, VirtualBox XPDM) is an
  opaque device surface with the GDI calls hooked and punted to the DIB engine.
- A driver that reports a monitor child is polled with
  `IOCTL_VIDEO_GET_CHILD_STATE`; answer `VIDEO_CHILD_ACTIVE`.
- **Test with a control.** XP's inbox Cirrus driver in the same VM
  (`-vga cirrus`) gave a working HAL first time with the same test program
  (`ddlab.exe`), which is what proved the environment and the tool were sound
  and the fault was ours.

### 2026-09-26 - vcr-kmd on the V5 6000: the whole stack is ours, four chips included - and what that took

Lane: **clean-room** (retro-agent `voodoo-cleanroom/vcr-kmd/`, our miniport +
display DLL under our ICD 0.1.75 + our h5 Glide). Details and numbers:
`vcr-kmd/README.md` "Status".

- **The desktop must not sit in Glide's command FIFO.** VSA-100 Glide puts its
  FIFO at 96 KB .. ~1116 KB of video memory; a desktop at 1 MB was repainted
  into the live command stream after a game's mode switch and the engine hung
  (status 0xA5F). The vendor puts the desktop at the TOP of memory; so do we.
- **The BIOS leaves the master in its power-up PCI decode** (cfgPciDecode 0x10:
  128 MB / 256 MB). Glide's GPL dos_mode.c and the vendor narrow it to 0x45
  (32 MB / 64 MB / 256 B); left wide, the first Glide run hung.
- **A game killed mid-frame leaves the 3D engine busy** and every later Glide
  open fails; a mode set that finds the chip busy must reset the engine
  (miscInit0 GRX/FBI-FIFO/2D + miscInit1 CMDSTREAM; video and memory timing
  untouched): 0xA5F -> 0x5F, desktop intact.
- **A `CDS_FULLSCREEN` mode reverts when the process that set it exits** -
  switch, draw and read back in ONE process, or the test measures the desktop
  mode (our early VM "110/110" GDI passes did exactly that).
- **The vendor programs the V5 6000's external clock for SLI**: HiNT bridge
  (3388:0021) config 0xC4 goes 0x00111101 -> 0x00222201. It is an ICS307-style
  24-bit serial synthesizer (target = master pixel clock / 4); ours sends the
  same word and leaves the same GPIO state. Below ~5.5 MHz (doublescan
  320x240/400x300) the part cannot follow - Glide and we send the nearest.
- **The slaves live INSIDE the master's BAR windows** (BAR0 + 32 MB x chip,
  BAR1 + 64 MB): PnP sized those windows at the power-up decode, so after
  narrowing, the rest is routed by the bridge and mappable like any claimed
  range. The HAL still cannot see fn 1-3 (raw 0xCF8 cycles).
- **METHOD_BUFFERED IOCTLs share ONE buffer for input and output.** Zeroing the
  answer before reading the request turned Glide's 4-chip enable into a
  disable; Quake II then ran on the master alone and nothing reported it.
- **With SLI enabled our config space equals AmigaMerlin 3.1-R11's** on all
  four chips + the bridge. Vendor details worth knowing: slaves keep their own
  miscInit1 straps (chips 2-3 bit 28); slave vidPixelBufThold stays 0x10410
  whatever Glide writes on the master; pciInit0 PCI FIFO low threshold 10
  (BIOS 8) and bit 11 (chip I/O decode OFF - we cannot copy that one, our VGA
  access is through the I/O BAR); the vendor leaves slave miscInit0 at 0
  (dos_mode.c copies the master's Y origin).
- **Quake II single-pass, 4 chips, our kernel vs AmigaMerlin's: parity** -
  201.3 / 201.5 fps at 640x480, 98.2 / 98.6 at 1600x1200 (refresh pinned to
  60 Hz). **Unpinned, the refresh decides fill-bound numbers**: our ICD asks
  for the highest refresh listed; the vendor lists what the monitor's EDID
  allows (1600x1200 up to 70 Hz on `.124`) and ran 60, ours listed 85 and ran
  75 - 25 % more scanout bandwidth out of every chip, 4-5 % fps. **Compare
  kernels only at the same refresh**, and filter modes by EDID.

### 2026-09-25 - vcr-kmd (our own XP kernel driver pair, retro-agent `voodoo-cleanroom/vcr-kmd/`): what the V5 6000 and XP taught us before it touched the card

**Note the stale header above: `.124` is a Voodoo 5 6000 box and XP is on C:
now** (re-imaged; there is no D:). An UPLOAD to `D:\...` answers without error
and lands nowhere - verify with DIRLIST.

- **The VSA-100's VGA registers do NOT read back through the MMIO alias**
  (IO-register offsets 0xB0-0xDF of memBase0): CRTC reads return 0, offset
  0xCC returns the `status` byte. Glide's own cinit reaches VGA through the
  I/O BAR for this reason; so does our miniport. User mode cannot see the CRTC
  at all - `vcrprobe.sys` (loaded on the fly) exists for golden captures.
- **`VideoPortGetBusData` cannot reach the V5's slave chips.** For a PnP
  device videoprt substitutes the adapter's own slot, and chips 1-3 are PCI
  functions 1-3 that PnP never enumerated (no multifunction bit: `.124`'s
  `Enum\PCI` has ONE `VEN_121A` instance, bus 3 dev 0 fn 0, behind the HiNT
  bridge at bus 2 dev 0). Use `HalGetBusDataByOffset`.
- **Vendor (AmigaMerlin 3.1-R11) golden registers**, 123 modes captured through
  its own HWCEXT mapping: no 2X mode up to 189 MHz (dacMode 0 at
  1600x1200@70 - its source switches above 262 MHz; tdfxfb's max/2 = 175 MHz
  rule would differ); vgaInit0 0x1140; CLUT bank 0 at every depth, not
  bypassed; vidPixelBufThold 0x10410; tiled desktop at the top of video memory
  with a hardware cursor. `.124`'s monitor caps 1600x1200 at 70 Hz (the mode
  list is EDID-filtered). File: `vcr-kmd/golden/amigamerlin-3.1-r11_192.168.1.124.json`.
- **mingw's `libntoskrnl.a` exports ~700 names XP SP3 does not (memcmp among
  them)**: a driver importing one links and then fails to load at boot. Check
  every import against the real XP export tables (`vcr-kmd/tools/check_imports.py`).
- **Forcing a crash dump in QEMU**: `CrashOnCtrlScroll` needs right-Ctrl HELD
  across both ScrollLock presses - two `sendkey ctrl_r-scroll_lock` chords do
  nothing; ONE `sendkey ctrl_r-scroll_lock-scroll_lock 500` bugchecks 0xE2.
- **A kernel dump exceeds the agent's 32 MB DOWNLOAD frame** (40 MB for a 1 GB
  VM): read it on the box (`vcrctl dump` scans for the recorder's magic).






### 2026-09-26 - A dead CMOS battery during setup + the agent's clockfix = a box one reboot from the XP activation lockout

The Dell Dimension 4600 (`.110`) installed with its clock at **2004-02-21**, so
XP started its 30-day activation grace in 2004 (`wmic os get InstallDate`). At
first logon agent 1.85.1's clockfix set the clock to 2026 from the NAS, and
`wmic path Win32_WindowsProductActivation get /value` read
**`ActivationRequired=1, RemainingGracePeriod=0`**. The Winlogon flag LICSTATUS
reported said "not present". Only `safe-reboot.py`'s `wpabaln.exe` check refused
the reboot that would have locked it. Fixed in agent **1.85.2**: clockfix asks WMI
and will not move an unactivated XP clock past its grace. LICSTATUS reports the
WMI verdict, and safe-reboot.py refuses on it. **Trust WMI, not the Winlogon flag.**

Activated remotely with the operator's approval, while it was still logged in.
On XP SP3 the class's methods are `GetInstallationID` and
**`ActivateOffline(ConfirmationID)`**. `SetConfirmationID`, which the docs name,
does not exist on this build ("Object doesn't support this property or method").
`wmic path … call GetInstallationID` fails with 0x8004102f, because it is an
instance method, so drive the class from VBScript under `cscript`. The Confirmation
ID comes from the private xp-activation skill.

### 2026-09-26 - Sound driver "installed - device working", no wave device: the kernel audio stack was never registered

SoundMAX on the same Dell. `waveOutGetNumDevs()` was 0 across a reboot, and
`sysaudio.sys`, `kmixer.sys` and `wdmaud.sys` were absent. The card INF's
`Needs=WDMAUDIO.Registration` queues `rundll32 streamci.dll,StreamingDeviceSetup …`
in HKLM RunOnce. RunOnce was empty and `Services\swenum\Devices` had none of
the entries, so they were consumed without running; what consumed them is
unproven. Running the box's own `wdmaudio.inf` `[DeviceRegistration]` commands
installed 8 `SW\{…}` devices, and the wave device appeared with no reboot.
Agent 1.85.2 does this at startup, bounded, and reports it.

### 2026-09-26 - A held Intel Boot Agent must be ANSWERED, not ignored

With the second PXE server gone, our server's silence made the Dell's Intel Boot
Agent loop on DHCP forever. `localboot_macs` answers it with a PXE menu whose
single item is type 0 ("boot from local disk"), with prompt timeout 0.
Verified at 11:03:54: the held reboot went straight to the disk with no F12.

### 2026-09-25 - "txtsetup.sif is corrupt or missing, status 21" was a SECOND PXE server (corrects an earlier entry)

A Dell Dimension 4600 PXE-installed three times. Text mode finished every time,
and every time the box rebooted it showed this error. The earlier version of this
entry said the loader on the DISK caused it. **That was wrong.** Status 21 is
setupldr's `NetOpen` failing a TFTP read; a disk-booted setupldr gives 14.

When our server correctly HELD the Dell so it would boot its disk, a stale copy
of our own `pxe_server.py` answered instead. It is the `RetroPXE` task on
whitebeast (`.249`), left scheduled since before the 2026-08-24 move to
`.132`. Its `winnt.sif` names the retired `XPSP3-PXE` tree. Whitebeast's own
log shows an OFFER at the same second as each of our HOLDs.

"Do not run two PXE hosts" was only a README sentence. Now it is checked:
`scripts/pxe/pxe_rogue.py`, and `pxe_server.py` probes at startup and every 10
minutes (retro-agent `b3e4acf`). The Windows copy also could never arm a hold,
because it had no `/proc/net/arp`.

The `inject-massstorage.py` `&CC_` fix (`5dbdebe`) was a real misbinding
(IDE-mode ICH5 was bound to `iaStor2`), but it was not this failure.

### 2026-09-25 - A freshly imaged XP box never got its display/audio drivers, and then lost C:\D (agent <= 1.85.0)

Found while PXE-imaging a Dell Dimension 4600 (865G + ICH5). The agent's
first-logon installer (`gs_install_missing_drivers`) and the reclaim guard
(`gs_devices_unconfigured`) both searched `C:\D` for only a device's FIRST
hardware id, `...&SUBSYS_xxxx&REV_02`, which no INF names. So nothing was ever
installed, and the guard then **deleted `C:\D`** from under exactly the devices
it served. It went unnoticed because the installer was never tested on a device
it could serve. Fixed in agent **1.85.1** (retro-agent `f949430`,
`agent/shared/drvmatch.h`). Things that cost time and must not be re-learned:
- **DriverPacks INFs lie to a text search.** Ids sit in `;` comments,
  `ExcludeFromSelect`, `[*.PosDup]`, AddReg strings and models sections XP x86
  never reads. A match-anywhere fix resolved ~600 ids to INFs that cannot serve
  them. Parse the model lines that `[Manufacturer]` points XP at, and let
  SetupAPI confirm (`SetupDiBuildDriverInfoList` + `DI_ENUMSINGLEINF`).
- **The image is missing whole driver payloads.** `scripts/pxe/inject-drivers.sh`
  copies only each INF directory's top-level files. That leaves 46 INFs with no
  `.sys` at all: every ATI display INF (`B136646\`), Creative, USB 3.0 and FTDI.
- **Forcing an install is interactive on XP unless you say otherwise.**
  `UpdateDriverForPlugAndPlayDevices` needs `INSTALLFLAG_NONINTERACTIVE` (0x4).
  XP SP3 newdev honours it, and `SetupSetNonInteractiveMode` alone does not stop
  newdev's wizard. DriverPacks' edits break catalogs (`I015\ialmnt5.inf` is
  unsigned), so a non-interactive install also needs driver-signing policy Ignore.

### 2026-09-25 - The EP-8RDA+ hang is not the missing /sb, and the board is NOT blind

The vetted `/sb` recovery floppy (`provisioning/bios-recovery/recovery.img`,
AWDFLASH 8.24G) was written and read-back-verified, and it hung at
**Programming Flash Memory** in exactly the same place as the ad-hoc 8.24F
disk. So the missing `/sb` explains neither hang. It is still the right switch
- it is why a retry is possible at all - but it is not the fault.

**The operator can READ that message, which means the board has video.** A
blind bootblock recovery shows nothing on screen; the whole disk is built
around that. If awdflash's UI is up, the main BIOS is initialising the graphics
card and the machine POSTs - this is an ordinary flash that will not write, not
a bootblock rescue, and the two have different next steps. The "no video at
all" framing from 2026-09-13 no longer describes the machine.

Two consequences, both cheap:
- **EPoX's nForce2 BIOS has a `Flash BIOS Protection` item.** Enabled, the
  chipset refuses the write and the flasher just sits there - the exact
  symptom. If the board reaches setup, check it before flashing again.
- **awdflash has no verbose mode and no log**, so a hang there yields one fact:
  it hung. `provisioning/bios-recovery/build-flashrom-diag.sh` now builds
  `frdiag.img` with **flashrom 1.2 (DOS/DJGPP)**, which names the chipset and
  the flash part and writes its verbose log *to the floppy* - an answer that
  comes back even from a machine nobody can read. Probes are automatic and
  read-only; the write is a `FLASH` a human types after seeing the chip get
  identified. Boot-proven in QEMU first.

### 2026-09-24 - An ad-hoc EP-8RDA+ flash floppy hung the board; the vetted one was already in the repo

A chat request to "format the floppy and load the BIOS image for the EP-8RDA+"
was answered by building a flash floppy from scratch - FreeDOS 1.3 + AWDFLASH
**8.24F** + `8rda4729.bin`, flashing with `/Py /Sy /CC /CD /CP /R`. It booted,
it was QEMU-tested, it was written and read-back-verified, and **the board hung
at *Programming Flash Memory*.**

`retro-agent/provisioning/bios-recovery/` has held a fully reasoned recovery
floppy for that exact board since 2026-09-16 - same BIOS image, same md5 -
differing only in the switches, and the difference is the whole point:

* **`/sb` (Skip BootBlock programming) was missing.** awdflash runs *out of the
  boot block*; leaving it writable means a hang mid-flash can take the only
  recovery path with it. With `/sb` the same hang is simply retried.
* `8.24G` not `8.24F` - nForce-MAC aware, SST 49LF020 in its chip table.
* `/sn` not `/Sy` - a backup written to floppy is worthless here and is one
  more thing that can fail.

**The finding is not about BIOS flashing.** Neither the fleetbook nor a
`grep -ril 8rda` was run before building, and both would have found the prior
work in seconds. Hard-won reasoning in this repo is only worth what the next
session's *search* is worth. Search before you build, especially when the task
sounds simple enough not to need it.


## 2026-09-25 (dawn) - V5 6000: "cfg 2 vs cfg 5" is a BOOT effect, not a Glide one; Quake II single-pass +64 % over AmigaMerlin
- **2026-12-15 - DirectX 6.1's DXSETUP.EXE has no /silent, and its silent mode REBOOTS: run DXCORE.EXE instead.** Proven in a W98BUILD disk copy with the registry Version lowered to 5.2: `DXSETUP.EXE /silent` exits -1 in a second and installs nothing. The exe compares its whole command line (lstrcmpiA) against `install` / `reinstall` (DirectSetup flags 0x10018 / 0x10098: the runtime PLUS Microsoft's display and sound drivers - the redist's DRIVERS folder carries Cirrus and SB16 drivers, .243's exact hardware), `restore` and `unattendedcore`. `unattendedcore` = `DirectXSetupA(NULL, NULL, 0x40010000)`, runtime only, no UI; it installed 6.1 in under 15 s and then, on DirectSetup's 'restart needed' (1), called `ExitWindowsEx(EWX_REBOOT)` - the VM started shutting down mid-GAMESYNC. Our `agent/tools/dxcore.c` (retro-agent) makes the same call with a no-UI callback (never yes to a driver or a restart) and exits: dx_installed=1, dx_reboot_pending=true, no shutdown, display/sound/DirectX files byte-identical. `_redist/DirectX61/redist.txt` now runs `DIRECTX\DXCORE.EXE`. Lesson: before trusting an installer switch, read what the exe actually compares its command line to - a switch the binary never mentions is not 'unverified', it is absent.
- **2026-12-15 - DirectX for 9x titles: Half-Life wants 6.1, Win98 SE already ships 6.1a (4.06.03.0518).** A DirectX redist must never come from a 1997-99 game installer. The Half-Life GOTY disc carries DirectX **7** (4.07.00.0700), not 6. The only DX6 redist on the share is the NHL 2000 disc's `DIRECTX6` (6.1, 4.06.02.0436), now staged as `Games-Library/_redist/DirectX61`. Agent 1.103.0 runs it from `requires.json` `min_directx`/`directx_redist` only below the floor (`agent/shared/dxprereq.h`). Its DXSETUP holds no "silent" string anywhere, so `/silent` is UNPROVEN: test it in a W98BUILD disk copy with the registry Version lowered before trusting it.

- **SSTH3_SLI_AA_CONFIGURATION 2 and 5 are the same case in Glide** (gpci.c
  `default:` - all chips SLI, no AA; the Dual/Quad names are 3dfx Tools' per-board
  labels). Our h5 Glide logs `SLI_AA_REQUEST chips=4 sliEn=1` at both. Same-boot
  test on the cfg 5 boot, clean-room stack, Quake III 1600x1200x16: Glide told 2
  or 5 -> 77.6 fps in four alternating runs; the cfg 2 BOOT -> 69.6. The value
  acts at boot on the display driver's side. With AmigaMerlin's Glide the cfg 2
  boot is faster (87.0 vs 78.7), with ours slower - two Glides, the same two boot
  states. Next: diff the miniport's registry/escape state between the two boots.
- Clean-room ICD 0.1.75 makes Quake II single-pass (GL_SGIS_multitexture) the
  default: all ours, four chips, 98.6 fps at 1600x1200 vs AmigaMerlin's own ICD
  60.1; one chip +63..71 % over two-pass at every resolution. Full table:
  retro-agent voodoo-cleanroom/README.md 13.3.

## 2026-09-25 (early) - V5 6000 clean-room lane: four chips on our Glide; Quake II's single-pass wall named; RtCW has a hidden Wicked3D switch

Clean-room lane (voodoo-cleanroom ICD 0.1.67-0.1.74 + our h5 Glide fork), `.124`.
Detail: retro-agent `voodoo-cleanroom/CHANGELOG.md`, README 13.3.

- **Four chips work on our own h5 Glide.** First `grSstWinOpen` at cfg 5:
  `SLI_AA_REQUEST(open) retVal=1 resStatus=1 chips=4 sliEn=1 nlines=8 analog=1`;
  the all-ours Q2/Q3 cfg 5 matrix completed with no failed cell, level with our
  ICD over AmigaMerlin's Glide. A real Quake II frame reads back through the LFB
  under SLI.
- **Quake II single-pass (GL_SGIS_multitexture) was 4x slower than two-pass - and
  the cause was three things in OUR ICD, not Quake II** (0.1.58 had concluded
  the opposite). An in-ICD EIP sampler (RETROGL_PROF) named each: (1)
  glTexSubImage2D re-sent the whole mip level per lit surface (55 % CPU); (2) the
  SGIS unit-select shim called XP msvcrt's locale-aware `getenv` twice per
  surface (~27 %); (3) glActiveTexture/glClientActiveTexture flushed vertices on
  every unit switch. 50.8 -> 197.5 fps at 640x480, 49.3 -> 176.3 at 1024x768.
  **Lesson: counters only see what they were placed around; a sampler sees
  everything.** Symbolize stripped XP system DLLs from their EXPORT tables -
  that turned "17 % msvcrt" into "getenv".
- **3dfx's `grTexDownloadMipMapLevelPartialRowExt` aligns `min_s` with `&= 8/4/2`**
  (keeps one bit; meant `&= ~7/~3/~1`): a 32-bit row patch at s=16 is sent from
  s=0. Fixed in our fork and advertised as `RETRO3DFX_PARTIALROW`; the ICD uses
  sub-row uploads only when a Glide says it is fixed. Any retail Glide derived
  from the 3dfx source may carry the same bug.
- **RtCW 1.4 on a 3dfx card ignores `r_glDriver`.** `GLW_StartOpenGL`
  (WolfMP.exe 0x477ff6): while `r_glIgnoreWicked3D` (default 0, ARCHIVE|LATCH) is
  0 and a 3dfx card is found, it loads `gl/openglv5.dll` (then `openglv3`) and
  `Cvar_Set`s `r_glDriver` to it; with 1 it forces `opengl32`, i.e. the SYSTEM
  ICD. So every RtCW row "on" the AmigaMerlin ICD or our game-local ICD ran on
  Wicked3D (the runner's GL_VENDOR read-back caught and relabelled the published
  ones; the clean-room CSV's `opengl-cleanroom-0.1.61` RtCW rows are mislabelled).
  To bench an ICD in RtCW: `+set r_glIgnoreWicked3D 1` and make it the system
  ICD (`OpenGLDrivers\3dfx\DLL`).
- **Clipped-path triangle batching: pixel-identical and worth nothing** - Quake
  III's geometry already goes through the batched unclipped path; reverted.
  `icd_frame_compare.py` (screenshot the timedemo's last frame per variant and
  diff) is the reusable part: every change above was proven pixel-identical.
- `.124` auto-updated its agent to 1.85.0 mid-cell (another session published
  it); the restart reads as "agent died" to the runner. Check SYSINFO
  agent_version before calling it a crash.

## 2026-09-25 (night) - V5 6000, clean-room lane: the grGlideInit "hang" was a hidden dialog; Quake II never quit; a 64-bit host breaks Glide's asm

Clean-room lane (voodoo-cleanroom ICD 0.1.67/0.1.68 + our h5 Glide fork), `.124`.
Full detail: retro-agent `voodoo-cleanroom/CHANGELOG.md` 0.1.67/0.1.68, README 13.3.

- **The intermittent Quake III "hang in grGlideInit" on our h5 Glide was not a
  hang.** A noninvasive `ntsd -pv` stack taken before the kill put the only thread
  in `USER32!MessageBoxA` <- `glide3x!_grErrorDefaultCallback`, the text in
  minihwc's `errorString`: Glide had REFUSED a stale board mapping (our
  `hwcValidateMappings`) and reported it the 3dfx way, a `MessageBox(NULL, ...)`
  behind the game's fullscreen window. **Any "hang at GL init" on a Glide stack
  deserves a stack before a theory** - ntsd ships with XP; log via
  `_NT_DEBUG_LOG_FILE_OPEN`, commands via `-c "$<file"`, attach with `-pv` so
  `q` resumes rather than kills.
- **The stale slots were made by the benchmark runner.** Every Quake II cell had
  ended in a force-kill: retail 3.20 `SV_Map` clears `nextserver` for a map name
  without `+`, so `set nextserver "killserver; quit"` placed BEFORE `demomap` was
  wiped by the demomap itself; Quake II printed the fps line and sat at the
  console; `WM_CLOSE` does not quit it; the runner force-killed it 10 s later. A
  force-killed Glide process never sends `HWCEXT_UNMAP_MEMORY`, and the display
  driver (keyed on PID alone) hands its dead mapping to the next process with
  that PID. Set `nextserver` AFTER `demomap` (SV_Map defers the rest of the
  buffer). Verified: Quake II exits by itself, `UNMAP9x ... retVal=1`.
- **Glide's default error callback cannot be overridden before `grGlideInit`:**
  `_GlideInitEnvironment` reinstalls it unconditionally ("dBorca - play safe").
  Our fork keeps a caller's callback; the ICD installs a cdecl one
  (`GrErrorCallbackFnc_t` has NO `FX_CALL`) that logs and returns.
- **A 64-bit build host silently breaks every Glide asm path.** `fxgasm.c` prints
  GC struct offsets by being RUN; cross-built on x86-64 Linux it runs 64-bit and
  all 50 offsets are wrong (`kTriProcOffset` 0x95c0 vs 0x9558). The C-trisetup
  build never reads them, which is why it went unseen. Derive them with the
  target compiler instead (`fxgasm_cross.sh`, asm-offsets technique) - verified
  identical to fxgasm.exe run on the box. Mesa's `x86/matypes.h` has the same
  shape but ships pre-generated 32-bit, and the asm uses only `V4F_*`/`MATRIX_INV`.
- **Glide's asm triangle setup is worth ~1.7 %, not a step change:** interleaved A/B
  at 320x240 (CPU-bound on one chip): Quake II 221.9/223.0 -> 225.5/227.0, Quake
  III 133.2/133.4 -> 133.8/134.0. The ICD's new sampler (`RETROGL_PROF`) on Quake
  III: game 47 %, ICD 20 %, Glide 17 %, spread thin.
- **Something on the dev host ran `GAMESYNC RESET`+`START` on `.124` mid-benchmark**
  (00:43, from 192.168.1.132, not the two busy retro-agent sessions). A 53 GB
  library walk during a timed run skews it - check `GAMESYNC STATUS` before
  trusting a number.

## 2026-09-25 - .243 Voodoo 2 benchmarks: GLQuake 46.5 fps, Quake II 24.9 fps - both CPU-bound on the P166

Host 3 (P166 P54C, 127 MB, Win98 SE, Voodoo 2 12 MB, 3dfx 3.02.02, Quake II
3.20 `3dfxgl.dll` MiniGL). Full tables: `retro-agent/docs/voodoo2-243-benchmarks.md`;
rows in the V5 6000 CSV format under the v56k-bench results folder.

- **GLQuake demo1 46.5 fps @640x480x16, 44.6 @800x600** (demo3 44.5). Only ~4%
  for 800x600: the CPU is the limit, not the card.
- **Quake II 3.20 demo1 24.9 @640x480, 25.5 @800x600** - flat, as on the V5 6000.
- **GLQuake refuses 512x384** ("Specified video mode not available"): it only
  offers modes the 2D card enumerates; the Cirrus 5436 has none there.
- **Quake II's demo1 ends with its own level change** (to base2), which
  overrides a harness `nextserver "killserver; quit"` - the score is printed
  first, but the game has to be closed by other means.
- **The local chat client cost ~8%** (43.3 vs 47.1 fps) with agent 1.84.2's
  1-second chat polls; agent 1.85.0 parks them.
- Quake II reached this box as a new staged title, `Quake2Win9x` (base game,
  COMMAND.COM launchers); verified in-game on the Voodoo from its desktop shortcut.

## 2026-09-25 - .243's Voodoo 2 after the fix: the boot now finds it; the card LEFT .171; Hexen II joins Quake

- **After the first successful install, a cold boot enumerated the card by
  itself.** The 2026-09-25 reboot's log shows the agent's startup PCI rescue
  finding all 5 installed devices present 50 s after boot (`nothing to do`).
  One boot, so treat it as likely (the BIOS's ESCD probably now carries the
  resources Windows assigned), not proven; the rescue stays as the safety net
  and agent 1.85.0 records each boot's outcome in `PciRescueBoot`.
- **This is the card that was in `.171`.** `.171`'s `Enum\PCI` has no
  `VEN_121A` key at all and a GeForce FX 5500 drives it. Real Glide silicon on
  the fleet: `.243`'s Voodoo 2 and `.143`'s V5 5500.
- **Hexen II has a Voodoo launcher** on Quake's pattern: `VOODOO\GLH2.EXE`
  beside the same Quake II 3.20 3dfx MiniGL, 640x480x16, gated on the agent's
  `glide` capability. glh2 imports 50 GL entry points and the MiniGL exports
  all of them. glh2's two `cmov` disassembly hits are switch jump tables inside
  `.text` (repeating `xx yy 44 00` addresses), not code, so it is P54C-safe.
- **DOS Glide is installed:** the kit's INF put `GLIDE2X.OVL` in `C:\WINDOWS`
  (on the DOS PATH). No staged DOS Glide title fits `.243` yet: Carmageddon 1's
  3dfx build needs its 660 MB tree plus a CD image, and real DOS has no image
  mounter staged. A cold DOS boot would also still face the BIOS leaving BAR0 0
  if the ESCD does not hold it; "Restart in MS-DOS mode" keeps Windows' setup.

## 2026-09-24 - .243 (Win98 SE, P54C 165, 430HX): the Voodoo 2 answers but the boot never configures it

**A Voodoo 2 that works in another PC looked absent on .243 for a whole night.
It was answering on the PCI bus the entire time.** A read-only ring-3 config
probe (`pci9x`, mechanism #1) found `121A:0002` rev 02 at **00:03.0** with
**command 0000 and BAR0 0**: the BIOS leaves it unconfigured and Win98's
boot-time enumeration creates no devnode, so HKLM\Enum\PCI and the live
HKEY_DYN_DATA tree both show nothing. On the one boot where Windows did see it,
the new-hardware wizard appeared and the never-installed key was later deleted
(its freed records are still in SYSTEM.DAT, BAR0 0x41000000 in a LogConfig).

- **Glide on such a card is a hard crash, not "no 3D".** Glide finds boards by
  scanning config space itself, sets memory decode, and maps BAR0: with BAR0 0
  that is over system RAM. Loading glide2x.dll + grSstQueryBoards took .243 down.
- **`CM_Reenumerate_DevNode` on the PCI bus (cfgmgr32, from user mode) finds
  it at once.** Windows installed the driver silently (3.02.02 kit, see below),
  assigned **BAR0 0x09000000** with decode on, and gave it a devnode with
  problem 0. Agent **1.83.0** does this at every Win9x startup when an installed
  PCI device has no devnode (`PCIRESCAN` on demand). (Update 2026-09-25: the
  next cold boot found the card without it - see the entry above.)
- **Silent Win98 install recipe:** files at `SourcePath` (set to
  `C:\WINDOWS\OPTIONS\CABS\`; it was a non-existent `D:\WIN98\`), the INF in
  `C:\WINDOWS\INF` itself (INF\OTHER alone was not indexed: the rebuilt
  DRVIDX.BIN kept its old size), DRVIDX/DRVDATA deleted, Class\MEDIA
  `SilentInstall=1`. The 3dfx INF had to lose its `Reboot` and its 1997
  MSVCRT/RICHED20 copies (Win98 SE's are newer, which means a keep-newer-file
  prompt). Kit: share `Files\Drivers\3DFX\Win9x\voodoo2-30202-fleet\`.
- **Result:** GLQuake with the Quake II 3.20 3dfx MiniGL (no P6 instructions, no
  MMX: safe on a P54C) renders on the Voodoo 2 at 640x480x16, `timedemo demo1`
  **42.3 fps**. Keep the MiniGL in a per-box `VOODOO\` folder with `-basedir ..`;
  a game-local opengl32.dll in a shared tree hijacks GL on every NVIDIA box.
- The chipset is **430HX + PIIX3** (Compaq EPP BIOS 1.1, 04/25/97), not 430FX.
  The CMOS battery is dead (the clock resets to 1980-01-04 at every power-off).
  Both unattended Win98 restarts of this box hung (2026-08-31, 2026-09-24).
- Evidence and tools (parser, pci9x, reenum9x, regdump9x, wintext9x):
  `retro-agent/.claude/evidence-243/` (host only). Fleetbook recipe #82.

## 2026-09-24 (late) - The "dead board mapping" is PID reuse after a force-kill; the 09-04 freeze never reached board open; .124's clock resets on a power cycle

**Why AmigaMerlin's `grGlideInit` intermittently faults on a dead mapping.** The
vintage 3dfx W2K display driver (which AmigaMerlin descends from) keys every
Glide per-process record on the **PID alone** (`HWCEXT.C` ~430-455, 814-825).
It frees a record only when that process sends `HWCEXT_UNMAP_MEMORY` /
`RELEASECONTEXT`, and it has no process-death cleanup (no
`PsSetCreateProcessNotifyRoutine`, grepped case-insensitively). A Glide process
killed with `TerminateProcess` never runs glide3x's `DLL_PROCESS_DETACH`, so its
slot stays in the driver. XP recycles PIDs: the next Glide process that gets
that PID is handed the dead process's non-zero, unmapped register base, and
`HWC_IO_LOAD(dramInit1)` faults. That matches every record: always "a launch
shortly after another Glide app", never twice in a row, and the benches were
`taskkill /f`-ing games. Fixes:
- `v56k_bench.py` and `cleanroom_smoke.py` close games with `WM_CLOSE` first
  and force only what is still alive (retro-agent `132e715`, `f9c25ae`).
- Our h5 Glide validates each mapping with `VirtualQuery` before the first MMIO
  (fork `215a9e7`).
- A hard kill mid-frame (SoF2 MP) also immediately preceded the 2026-09-24
  total wedge of `.124`.

**The 2026-09-04 freeze did not happen "at open".** That h5 build faulted in
`grSstSelect` inside `grGlideInit` (H1) and never reached `grSstWinOpen`. H1
alone has never taken a box down (h3 on the Voodoo 3, `.143`, `glideprobe` on
`.124`). What the freeze followed was the teardown: the second H1 fault, in
`DLL_PROCESS_DETACH`, skipped `UNMAP_MEMORY`, so the driver kept 4-chip
mappings while Quake II held a fullscreen mode. Corrected in the clean-room
README (retro-agent `6df28e4`).

**Good board mappings on the V5 6000 (AmigaMerlin 3.1-R11, measured through
the new opt-in `RETRO_GLIDE_MAPLOG`):**
- register window 128 MB, frame buffer 256 MB, 4 KB per slave register page;
- all `MEM_COMMIT` + `MEM_MAPPED` with `AllocationBase` equal to the address;
- the same VAs in successive processes.

**Also from the same audit (fork `215a9e7`):**
- `hwcIdleHardwareWithTimeout` counted to 1e9 polls, reset only the master and
  then looped forever, on every open and close. It is now bounded (~2 s) and
  reports failure.
- `FX_GLIDE_NUM_CHIPS=2` on the 4-chip board sends an SLI request naming fewer
  chips than exist, a recorded box-killer. It is now accepted only as 1 or the
  real count.
- The H6 XP-escape fix had been dead code: `hwcEscape` was an `FxI16`, which
  truncated `0x13df3`. It is now 32-bit.

**`.124` came back from a power cycle at 1503 MHz** (100 MHz FSB, reported as an
"Athlon XP 1800+") instead of 2004 MHz, apparently a BIOS reset. CPU-bound
cells read about 20% low (Quake II 640x480 175 vs 215 fps) and nothing in a
row said why. The user restored 133 MHz. Bench rows now carry `cpu_mhz`.
**Check `HWPROFILE` cpu.mhz after every power cycle of this box.**

**ICD fixes found by running more titles on our system ICD:**
- ioquake3 hung inside `wglCreateContext`. `ntsd` showed our activation pump
  dispatching an endless `WM_PAINT` to SDL; bounded in 0.1.65.
- SiN Gold died of a stack overflow in an 80 KB Mesa span frame under a
  Quake II-engine texture upload; Mesa's heap `DEFARRAY` variant fixes it in
  0.1.66.

## 2026-09-24 (morning) - Our clean-room ICD is now also a Microsoft ICD: CS 1.6 and UT99 OpenGL run on it on the V5 6000

**Games that link the system `opengl32.dll` could never use our MesaFX ICD.**
`opengl32` is a KnownDLL on XP, so a game-local copy is ignored. Only engines
that load a GL library by name (Quake II `gl_driver`, Quake III `r_glDriver`)
reached it. voodoo-cleanroom **0.1.63** adds `fxicd.c`: the 17 `Drv*` entry
points Microsoft's `opengl32` uses, mapped onto the existing single-context `wgl*`
layer, plus the 336-entry dispatch table in Microsoft's order (Mesa's own
`drivers/windows/icd/icdlist.h`). Registered on `.124` as
`OpenGLDrivers\3dfx\DLL = retroicd.dll` (original `3dfxOGL.dll`; use `reg.exe`,
since the agent's `REGWRITE` splits on the space in "Windows NT"):

- **Counter-Strike 1.6 runs on it**: best-of-3 on one chip, 26.8 / 41.0 / 63.3 /
  93.1 / 126.3 fps, level with AmigaMerlin, and it completes the 1600x1200 cell
  that hangs AmigaMerlin. Microsoft's chooser picks our 32-bit format.
- **UT99 436 OpenGLDrv runs on it** (58.3 fps at 800x600, one chip). On
  AmigaMerlin's own ICD that renderer GPFs at init in
  `UOpenGlRenderDevice::SetRes`. 1600x1200 and 1024x768 still raise UT's
  "Critical Error"; not yet diagnosed.
- `C:\retrogl.log` prints `ICD: DrvValidateVersion ... (loaded as the system
  ICD)` when the registration took.

Also 0.1.64 (built, hardware check pending): `fxBestRefresh()` re-implemented.
The 0.1.34 monitor-max refresh fix had been lost from every source (bug I1), so
every fullscreen game ran at 60 Hz. Its native test had kept passing because
it mirrors the logic instead of reading the source; a new test reads the patch.

## 2026-09-24 - V5 6000 campaign: our clean-room ICD RUNS on the Voodoo 5; three harness faults that had been producing wrong numbers

**Our voodoo-cleanroom MesaFX ICD (0.1.61, retail-linked, game-local
`retrogl.dll` over AmigaMerlin's own `glide3x`) works on the V5 6000** (`.124`,
cfg 0 single chip). README I11 ("stops after the mode set on a V4/5",
measured on `.143` with a ~0.1.33 build) does NOT reproduce. Quake II, all
fill-bound, 1600x1200 -> 640x480: **14.8 / 24.5 / 38.7 / 61.5 / 90.6** vs
AmigaMerlin's own Mesa 6.3 ICD 14.5 / 22.7 / 37.1 / 57.2 / 81.5. Quake III is
level at fill-bound resolutions and 12% behind at the CPU-bound 640x480
(103.7 vs 117.9). Rows carry `api = opengl-cleanroom-0.1.61` in their own
results dir, never beside the AmigaMerlin rows.

**Every Quake II row the campaign had recorded ran at 640x480x16.** The staged
`baseq2\autoexec.cfg` sets `gl_driver "opengl32"` and execs `fleetres.cfg`
LAST, and that reset `gl_mode`, so the renderer restarted at the box's own
mode before the timedemo ran. "32-bit" rows passed `gl_bitdepth 0` (= the
16-bit desktop). The "flat, CPU-bound" Quake II and the "81.5 cap on one chip"
were both this. The log said so plainly (`...setting mode 9` then
`...setting mode 3`) and nothing read it. Fixed: the bench now writes the
run's own fleetres.cfg and REFUSES any row whose last `setting mode` / `MODE:`
line is not the asked mode (`wrong-mode`). That check immediately caught a
second fault: GAMESYNC had restored the library's V1/V2 MiniGL as the
game-local `3dfxgl.dll`, which drops a V5 to ref_soft at 320x240. Real Quake II
single chip: 14.5 / 22.7 / 37.1 / 57.2 / 81.5.

**CS 1.6 on `.124` is RAM-bound: the box has 255 MB.** `hl.exe` commits ~169 MB
against ~156 MB available, so the same cell reads 40 or 89 fps depending on
what the OS has trimmed. The box sat 97-100% idle throughout (wmic sampled),
and the game logs are identical but for the fps line. Best-of-3 per cell is
the honest number, and it must be published with the RAM next to it.

**AmigaMerlin's retail `glide3x` sometimes gets a dead board mapping in
`grGlideInit`** (`mov edi,[gc->ioRegs+0x1c]` with ioRegs unmapped;
`grTexDownloadMipMapLevelPartial+0x6526` in export-symbol terms). Seen on CS 1.6,
Quake II (ours and theirs) and Quake III, always on a launch shortly after
another Glide app, never twice in a row. The bench retries once and keeps the
failed row.

**RtCW cannot be pointed at another ICD by config.** `WolfMP.exe` carries
`gl/openglv3.dll` / `gl/openglv5.dll` itself and, on a Voodoo, loads
`system32\gl\openglv5.dll` whatever `r_glDriver` says, then logs "r_glDriver
will be changed upon restarting". That explains the 2026-09-16 "mechanism
not fully established" note. Every RtCW number is therefore the Wicked3D
wrapper's; its 1600x1200 is a deterministic crash in `openglv5!glReadPixels`.

**Unattended recovery now exists** for the V5 display wedge (SMB stays up):
ForceGuest=0 on `.124` + `safe-reboot.py --rpc` (net rpc shutdown, SMB1/NTLMv1)
+ `box-guardian.py` (retro-agent `8e8397e`). Proven: down 10 s after the call.

## 2026-09-23 (night) - CS 1.6 OpenGL "crash" on the V5 6000 is Mesa's SSE-exception probe, not the driver - `MESA_FORCE_SSE=1`

**Symptom:** CS 1.6 (build 4554, BCShield) from the desktop on `.124` (V5 6000,
AmigaMerlin 3.1-R11) dies before the first frame with *"hl.exe - Application
Error: The instruction at 0x035e8fa0 referenced memory at 0x035e8fa0"*. Every
route failed identically: MS `opengl32`, the gldrv slot, `Counter-Strike.exe`.
Software mode worked. WON Half-Life said "The selected OpenGL mode is not
supported by your video card" instead.

**Cause, caught under XP's own `ntsd`** (`_NT_DEBUG_LOG_FILE_OPEN` for the log;
XP's 5.1 ntsd has no `-logo`, and `-cf` does not work, so use `-c "$<file"`):
`3dfxOGL.dll` is **Mesa-based** (`fxMesaCreateContext`, `common_x86.c`). At
`wglCreateContext` it runs `_mesa_test_os_sse_exception_support`, which does
`stmxcsr; and ~0x200; ldmxcsr; divps xmm1, xmm0` with xmm0 = 0. The divide by
zero is deliberate: Mesa expects its `SetUnhandledExceptionFilter` hook to step
over the trap. An *unhandled* filter only runs if no SEH frame claims the
exception first. GoldSrc wraps video init in its own handler, so that handler
takes `c00002b5` (STATUS_FLOAT_MULTIPLE_TRAPS) and shuts the engine down.
`hw.dll` is unloaded while its subclassed window survives. Glide's DirectDraw
teardown then sends WM_WINDOWPOSCHANGED down the chain DDRAW -> 3dfxOGL ->
opengl32 -> freed `hw.dll` (0x035e8fa0), and that is the popup. Quake II/III
never hit this because they install no handler around GL init.

**Fix:** `set MESA_FORCE_SSE=1` before `hl.exe`. Mesa then skips only the OS
probe, and the SSE paths stay on (CPUID still gates them; `MESA_NO_SSE` would
turn them off and cost speed). Only a Mesa ICD reads the variable, so it is
inert on every other card. It is in the staged `CounterStrike16` launchers and
the bench's CS16 launch (retro-agent `c71127f`). Verified: the staged launcher
runs fullscreen 1024x768 with no popup, and a `cs16` timedemo completes.

**Generalises:** any game that puts its own exception handler around GL init
will die the same way on AmigaMerlin's ICD. So will **our MesaFX** (same
`common_x86.c`) on an SSE CPU. Try `MESA_FORCE_SSE=1` before anything else.
WON Half-Life (`HalfLife1` tree) still exits with the variable set, so that is
a separate fault and still open.

## 2026-09-23 (evening) - Watchdog proves itself on an agent death; RtCW 640x480/32 wedges AmigaMerlin like Quake III

cfg 2 sweep on `.124` (V5 6000, AmigaMerlin 3.1-R11). UT99 D3DDrv at 1280x960/32
killed the agent at 19:12 and the listener-aware `agentwd.cmd` had it back in
25 s; `v56k_sweep.py` rebooted and continued unattended. At 19:54 RtCW
(Wicked3D `openglv5.dll`) at 640x480/32 timed out and left the familiar
display-driver wedge (9898 refused, 9897 mute, SMB up) that no user-mode
watchdog can clear. So there are **two failure classes**: an agent death, which
the watchdog now handles, and a display-driver wedge that needs a power cycle.
The wedge has now been triggered by two different OpenGL ICDs (AmigaMerlin's
Mesa for Quake III, Wicked3D for RtCW), which points below the ICD. Results
are in `retro-agent/scripts/benchmarks/results/v56k_titles_192.168.1.124/`.

## 2026-09-23 - Clean-room stack audit: h5 Glide TLS asm is broken; three shipped fixes are lost

A code audit behind the rewritten `retro-agent/voodoo-cleanroom/README.md`
(two adversarial fact-check passes, 1,552 claims) found:

- **`glide3x_h5` `getThreadValueFast()` inline asm is wrong** (`fxglide.h`
  ~2760). With `"=a"(t)` as `%0`, it reads `fs:[eax]` from a garbage `eax`,
  adds the TEB constant `0x18` where `tlsOffset` belongs, and never uses the TLS
  offset. The built DLL has 365 such reads. h5's `grSstSelect` runs one
  **inside `grGlideInit`**, so our h5 Glide cannot initialise. It is the prime
  suspect for the 2026-09-04 V5 6000 freeze (not proven: the Glide-only cell
  never ran). The same asm was the real cause of the Voodoo 3 crash that fork
  `a71eb3f` fixed with `TlsGetValue`; that commit's code comment gives a
  different, wrong reason.
- **Three verified fixes are in no source**: ICD 0.1.34 (monitor-max refresh),
  ICD 0.1.35 (fullscreen cursor, `FX_DUMP_FRONT`) and glide2x fork `79ee51e`.
  None was committed or pushed. The Voodoo 2 builds came from a fresh clone
  (2026-08-28), and the main clone was re-created on 2026-09-04. Their
  regression tests copy the logic, so they stay green while the fixes are
  gone. Rule: a fork change is not done until it is pushed or captured under
  `voodoo-cleanroom/patches/`.
- **"Our Glide = 78–94% of retail" is withdrawn.** It compared runs taken
  under different conditions; the same-ICD, same-conditions A/B (2026-07-23)
  measured parity, 46.0 vs 46.3 fps. `DRIVER-STACK-ASSESSMENT.md` still
  carries the old figure.

Everything else from the audit (G3: no lane of our Glide bounds its FIFO
spins; I11: our ICD stops after the mode set on VSA-100 even over retail
Glide; the fxD3D `0x3DF3` escape collision) is in that README's §16.

## 2026-09-23 - The listener-aware watchdog recovers a dead AGENT, not a wedged BOX

On `.124` (V5 6000, AmigaMerlin 3.1-R11) the new `agentwd.cmd` (restart when
`:9898` is not LISTENING, not only when the process is gone) was proven: agent
killed deliberately, back on its own in **83 s**. Then the resumed cfg 2 sweep
stalled Quake III at 1024x768/16 right after `cgame loaded` (no modal in
`WINLIST`), and the box went to the familiar signature - 9898/9899 refused,
**9897 accepting but not answering the protocol**, 445/139 up - and stayed
there for 12+ minutes. The watchdog did not fire.

So the watchdog's reach ends where the display driver wedges the console
session: a loop of `tasklist`/`netstat`/`taskkill` in that session cannot run,
or cannot kill, what is stuck under it. Treat a Quake III stall on this driver
as **costing a power cycle**, watchdog or not. Evidence:
`retro-agent/.../v56k_titles_192.168.1.124/diag/quake3_1024x768_16_cfg2-*`
and `sweep_cfg2_cfg0_20260923.log`.

## 2026-09-16 - GLQuake does NOT crash on AmigaMerlin; the benchmark harness's -condebug does

**CORRECTED 2026-09-16 (adversarial review): right conclusion, wrong
mechanism in the first version.**

Every GLQuake cell of the sweep died seconds after GL init, silently (no
window, no dialog). Dr Watson holds five records (3 sweep cells + 2 manual
launches), all:

```
GLQUAKE.EXE  c0000005 (access violation)
FAULT -> 0040617c  rep stosd   es:415f4dc3     <- a console-line clear: memset(ptr, ' ', 38)
                                                  through a pointer that now holds string bytes
```

**Mechanism.** `-condebug` routes every console line through `Con_DebugLog`,
which formats into a **static 1 KB buffer**. AmigaMerlin's Mesa 6.3 ICD reports
**61 extensions, a 1,434-byte string** (the whole `GL_EXTENSIONS:` line is
1,449 B). The overrun walks over the adjacent global console-text pointer in
`.bss`; the next console clear then writes through the corrupted pointer
(`0x415f4dc3` = bytes of the extension string). The first version of this
entry said the STACK was smashed and read the "return address" `0x534e4554`
("TENS") as proof: that value is Dr Watson's EBP-chain walk reading through
`Con_Printf`'s message buffer (ebp pointed into the text), not a return
address. Same cause, different object.

**Measured, same box, same binary** (`glquake.exe` md5 `bcf40493…`, 435,712 B):

| launch | outcome | recorded? |
|---|---|---|
| `-condebug +exec bench.cfg` | dead within seconds, 5/5 | Dr Watson records on disk |
| **no `-condebug`** | **alive - PROCLIST shows glquake.exe, WINLIST a "GLQuake" window - at 40 s** | live observation only |
| `-condebug` + `MESA_EXTENSION_OVERRIDE=-GL_… x54` | dead; extension line unchanged at 1,450 B | live observation only |

So the game is fine on this driver and the crash is **our logging flag**. It
is AmigaMerlin-specific only in that its ICD's extension string is long enough
to trip a 1997 buffer; our own MesaFX on the Voodoo 3 evidently stayed under
1 KB, which is why `-condebug` always worked before. `MESA_EXTENSION_OVERRIDE`
does nothing because the feature **does not exist in Mesa of this vintage** -
the byte-identical ICD contains no such string - not because this driver
"ignores" it.

Benchmarking GLQuake here needs a capture route that does not depend on
`-condebug` (`v56k_glq_shot.py` photographs the console line the timedemo
leaves on screen; untested until the box is free). The recorded sweep rows read
`no-fps-line`; the `process-exited` status that names this class of failure
came after them.

Two harness defects it exposed, both fixed the same day: the runner never
checked whether the game process was still alive (7 minutes per cell for a log
a dead process would never write), and `watson_decode` read the log as latin-1
- Dr Watson **appends in whatever encoding the existing file has, and creates a
new file as UTF-16LE with a BOM**, so every log after a clear decoded to "no
crash".


## 2026-09-16 - The Quake III cell that killed the agent is healthy in isolation; the agent-killer is not a mode, and not "cumulative" either

**CORRECTED 2026-09-16 (adversarial review).**

Ring capture on `.124` (`v56k_repro_q3.py`, `fxscan2 ring` @100 ms through a
live fullscreen Glide session, 240 s).

**1. The Glide mode set programs all four chips.** Across the desktop -> Glide
transition at 1024x768, registers that CHANGED (the ring is a change recorder;
a write of an unchanged value is invisible, and `status` is read-only and moves
by itself):

| | changed | of which driver-written |
|---|---|---|
| chip0 (master) | 9 | 8 - a LOWER bound: at the desktop it already held `vidScreenSize=00300400`, `vidOvlEndCoord`, `dacMode=0` |
| chips 1/2/3 | 13 each | 12 each, including `vidScreenSize`, `vgaInit0`, `vidOvlEndCoord` |

The 13-vs-9 gap is mostly "no change needed on the master" plus the by-design
master/slave differences (`miscInit0`, `miscInit1` DAC power-down, `vgaInit0`
bit 9). Note this burst is the **Glide fullscreen path** (`grSstWinOpen`'s SLI
setup in `glide3x`), not the display driver's mode set, so it is *not* a
like-for-like comparison with the W2K miniport's five-register master->slave
copy; a pure desktop mode change under AmigaMerlin with the ring armed would be.
For the rest of the session only `status` toggles, and the four CRTC heartbeats
stay **locked to within one scanline** (163 of 219 samples exactly equal, 56
off by one line - read skew). The ring did not see the session end.

**2. The cell that killed the agent is fine on its own.** Quake III 1024x768
16-bit cfg 5 - the exact cell that took the agent down in the sweep - ran
without incident in the repro and produced **120.4 fps** as the first cell of
the next sweep boot. In the fatal boot it was the fifth cell, after 1600x1200
16/32 and 1280x960 16/32.

**3. What the evidence supports, and what it does not.** The first version of
this entry said the trigger was "cumulative across cells in one boot". It is
not: the next boot ran **at least 23 Glide sessions** (6 Quake III, 11 Quake
II, 3 GLQuake crashes, UT99…) without a death. So: not a particular mode, not
reproducible in isolation, not a count of sessions. Untested candidates:

- the SEQUENCE (1280x960/32 -> 1024x768/16 with the slaves still holding
  1280x960 geometry - README trap 6 says nothing restores them; the repro
  started from pristine slaves);
- the agent's own in-process watchdog (fires when a handler is stuck >75 s
  with a game present: `taskkill` the game, restore the mode) - `agent.log`
  around the death would show it;
- who actually holds `:9897` in the dead state (EXEC children are spawned
  with `bInheritHandles=TRUE`, so "9897 bound = the agent process is gone" is
  not proven - `netstat -ano` during a death would be);
- a parallel session tagged and rebuilt agent v1.82.0 at 12:08:51, thirty
  seconds before the fatal cell (auto-update via the share is ruled out:
  `agent_ver` stayed 1.81.1 across later reboots).

The **memory** series (146 -> 140 MB over 21 cells, load 42-45 %) comes only
from the boot in which the agent survived; the fatal boot has no memory data,
and SYSINFO free memory is not the agent's own working set. "Not a leak" is
therefore unsupported either way. "The agent dies with no Dr Watson record"
was also unsupported - the repro's `watson_clear()` destroyed the fatal boot's
log before anyone read it. The harness now fetches before it clears.


## 2026-09-16 - What each benchmark title does on AmigaMerlin, and why it fails

**CORRECTED 2026-09-16 (adversarial review)** - the first version attributed
two harness faults to the driver and the library.

| title | outcome on `.124` | cause / status |
|---|---|---|
| Quake III | 16 of ~20 launches clean (79-122 fps cfg 5, 16-bit; 51-115 fps 32-bit); one 10:01 cfg-0 stall | the stall is the `glide3x` no-context trap (entry above); the agent deaths are a separate, unexplained event |
| Quake II | 147-173 fps, flat across resolution, 32-bit = 16-bit | CPU-bound on this card; runs on the game-local copy of the AmigaMerlin ICD |
| GLQuake | dies under the harness's `-condebug`; fine without it | harness (entry above) |
| UT99 GlideDrv | **works**: 66.4 @640x480 cfg 2; 56-67 fps across 1600x1200..640x480 cfg 5 | 16-bit. The "32-bit" rows matched their 16-bit twins to within noise (57.82 vs 56.01): Glide 2.x has no 32-bit framebuffer, the request renders 16-bit. Now declared `unsupported-by-engine` |
| UT99 OpenGLDrv | dies at init: `General protection fault! History: UOpenGlRenderDevice::SetRes <- ::Init <- TryRenderDevice <- OpenWindow <- UGameEngine::Init` (read off the screen; the dialog was not kept) | UT's STOCK v436 `OpenGLDrv.dll` against this ICD. That renderer is known-fragile with non-NVIDIA ICDs; blaming the driver is an inference, not a diagnosis |
| **UT99 D3DDrv** | **works and gives real 32-bit: 800x600 32-bit 68.1 fps (16-bit 69.5); 1024x768 16-bit 69.1** | dies (`process-exited`) at 1280x960+, and at 1024x768 32-bit - records kept. This, not OpenGLDrv, is UT99's 32-bit route on this driver |
| RtCW | 116-127 fps @640x480 | on the game's bundled Wicked3D `gl/openglv5.dll`; the first launch after an `r_glDriver` change loads it regardless of `+set`/config (mechanism not fully established). The 116.8 row is a `driver-mismatch` row |
| Serious Sam TFE/TSE | `CD check - "Please insert the game CD"` | **the harness's fault, not the library's**: the staged title is a disc-mount launcher (mounts `_disc\SeriousSamTFE.iso`, waits for the drive) and the first bench launched `Bin\SeriousSam.exe` directly, bypassing it. The bench launcher is now generated from the same template |

Two of these are MODALS that sit forever (UE1's "Critical Error", Serious Sam's
"CD check"); `v56k_diag.blocking_modal()` fails such a cell in seconds as
`blocked-by-modal`. That path has not yet been exercised by a recorded row -
the titles that trigger it were dropped from the sweep in the same commit.
UE1's box is the ENGINE's dialog, so the Windows crash-dialog suppression
(`quiet`) does not cover it - detection, not suppression, is the mechanism.

## 2026-09-16 - ONE Quake III stall on AmigaMerlin was an int3 inside glide3x - the no-context trap, not "the hang"

**CORRECTED 2026-09-16 (adversarial review).** The first version of this entry
called the record below "the Quake III hang" and tied it to the agent deaths.
Neither holds; what does is narrower and more useful.

`.124`, Voodoo 5 6000 + AmigaMerlin 3.1-R11. Dr Watson recorded:

```
App: C:\Games\Quake3-TeamArena\quake3.exe (pid=1008)
When: 4/2/2003 @ 21:16:14.437   <- .124's clock reads April 2003; calibrated against the
                                   GLQuake records this is 2026-09-16 ~14:01:20Z = 10:01 local
Exception number: 80000003 (hardcoded breakpoint)
function: glide3x!grDrawTriangle

glide3x!grDrawTriangle+0x2d      <- int3
3dfxogl+0xc65a1                  <- the only frame below it that is trustworthy (see below)
3dfxogl+0xba55a / 0xb90af / 0xb9608 / quake3+0x6208d   <- NOT a call chain
```

**What it is.** Which launch: the cfg-0 Quake III run probed at 14:01:01Z
(`v56k_repeat_nowd/cfg0-boot/versions.json`), a run that has no row and no log
- one stall, at 10:01 local. Quake III then passed 6 cells at 14:14-14:24Z and
10 of 10 cfg-5 cells at 16:07-16:42Z on the same `glide3x.dll` md5
`8c376063…`. So this is **one crash in ~20 launches that day**, not the title's
behaviour on this driver.

**Which frames to believe.** Only the top ICD frame. The three lower
`3dfxogl+…` addresses resolve to enumeration DATA tables in the ICD (checked on
`/srv/retro-pxe/driverpacks/graphics_c/D/G/3b/3dfxOGL.dll`, **byte-identical**
to the deployed ICD, md5 `8912a138…`): Dr Watson's EBP-chain walk ran through
data. The "tripped from the ICD's draw path" wording rested on those frames and
is withdrawn to "raised while `3dfxogl` was on the stack".

**What the int3 is.** Not "a debug assertion left in a shipping binary". The
sibling AmigaMerlin `glide3x` in the driverpack (385,024 B - a *different* build
from the deployed 344,064 B one, which has not been disassembled) shows
`grDrawTriangle` opening with THREE guards that share one `int3` sled: the TLS
Glide-context pointer NULL, a field at `[gc+0x9788]` NULL, and the low bit. That
is Glide's sanctioned **no-valid-context trap**. The simplest way to reach it is
the ICD drawing after its Glide context has been closed - which is exactly what
a focus loss does - and the Found New Hardware Wizard had just been found
stealing focus from Quake III that same morning (the 10:15 entry). The two
entries were written as competing explanations; they are more likely one event:
**wizard steals focus -> Glide context torn down -> next `grDrawTriangle` trips
the trap.** Hypothesis, not measured; the distinguishing test is a Quake III
timedemo with a forced focus loss and Dr Watson armed.

**What it is NOT.** Not the agent-killer. The agent deaths (16:16Z sweep cell,
and the RtCW ICD-retirement death) have **no crash record** - and this entry's
first version said that as if it were evidence. It is not: my own
`v56k_repro_q3.py` ran `watson_clear()` at 12:28 before anyone had read the
boot-1 log, so whatever record that boot held was destroyed unread. "No record"
means "not looked at", and the harness now fetches before it clears.

**Evidence status.** The record above was OVERWRITTEN on disk by the later
GLQuake fetch (`watson_fetch` wrote a fixed filename; fixed the same day - every
fetch now lands under its cell label). The only copies are this transcription,
the `v56k_diag.py` header and a test fixture, all from one session. The
"dialog sat behind the fullscreen surface" mechanism is inferred from the
dead-agent port signature, never observed (no WINLIST or screenshot of it
exists), and the earlier claim that it "cost two manual reboots" is withdrawn:
no reboot on disk is traceable to it.

**Mitigation** (`v56k_diag.py quiet`: `DoReport=0`, `ShowUI=0`, `ErrorMode=2`,
`DrWatson\VisualNotification=0`, read back) is applied on `.124` and persists
across reboots but not a re-image; the sweep runner now applies it itself at
start rather than relying on a value set once by hand.


## 2026-09-16 - AmigaMerlin has NO registry ring - the recorder must come from outside

**Amended 2026-09-16 (adversarial review).** Probed live on `.124` (REGREAD of
the display-class key, the `3dfxvs` service and `Device0`: no `RLog*`); the
probe output was not saved. It is certain for a stronger reason: the
`RLog00..31`/`RLogSeq` recorder is OUR addition to the vintage H5 display
driver (retro-3dfx `6857906`, 2026-07-21, `Displays/H5/LOGFILE.C`), so no
retail binary can carry it. The recorder has to come from outside the driver.
Surfaces used, both wrapped by `retro-agent/scripts/benchmarks/v56k_diag.py`:

- **`tools/v56k/fxscan2 ring`** - per-chip scanout registers over the
  `HWCEXT_GET_SLAVE_REGS` escape the SHIPPING driver answers. Verified against
  AmigaMerlin on `.124`: escape `0x3df3`, `121A:0009`, `numChips 4`, `fbRam
  33554432` (the tool's number; "per chip" is an inference consistent with the
  128 MB VBIOS mode). Of the two surfaces it is the one that can see a Glide
  fullscreen session; the `DrvAssertMode(DISABLE)` reasoning is inherited from
  our-driver documentation and has not been verified on the retail driver.
- **Dr Watson** - five GLQuake records on disk prove the surface works; the
  Quake III attribution rests on a transcription (entry above).

**A THIRD surface may exist, and it would be the in-driver trace this campaign
wants.** The sibling AmigaMerlin `glide3x.dll` in the driverpack carries
`GDBG_FILE`, `GDBG_LEVEL` and `ASSERTION FAILED:` - Glide's own built-in debug
log, switched on by environment variables. To confirm: `DOWNLOAD` the deployed
`glide3x.dll` (344,064 B) and check for the same strings, then one Quake III
launch with `GDBG_FILE=C:\gdbg.txt GDBG_LEVEL=<n>` in the launcher's
environment. Not yet done - the sweep owns the box.

Harness note: the per-cell "bundle" originally re-fetched whatever
`C:\fxring.txt` was on the box, so three GLQuake failures carried the repro's
Quake III ring as if it were theirs. The ring is now attached only when the
runner armed one for that cell, and the file is deleted after every fetch.

## 2026-09-16 - RtCW r_glDriver is latched; retiring the wrong ICD to force it WEDGED .124

Benchmarking RtCW (WolfMP, wolfbench.dm_60) on .124's Voodoo 5 6000 + AmigaMerlin
3.1-R11, the engine kept loading the game-staged `gl\openglv5.dll` (GL_VENDOR
**METABYTE/WICKED3D**, GL_VERSION 1.1 - a 3dfx-era Wicked3D ICD, NOT AmigaMerlin's
Mesa 6.3 `3dfxOGL.dll`) instead of the driver under test.

- **`r_glDriver` is CVAR_LATCH.** `+set r_glDriver 3dfxogl` on the command line
  AND `seta r_glDriver "3dfxogl"` written into `wolfconfig_mp.cfg` both LATCH the
  change: the log read `3dfxogl` on disk yet R_Init still loaded `gl/openglv5.dll`
  and printed "r_glDriver will be changed upon restarting." The pinned driver
  loses the FIRST launch after a change; it applies on the next one.
- **Retiring the wrong ICD to force a fallback is DANGEROUS.** Moving
  `gl\openglv5.dll` aside so LoadLibrary fails and the engine falls back was
  meant to be deterministic. Instead it wedged the box: RtCW hit a fullscreen
  GL-init failure and **the agent died with it** - 135/139/445 open, 9898/9899
  refused, 9897 still bound (the dead-agent signature; the box stayed up). Do NOT
  retire an ICD an engine may try to load in exclusive fullscreen unattended.
- **The fix that shipped:** the runner no longer forces the driver blind. It
  READS BACK `GL_VENDOR` from the log (`RTCW.verify_driver`) and records a
  `driver-mismatch` row status when the ICD that loaded is not the one asked for,
  so a wrong-driver number is never published as clean. Both api variants are
  kept: `rtcw` (AmigaMerlin 3dfxogl) and `rtcw:openglv5` (the Wicked3D ICD, a
  genuine second GL path on the same card - 125.8 fps @ 640x480 cfg 2).

## 2026-09-16 - The .124 agent watchdog did NOT relaunch a dead agent

After the wedge above, the agent stayed dead for 10+ minutes; the Run-key
watchdog loop never brought it back, though the box was healthy (139/445/135
open). A dead XP agent with no working watchdog needs a person - SMB code-exec is
blocked by ForceGuest and a bare power-cycle risks the PXE reinstall offer.
Treat the watchdog as unverified until a killed-agent test proves it relaunches;
likely causes to check: the loop's own cmd window died, or it keys on
imagename presence while the process exits leaving 9897 bound.

## 2026-09-16 — THE CPU-BOUND CELL MEASURES EVERYTHING ELSE THAT IS RUNNING

The 640x480 Quake III cell on `.124` moved 8-12% between two runs while every
GPU-bound cell repeated within 1.7%; the agent watchdog (an unfiltered
`tasklist` every 30 s) had been installed between them. With the box QUIET -
watchdog loop paused, the hardware wizard suppressed - the cell repeats within
2%: cfg 0 117.5 / 116.3, cfg 5 119.4 / 121.6. The values taken with the loop
running (97.4, 108.1) were 10-17% low. On a single-core Athlon XP a 30-second
process enumeration is a benchmark variable. The watchdog is now a filtered
`tasklist /fi` every 90 s, and CPU-bound cells are measured with it paused.

---
## 2026-09-16 — A MODAL DIALOG BEHIND A FULLSCREEN GAME LOOKS EXACTLY LIKE A DRIVER WEDGE

Two consecutive Quake III runs on `.124` this morning loaded the map
(`cgame loaded`), opened `demos/four.dm_66`, and never rendered a frame -
five minutes of silence, `no-fps-line`, the renderer string present. The same
setting had completed five resolutions the night before. It was not the card:
XP's **"Found New Hardware Wizard"** for DAEMON Tools' driverless *SI Pseudo
Device SCSI Processor Device* re-launches on every PnP re-detection, took
focus behind the fullscreen window, and Quake III stops rendering when it
loses focus. Killing the window by title only buys minutes; walking the wizard
to its last page with **"Don't prompt me again to install this software"**
ticked stops it for good (done; it did not return in the following minutes).

Rule: a run that stalls right after the map loads gets a `WINLIST` before it
gets blamed on the driver. `v56k_bench.quiesce()` now kills the wizard by
window title as well.

Also from the readiness audit: Quake II's game-local `3dfxgl.dll` on `.124` is
2,646,009 B - a copy of the AmigaMerlin Mesa ICD under the MiniGL's name, left
by the driver-install sweep - while the staged library ships the real 3dfx
MiniGL (142,848 B). A Quake II row on this box is therefore an ICD row; the
runner now labels it by the file's measured size.

---
## 2026-09-16 — CHECKPOINT: the Voodoo 5 6000 campaign's first instalment is closed

Everything measured, established, retracted and NOT yet run is in
`retro-agent/docs/specpicks-voodoo5-6000.md` under "Where testing stands —
2026-09-16" and "What this campaign taught us". The short form:

- Card: a modern "Strange God" AGP reproduction of the V5 6000 with a
  **128 MB / 256 MB switch that has not been exercised yet**. Two hosts:
  `.191` (EP-8RDA+, bricked mid-campaign) and `.124` (nForce2, 2004 MHz,
  255 MB) — their numbers are not comparable with each other.
- Publishable: the `.124` Quake III table for cfg 0/2/5 (3.47× spread from one
  registry value), its repeatability, and the two negative findings — FSAA
  never engages on either rendering path with AmigaMerlin 3.1-R11, and the
  driver's chip-count labels do not describe the card.
- Second instalment: memory modes, SFFT / official 1.04 / the in-house
  stacks, a route that makes FSAA engage, the chip labels (SLI band height),
  32-bit, the other titles.
- PUBLISHED 2026-09-16 as a six-part specpicks.com lab series
  (`/reviews/voodoo5-6000-strange-god-part-{1..6}-*-2026`), with the rows in
  the site DB (`/benchmarks/3dfx-voodoo5-6000`) and the dataset on the blob.
  Two corrections surfaced while publishing: the 78% edge figure was measured
  on the cfg 4 frame (not cfg 8), and host 2's chipset is not in its published
  hardware record - both fixed in the dossier and the articles.

---
## 2026-09-15 (later) — IT IS NOT THE ICD: FSAA IS DEAD ON THE NATIVE GLIDE PATH TOO

The entry below hypothesised that AmigaMerlin's Mesa-derived OpenGL ICD never
issues the T-buffer/AA request, which would leave FSAA reachable from native
Glide. **Tested on UT99 with `GlideDrv.GlideRenderDevice` — no OpenGL anywhere
in the path — and the hypothesis is WRONG.** The setting does nothing there
either, so the fault is in the driver/board configuration, not in the ICD.

UT99, 1024x768, native Glide, its own on-screen `stat fps` overlay read off the
engine's own screenshot:

| configuration | FRAME | RENDER | POLYS |
|---|--:|--:|--:|
| cfg 5 — no AA | 6.9 ms | 5.4 ms | 058 |
| cfg 8 — **8x AA** | 6.6 ms | **5.1 ms** | 056 |

**8x AA renders FASTER than no AA.** Eight samples cannot be free, and the
polygon edges in the 8x frame are hard staircases with no intermediate shading
The quantified figure — 78% of edge columns across a high-contrast boundary carry no blended pixel — was measured on the 4x-AA-requested (cfg 4) UT99 frame's terrain horizon, the cleanest two-tone edge captured (`retro-agent/docs/evidence/voodoo5-6000-fsaa/edge_stats.py` reproduces it: 257 of 328 columns). On a textured indoor crop of the cfg 8 frame the same metric reads 60-70% "blended" because texture noise reads as blending — a limit of the metric, which is why the cfg 8 evidence is the frame time and the edge zoom, not a percentage.

### Getting UT99 to launch at all — the finding that unblocked this

UT99 had never produced a number, and the cause was not the renderer.
**UE1 writes `System\Running.ini` while a session is live and deletes it on a
CLEAN exit.** A benchmark harness kills the game, so the marker survived, and
every subsequent launch stopped on a modal **"Unreal Tournament Recovery Mode"**
dialog. The process existed, burned no CPU past the dialog, and left a **0-byte
log** — indistinguishable from a renderer failure, and it was misread as one.
CLAUDE.md already recorded this file surviving a redeploy for the same reason.
Deleting it before each launch is now part of `Unreal1.prepare`.

### Three techniques worth keeping

- **UE1 ACCEPTS SYNTHETIC KEYSTROKES IN EXCLUSIVE FULLSCREEN.** id Tech 3
  famously does not (CLAUDE.md), and that rule was wrongly assumed to
  generalise. `UIKEY F11` reached UT99 fullscreen and produced its own
  screenshot, which is what made a trustworthy capture of a Glide surface
  possible at all — the agent's GDI `SCREENSHOT` of that surface returns dark
  noise, confirmed here.
- **UT99's `stat fps` overlay is a measurement channel** when a log cannot be
  parsed: bind a key, press it, photograph the frame, read `FRAME=` /
  `RENDER=` off the image.
- **A deterministic scene is the hard part, and the obvious routes fail
  quietly.** `?quickstart=true` picks a RANDOM PlayerStart, so two captures
  differed in 74% of pixels for reasons that had nothing to do with AA; and
  `demoplay` photographed 18s in returns the **loading screen**, which is a 2D
  blit and therefore byte-identical under every AA setting — a vacuous result
  that looks decisive. Both were caught only by LOOKING at the images. Edge
  quality, unlike a pixel diff, is scene-independent, which is what finally
  made the native-Glide answer safe to state.

---
## 2026-09-15 — FSAA DOES NOT REACH THE CARD THROUGH AMIGAMERLIN'S OpenGL ICD: PIXEL-IDENTICAL FRAMES, ZERO FPS COST

**`SSTH3_SLI_AA_CONFIGURATION` writes, reads back, survives a reboot - and
changes nothing.** Every AA row measured on `.124` so far describes a card
that is not anti-aliasing, and the harness called them `aa_verified` because
the registry value read back. Reading a value back proves the WRITE landed; it
is not evidence the driver acted on it. This is the project's signature failure
shape and it got past a check written specifically to prevent it.

Two independent measurements, either of which is sufficient:

| evidence | no AA (cfg 5) | 4x AA (cfg 7) |
|---|---|---|
| Quake III 1024x768 screenshot, md5 | `6361acde…a18a` | **`6361acde…a18a`** |
| pixel difference (PIL, per channel) | — | **(0,0) (0,0) (0,0)** |
| Quake III fps, 1 chip 1024x768 (cfg 0 vs cfg 1) | 58.6 | **58.2 = 0.99x** |

The frames are **byte-identical**, and at a fill-bound resolution 2x AA costs
**nothing**. Real 2x AA must roughly halve fill rate. A third run with
`FX_GLIDE_AA_SAMPLE=4` added produced the **same md5 again** - three settings,
one image.

The screenshots are the engine's own (`screenshotJPEG` from a deterministic
`demo four` frame), so this is not a GDI capture artefact; and a deterministic
demo frame rendered with identical settings SHOULD be byte-identical, which is
exactly why identical images prove identical rendering.

**Where the setting is supposed to go.** Strings from the installed binaries
name the path, and it is not a single value:

- `glide3x.dll` reads `SSTH3_SLI_AA_CONFIGURATION` **and** carries
  `FX_GLIDE_AA_SAMPLE`, `FX_GLIDE_AA_CLIP`, `FX_GLIDE_FORCE_OLD_AA`, the full
  `FX_GLIDE_AA{2,4,8}_OFFSET_{X,Y}n` jitter tables, and
  `grTBufferWriteMaskExt`.
- It **asks the miniport** for the configuration:
  `hwcInitVideo: HWC_MINIVDD_HACK: ExEscape:HWCEXT_SLI_AA_REQUEST`.
- The display driver `3dfxvs.dll` references the value **six** times and owns
  the enables: `SSTH3_ANTIALIAS`, `SSTH3_DIGITAL_SLI_AA`,
  `SSTH3_AA_ENABLE_OUTOFMEMORY`, `SSTH3_AAJITTER_FORCEFLAG`, and per-chip
  dither-matrix selectors (`SSTH3_DITHMATSEL_4SMPL_CHP0`, `…_8SMPL_CHP2`, …).
- `3dfxOGL.dll` - which IS the OpenGL ICD in use, 2,646,009 bytes, reporting
  `GL_VENDOR: Brian Paul` / `GL_VERSION: 1.2 Mesa 6.3` - references the value
  exactly **once**.

So `SSTH3_SLI_AA_CONFIGURATION` selects a configuration; something else
**enables** it, and the live registry key holds only the configuration value
(plus `FX_GLIDE_ANALOG_SLI=1`). The leading hypothesis is that a Mesa-derived
ICD never issues the T-buffer/AA request at all, which would mean **FSAA on
this driver is reachable only from native Glide** - unverified, because the
UT99 native-Glide run never launched (0-byte log) and that test still has to be
made to work.

**Consequences, immediately:**
1. **No AA number or screenshot from the OpenGL titles is publishable as an AA
   measurement.** They are measurements of the card with AA requested and not
   delivered - which is itself a finding, and a more interesting one.
2. `aa_verified` must mean "the rendering changed", not "the value read back".
   A fps delta against the matching no-AA cell, or a pixel difference, is the
   only honest post-condition.
3. The `.124` hang the user had to power-cycle out of happened at cfg 1
   (1 chip, 2x AA) - an AA config the driver is not honouring. Worth asking
   whether the hangs are concentrated in configs that are being half-applied.

---
## 2026-09-15 — AGENT LIVENESS IS NOT BOARD LIVENESS, AND NOW THE BOX RESTARTS ITS OWN AGENT

Two findings from the same afternoon, one procedural and one mechanical.

**1. A wedge no longer costs a trip to the machine.** CLAUDE.md states that
nothing supervises the retro agent - the `HKLM\...\Run\RetroAgent` value fires
only at logon - so when the AmigaMerlin driver wedges under repeated Glide
context creation and takes the agent's process down with it, the box is
unreachable until somebody walks to it. That is why the benchmark sweep was
written to STOP on the first wedge, and why it had produced exactly one
measured cell of a nine-config matrix.

`retro-agent/scripts/fleet/install-agent-watchdog.py` puts a Run-key `cmd`
loop on the box (`C:\RETRO_AGENT\agentwd.cmd`) that checks `tasklist` every 30
seconds and relaunches the agent if its process is gone. **Proven on `.124`,
not assumed:** the agent was killed deliberately and answered `PONG` again
within 5 seconds, with the restart recorded in `C:\RETRO_AGENT\agentwd.log`.
The wedge itself still needs a reboot to clear - but a reboot can be issued
REMOTELY once the agent answers, so the cost of a wedge went from a physical
visit to about three minutes.

It is a Run-key loop rather than a scheduled task for two reasons: XP's
`schtasks /ru <user>` wants `/rp <password>` in argv, and `/ru SYSTEM` avoids
the password but puts the agent in the wrong context for opening a Glide
fullscreen window. A Run-key loop is already in the console session with the
right token and needs no credentials at all.

**2. The sweep now retries a config, and knows when not to.** A wedged pass
still APPENDS its failed cell to the CSV, so "did this pass make progress?"
cannot be answered by counting rows - only by counting rows whose `status` is
`ok`. Counting rows would buy every config another boot forever. The rule is:
retry while the last pass measured at least one cell; stop retrying that config
when a pass measures nothing, because three boots that each wedge before the
first cell are a fact about the config rather than a transient.

**3. The image-quality pass had inherited a dialect bug the fps campaign had
already fixed.** `v56k_shots.py` set the LATCHED id Tech 3 cvars (`r_mode`,
`r_customwidth`, `r_colorbits`) in a file exec'd from the command line, which
lands AFTER `R_Init` - they either do nothing, or need the `vid_restart` that
hung the driver solid at 4 chips / 8x AA. It also wrote Quake III's cvars into
Quake II, where `r_mode -1` does not exist and **`wait` takes no argument and
delays exactly ONE frame**, so `wait 250` would have photographed the opening
frame of the demo at every AA setting - producing a full set of shots that look
entirely correct and are all the same wrong scene.

And **RtCW's id Tech 3 fork has no `r_mode -1` branch** (already in CLAUDE.md,
now paid for here): it renders 640x480 rather than erroring, so asking for a
custom resolution would have filled a whole column with wrong-resolution
captures, silently. It gets a real mode index, and an off-table resolution is
declared unsupported rather than quietly rounded.

---
## 2026-09-15 — NO AA CONFIG IS A "BOX KILLER"; THE NUMBER OF TOPOLOGY CHANGES PER BOOT IS

This corrects the 2026-09-12 entry below, which named cfg 2 (2-chip SLI) and
cfg 8 (4-chip 8x AA) as configurations that wedge the AmigaMerlin display
driver and kill the agent. They do hang - but not because of what they are.

The Voodoo 5 6000 moved from the bricked `.191` to **`.124`** (Athlon XP 2400+
@ 2004 MHz, 255 MB, nForce2, AmigaMerlin 3.1-R11 byte-identical to `.191`'s).
Screening all nine configs there produced SIX "wedges the driver" verdicts -
including **cfg 5, the DEFAULT**, which had produced 150 fps on `.191` and
which works perfectly on `.124` from a fresh boot. That contradiction is what
gave it away. Lining every hang up by its position in its boot session:

| session | sequence | outcome |
|---|---|---|
| `.191` verification | cfg 0 ok -> cfg 5 ok | 2 changes, fine |
| `.191` grid | cfg 0 ok -> cfg 1 ok -> **cfg 2 HUNG** | 3rd change |
| `.191` 8x test | cfg 5 ok -> **cfg 8 HUNG** | 2nd change |
| `.124` screen | cfg 0 ok -> cfg 1 ok -> **cfg 5 HUNG** | 3rd change |
| `.124` post-reboot | cfg 5 ok | 1st, fine |

**cfg 5 hung as a 3rd change and worked as a 1st and a 2nd.** So writing
`SSTH3_SLI_AA_CONFIGURATION` repeatedly within one boot is what breaks the
driver, on the second or third write; no individual configuration is bad. A
RESOLUTION change is not a topology change - five resolutions at one config ran
back to back with no wedge.

**Everything measured after a hang is measured against broken hardware**, which
is how six false verdicts appeared in a single screening run. The probe still
reported `GR_NUM_BOARDS`/`GR_HARDWARE` for the first failing cell and then
`- -` for the rest, and that "died before grGlideInit" pattern is the tell.

### Consequences for method

- **ONE AA CONFIG PER BOOT.** A multi-config sweep in one session cannot
  produce trustworthy numbers however it is ordered. The full 9-point sweep is
  achievable, but it costs nine reboots.
- `v56k_bench.py` gained `board_alive()`: after any failed cell it asks the
  BOARD (via `glideprobe --noopen`) whether Glide can still initialise, and
  stops the campaign when it cannot, instead of blaming the next config.
- **Agent liveness is not board liveness.** The agent survived every wedge
  here; only the graphics subsystem died. A campaign that checks only the
  agent will keep running and keep lying.

### Two other corrections from the same work

- **`GR_NUM_FB` is chips PRESENT, not chips ganged.** It reads 4 on this card
  for every config including "Single Chip Only", so it cannot be used to
  confirm a topology change took effect. The fps delta is the only evidence
  (on `.191`: 1 chip 126.6 vs 4 chips 150.2 at 640x480x16).
- **The display-class instance is not always `\0000`.** On `.191` the 3dfx card
  was `\0000`; on `.124`, which had an NVIDIA card installed first, it is
  `\0001`. A hardcoded instance writes the AA value into the other card's key
  and then READS IT BACK SUCCESSFULLY from that same wrong key - the read-back
  check becomes the camouflage. Resolve it from
  `EnumDisplayDevices(ATTACHED_TO_DESKTOP)` via `HWPROFILE`.

### AmigaMerlin on `.124`: verified data

Q3 `demo four`, retail 1.32c on AmigaMerlin's own ICD, 4 chips no AA, 16-bit,
picmip 0, V-Sync off, AA config written AND read back for every row:

| 640x480 | 800x600 | 1024x768 | 1280x960 | 1600x1200 |
|--:|--:|--:|--:|--:|
| 122.8 | 122.3 | 117.9 | 114.6 | 78.5 |

Flat to 1280x960 (-7% over a 4x pixel increase) then -31% at 1600x1200: CPU-
bound until the very top of the range, exactly as the published fill-rate
analysis for a 4-chip VSA-100 predicts.

**Do not compare these to `.191`'s numbers.** Same driver and card, different
host: `.191` was an Athlon XP 2600+ @ 1921 MHz with 511 MB and gave 150.2 fps
at 640x480 where `.124` at a HIGHER 2004 MHz gives 122.8 - the 255 MB of RAM
here is the obvious suspect. Only within-box comparisons are valid.

### And the thing that made the card work at all

`.124` was on **Microsoft's in-box XP Voodoo5 driver** (`3dfxvs2k.inf`,
5.1.2001.0, 2001), which ships **no Glide and no OpenGL ICD** - hence a bare
`OpenGLdrivers` key and a "3dfx device not found" dialog on the desktop.
`glideprobe` hung at `grGlideInit()` against it and completed after installing
AmigaMerlin: a clean A/B where only the driver changed.

---
## 2026-09-12 — AMIGAMERLIN'S OpenGL IS MESA, and the whole chip/AA axis is ONE registry value

Setting up the specpicks benchmark campaign on the Voodoo 5 6000 at `.191`
(AmigaMerlin 3.1-R11, Athlon XP 2600+ @ 1921 MHz, XP SP3, Gateway VX1120 CRT).
Runner: `retro-agent/scripts/benchmarks/v56k_bench.py`.

### AmigaMerlin 3.1-R11 ships a MESA OpenGL ICD — so "AmigaMerlin vs our MesaFX" is one lineage

The stack on `.191` is genuine AmigaMerlin: `InstalledDisplayDrivers=3dfxvs`,
INF section **`3dfxvsV6`**, and `3dfxvs.dll` (610,240), `glide2x.dll` (94,208),
`glide3x.dll` (344,064) and `3dfxOGL.dll` (2,646,009) are each **byte-identical
(md5) to the package in `C:\RETRO_AGENT\amigamerlin`**. Nothing of ours is in
the path; the leftover `3dfxv5d.dll` + `3dfxv5m.sys` on disk are unreferenced
(the only service is `3dfxvs`).

And yet the ICD registered at `OpenGLdrivers\3dfx` → `3dfxOGL.dll` reports:

```
GL_VENDOR:   Brian Paul
GL_RENDERER: Mesa Glide v0.63 Voodoo5 6000 (tm)
GL_VERSION:  1.2 Mesa 6.3
```

**AmigaMerlin's "3dfx" OpenGL is a MesaFX build wearing 3dfx's filename.** This
matters twice over:

- It is *not* contamination and must not be "fixed". The file ships that way.
- The comparison this project keeps framing as "third-party yardstick vs our
  clean-room MesaFX" is really **Mesa 6.3 vs our Mesa 6.2.2** on the same
  Glide. Any writeup calling AmigaMerlin's GL path an independent
  implementation is wrong.

The corollary for CLAUDE.md's "we have never benchmarked AmigaMerlin as a
complete stack": on *this* box the OpenGL half is AmigaMerlin's own file, so a
Q3 run here IS a complete-AmigaMerlin measurement.

### The chip count and the FSAA level are the SAME knob, and the driver publishes its own map

There is no separate "how many chips" setting. Both live in
`SSTH3_SLI_AA_CONFIGURATION` (REG_SZ) under

    HKLM\SYSTEM\CurrentControlSet\Control\Class\{4D36E968-...}\0000\Settings\Glide

and the enumeration does not have to be guessed: the 3dfx Tools descriptor
subkeys beside it each carry a `List` of human labels and a `Tweak Map` of the
values they write. `QuadChipAASLI` = `0,5,6,7,8` for *Single Chip Only, Fastest
Performance, 2/4/8 Sample Anti-Aliasing*; `DualChipAASLI` = `0,2,3,4`;
`SingleChipAASLI` = `0,1`. Union:

| cfg | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| chips | 1 | 1 | 2 | 2 | 2 | 4 | 4 | 4 | 4 |
| AA | – | 2x | – | 2x | 4x | – | 2x | 4x | **8x** |

**Read the descriptors rather than inventing a scale.** `Speed Settings` gives
`FX_GLIDE_SWAPINTERVAL` the same way (`*,0,1`), which is how V-Sync-off is set
without touching the tray app.

### The old harness RECORDS the FSAA level it never applied

`retro-agent/scripts/benchmarks/benchmark_runner.py` iterates an `fsaa` axis and
at the point of use only logs *"FSAA=4x: apply via the card's driver profile if
configured"* — there is no apply path at all — then writes `fsaa=4x` into
`results.csv`. On the one card whose entire reason for existing is RGSS
anti-aliasing that manufactures an article's worth of confidently mislabeled
rows. `v56k_bench.py` writes the value, **reads it back**, and refuses to record
a number for a cell it could not verify. Same shape as the `REGWRITE`-answers-OK
trap: the tool reported success and would have been believed.

### 4-chip 8x AA hangs GL init — and it killed the AGENT, not the box

Asking for cfg 8 (4 chips, 8 samples) at 640x480 wedged the renderer *during a
`vid_restart`*: `qconsole.log` ends at `Shutting down OpenGL subsystem` and the
re-init never returns. `quake3.exe` sat at 40 MB and the agent died with it.

**This is a DIFFERENT failure from the 2026-09-04 open-Glide result above, and
the difference is the whole point of recording it:**

| | open Glide (cfg any) | AmigaMerlin + 8x AA |
|---|---|---|
| 139/445 | **dead** — 100% ping loss | **OPEN** — OS and networking fine |
| 9897 | dead | **accepts, answers nothing** |
| recovery | physical power cycle | restart the agent |

So the "assume the open Glide hard-freezes the box" safety rule does **not**
generalise to an AA-induced hang. Probe with a protocol `PING` and read all
three ports before deciding which one you have.

The structural fix is to stop tearing the renderer down at all: `r_mode`,
`r_customwidth/height` and `r_colorbits` are `CVAR_LATCH`, so the per-run values
now go into `baseq3\fleetres.cfg` (which the staged `autoexec.cfg` execs before
`R_Init`) **and** onto the command line as `+set`, which agree by construction.
One renderer init at the target mode, no `vid_restart`, and it is faster per run.

### `start` does not hand the child your working directory

`LAUNCH cmd /c cd /d "C:\Games\Quake3-TeamArena" && start "bench" quake3.exe …`
fails twice over: `start` will not find a bare exe name in the cwd (*"Windows
cannot find 'quake3.exe'"*, a modal dialog), and giving it the absolute path
instead gets the engine launched with a working directory of `C:\` —

```
----- FS_Startup -----
Current search path: C:\/baseq3
0 files in pk3 files
Running in restricted demo mode.
```

which looks exactly like a broken Quake III install. **Launch through a `.bat`
on the box that `cd /d`s and runs the exe directly**, and state `fs_basepath` /
`fs_homepath` explicitly. (`.191` writes to `C:\q3home` by default, so the
console log is not where the tree is.)

### Baseline corroborated

Q3 `demo four`, 640x480x16, picmip 0, V-Sync off, retail 1.32c on the 3dfx ICD:
**1 chip 126.6 fps, 4 chips 150.2 fps** (a hand-run repeat of the 4-chip cell
gave 154.2, so run-to-run spread is ~2.6%). The 4-chip figure agrees with the
152.6 already recorded for AmigaMerlin on this box. Per the CPU-wall entry
below, 640x480 is not where chips or AA separate — weight the matrix at
1024x768 and above.

---

## 2026-09-04 — the open Glide does not hang the GAME on a 4-chip board, it kills the BOX

First run of the retro-agent (clean-room / open) stack on the Voodoo 5 6000 at `.191`,
reproducing the 4-cell isolation matrix that `OPEN-STACK-ON-VSA100.md` ran on the 2-chip
5500 at `.143`. Harness: `scratchpad/openstack_matrix.py`, everything staged GAME-LOCAL
in `C:\Games\Quake2Complete` (a game dir shadows system32 for DLL lookup), `system32`
never written.

### The build side is SOLVED — and this is genuinely new

Both blockers that stopped this work on `.143` are gone:

- **The open stack cross-builds on Linux.** `voodoo-cleanroom/build-stack.sh` is an
  `i686-w64-mingw32` cross-compile and has NOTHING to do with the broken Wine/VC6
  toolchain. It produced `glide3x_h5.dll` (989,027 B), `glide3x_h3.dll`, `glide2x.dll`
  and the MesaFX ICD `opengl32.dll` (2,775,311 B) in one pass.
- **The ABI mismatch is fixed on BOTH sides.** The open `glide3x_h5.dll` now exports all
  four decorations (`grGlideInit`, `grGlideInit@0`, `_grGlideInit`, `_grGlideInit@0`),
  784 exports total, so it satisfies either convention. And
  `build-mesafx-retail.sh` (run it as `bash ./build-mesafx-retail.sh` — the file is not
  executable) produces `opengl32_retail.dll` v0.1.61, which self-verifies
  `OK: imports _grFoo@N (binds retail/AmigaMerlin glide3x)`. So the `grFoo@N` vs
  `_grFoo@N` failure that killed cell C on `.143` cannot recur.

### The hardware result: a HARD FREEZE, not a hung game

Cell B (open MesaFX ICD + open `glide3x_h5`) **took the whole machine down**: 100%
ping loss, NIC dead, agent gone, physical power cycle required. On `.143` the same
pairing merely stopped the game between the mode set and Glide bringing the board up —
the box stayed up. **On four chips the same defect is a machine killer.**

Treat this as a safety rule: **the open Glide on VSA-100 must be assumed to hard-freeze
the box**, so never queue it behind tests you still want results from, and never run it
unattended when nobody can power-cycle.

### Two harness defects found the honest way — and what they do and do not excuse

The same run is NOT clean evidence, and saying so is the point:

1. **Cell A (the AmigaMerlin baseline) reported "NO GL AT ALL" — that was MY bug.**
   Quake II only writes `baseq2\qconsole.log` when the `logfile` cvar is set, and the
   harness never set it. The canonical `q2run.bat` in
   `retro-agent/voodoo-cleanroom/deploy/deploy171.py` sets `+set logfile 2`. With no
   log there is no `GL_RENDERER` and no fps line, so the cell cannot report anything.
   **The baseline did not fail; it was never measured.**
2. **The `certutil -hashfile` upload check reported MD5 MISMATCH on all three files.**
   The canonical verification is UPLOAD then DOWNLOAD and compare md5 out of band
   (`deploy171.py:push()`), not `certutil` on the target. The staging most likely
   succeeded and the check is what was broken — but it was not proven either way.

**What survives:** the box hard-froze while the open Glide was staged, which is a real
and serious result consistent with the `.143` prior. **What does NOT survive:** any
claim about which layer is at fault. Cell D (retail ICD + open Glide) is the cell that
isolates the Glide, and it never ran.

### Rerun order matters now — put the dangerous cells LAST

Because a freeze costs a physical power cycle, the matrix must run safe-first and
persist each cell's result as it completes:

| order | cell | ICD | Glide | risk |
|---|---|---|---|---|
| 1 | A | AmigaMerlin | AmigaMerlin | none — baseline |
| 2 | C | open MesaFX (retail-linked) | AmigaMerlin | low — user-mode ICD only |
| 3 | D | AmigaMerlin | **open h5** | **freeze expected** |
| 4 | B | open MesaFX | **open h5** | **freeze expected** |

### The named suspect for the init failure

`build-stack.sh:9-15` states outright that the h5 tree **lacks the four h3 bring-up
fixes** — TlsGetValue accessor, GETLINEARADDR prime, zero-base guard, lost-context
fallback — and warns "port the h3 fixes to the h5 tree before using it anywhere". Those
are exactly the fixes that made Glide initialise on the Voodoo3 (`.124`, fork `a71eb3f`).
`OPEN-STACK-ON-VSA100.md` §2 independently reached the same place from the failure side.
So this is not a mystery to be explored — it is a named, located port that has never
been done, and it is the prerequisite for everything else in the open stack on VSA-100.

---

## 2026-09-04 — OUR DRIVER IS 21% SLOWER THAN AMIGAMERLIN ON ONE CHIP, AND THAT IS A SECOND BUG

A literature sweep (3 research agents + synthesis, ~654k tokens, 301 fetches)
against every published Q3 number for this card produced one conclusion that
matters more than the benchmark comparison itself.

### The deficit is not about SLI

| run, box .191, 640x480x16, `demo four` | AmigaMerlin 3.1-R11 | ours (H5 + SGL ICD) | gap |
|---|--:|--:|--:|
| single chip | 116.5 | 92.5 | **-21%** |
| 4-way SLI | 152.6 | 105.0 | **-31%** |

**The single-chip number is the important one.** Every variable except the
driver is pinned — same box, card, game, demo, resolution, colour depth — and we
are still 21% down *before any second chip is involved*. That cannot be a SLI
bug, a scanout bug, or a hardware excuse. The deficit being roughly equal in
both configurations reads as **per-chip submission-path cost**, which points at
the open FIFO-wedge / submission-pacing items (§21-22) rather than anything new.

Caveat worth holding: if the multi-chip scanout defect carries a performance
cost of its own, part of the 4-way half of that gap may be a symptom of it
rather than an independent throughput problem. The single-chip 21% is clean.

### The free experiment the literature hands us

VoodooExtreme's Dec-2000 review is the **only published test of our driver's
actual code lineage** (3dfx's own V5-6000 reference driver). At 1024x768 it
reports **88.4 fps at 16-bit vs 86.1 at 32-bit — a 1.03x gain for halving the
colour depth**, which the reviewer explicitly calls out as a driver bug
("performance in 16-bit color was a bit lackluster... most likely a driver
issue") and says the 5500 shows it too. Community drivers on the same silicon
get a proper **1.20x** (VoodooAlert, 155.1 vs 128.7).

So: **run our driver at 640x480 in 16-bit and again in 32-bit.** If the ratio
comes back near 1.0x we have inherited a documented 3dfx defect and have a named
target; if it comes back near 1.2x, the 21% is ours and lives elsewhere. Pure
fps, no visual verdict, fully automated — but it needs our stack reinstalled.

### The CPU ceiling is now a number, not an inference

AnandTech (Oct 2000) published a Q3 640x480x16 CPU ladder on a GeForce2 GTS:
Athlon 800 = 128, 900 = 137, **1.0 GHz = 144, 1.2 GHz = 162** ("a 1% performance
increase per MHz"). The control sits on the same chart — 1024x768x32 is dead
flat at 83 fps for every CPU from 800 MHz to 1.2 GHz. Interpolating to our
1152 MHz Athlon gives **~158 fps**, and demo four plus XP probably pulls the
real figure to 145-155.

**AmigaMerlin's 152.6 is ~96% of that ceiling. Ours at 105.0 is 66% of it.**
That asymmetry is the whole finding: AmigaMerlin is at the wall and cannot go
faster on this host, while our driver is nowhere near it — so our deficit is
entirely recoverable in software, and our 640x480 result is a legitimate driver
measurement rather than a host measurement.

### Three independent proofs that 640x480 is a CPU wall, not a fill wall

1. **thedodgegarage** (Celeron 1000, 16-bit, 640x480): V4 4500 (1 chip) **83**,
   V5 5500 (2 chips) **81**, V5 6000 (4 chips) **82**. Scaling is zero — very
   slightly negative. Their author: *"the 1000 mhz Celeron isn't feeding the
   Quake 3 game data to the 3dfx video cards fast enough."*
2. **AnandTech** (Athlon 750, 16-bit, 640x480): V5 5500 (2 chips) 83.0 and
   V4 4500 (1 chip) 83.0 — **exactly 1.00x**.
3. **The fill-rate proof.** x86-secret enabled 2x FSAA at 640x480, doubling
   sampled fill work: the 1-chip 4500 lost **49%**, the 2-chip 5500 lost **31%**,
   the 4-chip 6000 lost **3%** (148.2 -> 143.8). A card that barely notices a
   doubling of fill work is not fill-bound. Spec agrees: 4x333 Mpixel/s =
   1.33 Gpixel/s, and 640x480 at 151 fps with 3x overdraw needs 10-20% of it.

### What has never been measured — state this instead of papering over it

- **No published Q3 benchmark of any V5 6000 on an Athlon-class CPU at
  1.0-1.2 GHz.** Every 6000 dataset uses a Celeron 1000, an Athlon XP 2600+/2800+,
  a dual PIII-800, an XP-M at 2.4-2.5 GHz, or a Phenom. Our box sits in a gap.
- **No published 640x480 figure for any modern 6000 recreation at any colour
  depth.** Our 640x480 pair has no direct comparator at all.
- **Nothing whatsoever for a driver built from the leaked H5/Napalm W2K source.**
  That stack appears in no benchmark literature anywhere. **Our numbers are the
  first of their kind**, and AmigaMerlin on the same box is the only valid
  control — which is exactly the design we already ran.
- **No period review of the 6000 exists**; it never shipped. Every 6000 number in
  the world is either the one VoodooExtreme article or a modern retro test.

### Sources actively excluded, with cause

- **gaming2k / tredfx "Athlon 1 GHz 6000" numbers** — denied at source by 3dfx's
  Dave Barron ("We haven't sent any out to anyone"), never archived.
  **Fabricated; do not chase.**
- **The I/ITSEC 1600x1200 4xFSAA demo** — 3dfx taped over the fps counter and
  banned timedemos. Any fps attributed to it is invented.
- **Hartware.de** — its "16-bit" runs use the *Fast* preset while its 32-bit runs
  use High Quality. Not a like-for-like pair.
- **HotHardware** — demo unstated and its own charts are internally inconsistent.
- **PCGH 2017 Rev A-3700** — the card locked up; zero numbers published.
- **ModLabs zx-c64 6000** — Q3 1.11/Demo1, 32bpp, WinME, and a **PCI** card
  (16-24% bus penalty). Four condition mismatches.

**Cross-review variance is ~±20% and that is measured, not assumed**: for the
identical card, CPU, demo and resolution, AnandTech reports 79.5 where PC
Perspective reports 71.3. Only within-article ratios are trustworthy — which is
precisely why the scaling-ratio agreement (2.66x vs 2.66x) is worth more than
any absolute-fps agreement.

---

## 2026-09-04 — the 6000 benchmarks EXACTLY on published data: 2.66x SLI at 1024x768

Ran the single-chip half of the sweep (`ambench.py 0 ... 3,6,8,9`) so our SLI
scaling could be quoted at a fill-bound resolution rather than a CPU-bound one.
AmigaMerlin 3.1-R11, Q3 1.32 `demo four`, 16-bit, vsync off, `.191`.

| resolution | 1 chip | 4-way SLI | scaling |
|---|--:|--:|--:|
| 640x480   | 116.5 | 152.6 | 1.31x |
| 1024x768  |  55.2 | 147.1 | **2.66x** |
| 1280x1024 |  35.1 | 119.4 | **3.40x** |
| 1600x1200 |  24.7 |  71.9 | 2.91x |

### Single-chip is a perfectly straight fill-rate line

19.9 / 19.8 / 19.7 ms per megapixel across 640->1024->1280->1600. Three
independent intervals agreeing to 1% means one VSA-100 here is fill-rate-bound
at EVERY resolution including 640x480, and nothing else is interfering. That is
the cleanest calibration of this board we have ever had, and it is the reference
line against which any future driver regression can be measured.

### It matches the published record to the second decimal

| source | config | 1024x768 scaling |
|---|---|--:|
| x86-secret 2005 (V5 6000 vs V4 4500, Athlon XP 2800+, 32-bit max) | real prototype | **2.66x** |
| **ours** (AmigaMerlin 3.1-R11, Athlon 1152, 16-bit) | Strange God recreation | **2.66x** |
| GamersNexus 2023 (same board MODEL as ours, XP 2600+, 32-bit trilinear max) | VRG 1.05.04 | 3.46x |

The x86-secret agreement is exact. GamersNexus reads higher because their
heavier settings (32-bit textures, trilinear, max detail) push 1024x768 further
into fill-bound territory — our equivalent point is 1280x1024, where we measure
**3.40x** against their 3.46x. Both are near the 4x theoretical ceiling.

**So the board, in AmigaMerlin's hands, is performing exactly as the published
record says a Voodoo5 6000 should.** Absolute numbers beat every published
figure at every resolution (152.6/150.0/147.1/119.4 vs x86-secret's
148.2/141.8/130.3/92.1) despite a CPU roughly half the clock, because we run
16-bit and they ran 32-bit at max detail — VoodooAlert's controlled pair on this
card puts that difference at 1.20x.

### Two independent confirmations of the CPU-bound finding

- x86-secret states it outright for 640x480: the 5500 and the 6000 come out
  level, *"was hier auf eine Limitierung seitens der CPU schliessen laesst"* —
  and that was on an **Athlon XP 2800+**. If a 2.1 GHz Barton is CPU-bound at
  640x480, a 1.15 GHz Athlon certainly is.
- Their 640x480 4-way scaling is **1.34x** (148.2/110.2). We measure **1.31x**.
  Within 3%. The 1.30x reported earlier in this session was therefore never a
  defect — it is the correct answer to a question asked at the wrong resolution.

### The one anomaly worth chasing

**Scaling PEAKS at 1280x1024 (3.40x) and falls back to 2.91x at 1600x1200.**
Single-chip stays perfectly linear there (19.7 ms/Mpx), so the loss is in the
4-way path specifically, not in the chip. It is not VRAM: in 128MB mode each
chip holds only its own bands, so 1600x1200x16 front+back+depth is ~2.9 MB of
the 32 MB per chip. Same direction as the rising marginal cost recorded in the
resolution-sweep entry above. Unexplained; a real 4-way-only ceiling above
1.3 Mpx.

---

## 2026-09-04 — the skew bits are NAMED IN 3dfx's OWN CODE: an undocumented heat erratum

The `vidProcCfg` diff between the working AmigaMerlin stack and our skewing one
was `0x30000000` = BIT(28) | BIT(29). Both bits are now traced to source.

**Decoding the two live values** against the `vidProcCfg` table in
`Displays/H5/H3DEFS.H:1174-1226`:

| value | bits set | meaning |
|---|---|---|
| AmigaMerlin `03E60101` | 0,8,17,18,21,22,23,24,25 | VIDEO_PROCESSOR_EN, OVERLAY_EN, OVERLAY_FILTER_4X4, DESKTOP_PIXEL_RGB565, OVERLAY_PIXEL_RGB565D, DESKTOP_TILED_EN, OVERLAY_TILED_EN |
| ours `33E60101` | the same **plus 28 and 29** | + BIT(28) (**unnamed**) + `SST_OVERLAY_EACH_VSYNC` |

BIT(29) is `SST_OVERLAY_EACH_VSYNC`. **BIT(28) has no name in ANY of the six
copies of `H3DEFS.H` in this tree** — it is a consistent gap between
`SST_CURSOR_EN` (27) and `SST_OVERLAY_EACH_VSYNC` (29). An undocumented bit.

### Who sets them, and why — `Miniport/H5/h3modeset.c:667-672`

```c
// Set Bit 28 and 29 on Napalm boards
// This fixes a problem we were seeing with high-res modes in a heated environment.
if ((IS_NAPALM) /*&& (66 == HwDeviceExtension->PciSpeed)*/)
    temp |= (BIT(28) | BIT(29));
else
    temp &= ~(BIT(28) | BIT(29));
```

3dfx's own comment. These bits are an **erratum workaround for high-resolution
modes in a hot chassis** — almost certainly a scanout prefetch/fetch-threshold
tweak, which is exactly the class of change that would shift when a chip latches
its scanout data. Note the **commented-out `66 == PciSpeed` gate**: this was
once conditional on a 66 MHz PCI bus and someone at 3dfx widened it to every
Napalm board.

### Why the working 5500 does not disprove it

`IS_NAPALM` is `(0x06 <= PCIDeviceID)` (`Miniport/H5/H3.H:320`) and BOTH the V5
5500 and the 6000 are `DEV_0009`, so `.143` sets these same bits and its 2-way
SLI is clean. The bits are therefore **not sufficient on their own**.

**Do not call the AmigaMerlin comparison an A/B — it is not one.** "Bits clear"
was only ever observed under a *different driver*, which moved `pllCtrl0` at the
same time (below). One board, yes; one variable, no. A scanout-timing
perturbation that 2 chips absorb and 4 chips (two of them behind a HiNT bridge)
do not would be consistent with every observation here — but so would the
refresh difference, and nothing yet separates them.

### The competing hypothesis, and the 2x2 that separates them

The dump showed only ONE other register differing: `pllCtrl0`. Decoding it with
the VSA-100 PLL formula `f = 14.31818 * (N+2) / ((M+2) * 2^K)`, where
`N = bits[15:8]`, `M = bits[7:2]`, `K = bits[1:0]`, settles what it was:

| | `pllCtrl0` | N / M / K | pixel clock | VESA 640x480 |
|---|---|---|--:|---|
| AmigaMerlin | `0000D137` | 209 / 13 / 3 | **25.176 MHz** | 25.175 = **60 Hz** |
| ours | `0000B31F` | 179 / 7 / 3 | **35.994 MHz** | 36.000 = **85 Hz** |

Three-decimal agreement, so this is certain rather than inferred.

**Where these two numbers came from — this matters, and a cross-check caught it.**
The benchmark harness `ambench.py` pins refresh (`FX_GLIDE_REFRESH=60` AND
`+set r_displayRefresh 60`), but the register dumps were NOT taken under it — they
came from the trial scripts (`trial_setup.py`, `ringrun.py`, `ringtrial.py`),
none of which set a refresh at all, so those runs took the ICD's own
per-resolution default of 85 Hz. The AmigaMerlin dump, by contrast, was taken
while `FX_GLIDE_REFRESH` had been forced to 60 to stop the monitor going out of
range. **So the 60-vs-85 difference is a configuration difference this session
introduced between the two captures, not an intrinsic property of either
driver.** That makes it easier to control for, and it means any future capture
must pin refresh explicitly or the comparison is worthless.

**The AmigaMerlin comparison run changed TWO things at once** — the erratum bits AND
the pixel clock, by a factor of 1.43. And **refresh rate is itself a
scanout-timing variable**: at 85 Hz each chip has 30% less time per pixel, so
less margin for inter-chip skew. Neither cause is isolated.

The decisive experiment is a 2x2, and every cell is reachable by poking IO
`0x05C` and setting the refresh — **no miniport rebuild, which matters because
the Wine build tree is still unusable**:

| | bits 28/29 SET | bits 28/29 CLEAR |
|---|---|---|
| **85 Hz** | known: SKEWED | ? |
| **60 Hz** | ? | AmigaMerlin-equivalent |

If the "60 Hz + bits set" cell is clean, refresh is the cause and the erratum
bits are innocent. If "85 Hz + bits clear" is clean, the bits are the cause.

---

## 2026-09-04 — the V5 6000 is CPU-bound to 1024x768, and the fill wall is gradual

Full eight-point Q3 resolution sweep on `.191` under AmigaMerlin 3.1-R11, 4-way
SLI, `demo four`, 16-bit, **vsync off** (`FX_GLIDE_SWAPINTERVAL=0` AND
`r_swapInterval 0` — both, because the Glide env var alone does not reach the
engine's own swap logic). Automated, completion+fps as the pass metric:
`tools/v56k/trials/ambench.py 5 "<tag>" 2,3,4,5,6,7,8,9`.

| resolution | Mpx | fps | ms/frame | marginal ms/Mpx |
|---|--:|--:|--:|--:|
| 512x384   | 0.197 | 147.6 | 6.775 | - |
| 640x480   | 0.307 | **152.6** | 6.553 | - |
| 800x600   | 0.480 | 150.0 | 6.667 | 0.66 |
| 960x720   | 0.691 | 147.9 | 6.761 | 0.45 |
| 1024x768  | 0.786 | 147.1 | 6.798 | 0.39 |
| 1152x864  | 0.995 | 138.7 | 7.210 | 1.97 |
| 1280x1024 | 1.311 | 119.4 | 8.375 | 3.70 |
| 1600x1200 | 1.920 | 71.9  | 13.908 | 9.08 |

**512x384 is SLOWER than 640x480 (147.6 vs 152.6).** That is the tell: below
1 Mpx nothing here is measuring the card at all. The spread across 512-1024 is
147-153 fps, which is run-to-run noise (~3%) on a flat line, so treat those five
points as ONE number. Fitting 640-1024 gives `t = 6.41 ms + 0.50 ms/Mpx`, i.e.
a **CPU ceiling of ~156 fps** on this Athlon 1152 / nForce2. A 2.6x pixel
increase costs 3.6% of the frame rate.

**There is no single knee — the marginal cost climbs monotonically** (0.39 →
1.97 → 3.70 → 9.08 ms/Mpx). The first sweep only had 640/800/1024/1280 and made
1280x1024 look like a threshold, which suggested the databook's "1280 needs 2x
mode" scanout note. Adding 1152x864 and 1600x1200 killed that reading: the
departure from flat begins at 1152x864, and the per-pixel cost keeps rising
after it. A hard mode threshold would show one step and then a constant slope.
A rising slope is saturation, not a switch.

Practical consequence for benchmarking this card: **any Q3 number at or below
1024x768 is a CPU benchmark, not a card benchmark.** Comparisons against period
published numbers are only meaningful at 1280x1024 and 1600x1200, where the card
is actually the limit — and that is exactly where period reviews of the 6000 are
thinnest. Bench the 6000 at 1600x1200, or measure nothing.

---

## 2026-09-04 — AmigaMerlin RUNS 4-WAY SLI CORRECTLY ON THIS BOARD. The bug is ours.

The single most important result of the session, and it ends weeks of ambiguity
about whether the Voodoo 5 6000 recreation can do multi-chip at all.

**AmigaMerlin 3.1-R11 was installed on `.191` alongside our stack and it renders
4-way SLI with NO skew**, verified on the monitor by the operator. So the board
is fine, the HiNT bridge is fine, the analog combine is fine — **the scanout
defect is in OUR driver.** Stop looking for a hardware excuse.

### Measured, automated (timedemo completion + fps, no visual judgement needed)

| driver | single-chip | 4-way SLI | SLI scaling |
|---|--:|--:|--:|
| **AmigaMerlin 3.1-R11** | 116.5 fps | **151.5 fps** | **1.30x** |
| ours (H5 + SGL ICD 0.5.0) | 92.5 fps | 105.0 fps | 1.14x |

Q3 1.32c `demo four`, 640x480x16, vsync off, Athlon 1152 / nForce2.
AmigaMerlin is faster in BOTH configurations and its SLI actually scales.

### The pass/fail metric that needs no eyes

Whether the timedemo **completes and prints an fps line** is a perfectly good
automated health check — a driver that wedges the card never gets there. That is
how both rows above were produced without anyone watching the screen.
`tools/v56k/trials/ambench.py`.

### The register diff — same board, same 4-way config, one works

Captured live with `fxscan2 dump` in both stacks:

| register | AmigaMerlin (CORRECT) | ours (SKEWED) |
|---|---|---|
| `vidProcCfg` | `03E60101` | `33E60101` |
| `pllCtrl0` | `0000D137` | `0000B31F` |

Everything else — `vidScreenSize`, `vidDesktopStride`, `vidDesktopStart`,
`vidOvlEndCoord`, `lfbMemoryConfig`, `vidOverlayDudx`, `vidOvlDudxOffSrcW` — is
IDENTICAL between the two, and identical across all four chips in both. Even
`miscInit0` diverges the same way in both (master `077C0000`, slaves `0`), which
independently confirms the Y-origin divergence is by design.

**`vidProcCfg` differs by exactly `0x30000000` — bits 28 and 29, set in ours and
clear in AmigaMerlin.** That is the prime candidate and it is directly pokeable
(IO offset 0x05C) for a no-rebuild trial.

`pllCtrl0` differs because the two stacks request different refresh rates (ours
drives the ICD's per-resolution 85 Hz, AmigaMerlin ran at 60 Hz here), so that
one is probably a consequence, not a cause — but it has not been eliminated.

### Installing AmigaMerlin, for the record

Extract `amigamerlin_3.1_r11.exe` (7-Zip; the payload is a plain 7z at offset
78848) and install `driver2k/3dfxvs.inf` headlessly with `tools/drvupd.c` against
`PCI\VEN_121A&DEV_0009&SUBSYS_0001121A` — its INF has a dedicated `3dfxvsV6`
section, *"AMIGAMERLIN 3.1-R11 For Voodoo 5 6000 AGP"*, for exactly that HWID.
Two dialogs must be clicked through even with the signing policy relaxed: the
unsigned-driver "Hardware Installation" warning and a per-file "Confirm File
Replace". Our files survive alongside it (different names: `3dfxv5d.dll` /
`3dfxv5m.sys` vs its `3dfxvs.dll` / `3dfxvsm.sys`), and a full rollback set is
kept at `C:\RETRO_AGENT\am-rollback\`.

**Trap:** AmigaMerlin's INF installs `FX_GLIDE_REFRESH = 75` into
`...\Device0\Glide`, which overrides the per-resolution refresh for EVERY mode
and put the monitor out of range. Delete it (or set 60) before running anything.

## 2026-09-04 (later still) — PROOF no software can see this bug, and the clock theory is DEAD

Three of my own conclusions were wrong. Recording them so nobody rebuilds the
same case.

### The framebuffer is BIT-EXACT PERFECT while the monitor is wrong

`tools/v56k/sligrid.c` draws a static, bit-exact pattern from inside Glide
(it must be a Glide app: `HWCEXT_PCI_OP` is gated on the caller holding
`HWC_EXCLUSIVE`, `HWCEXT.C:2409`). With the monitor visibly skewed and the
colours wrong, its own read-back of the front buffer reported:

```
readback: 0 of 307200 pixels differ (0.0000%)
```

**Zero.** Reads through the master's BAR1 are SLI-gathered by the hardware
(`CFG_SLI_RD_EN` set on every chip), so the card reassembles a flawless image for
any reader. **No screenshot, LFB read, GDI capture or pixel diff can EVER detect
this defect** — that is now proven with a bit-exact test, not inferred. Do not
build another picture-based detector.

### The "chip2 free-running" clock theory is DEAD

An early `fxscan2 phase` run measured chip2 at **+148 ppm** while chips 1 and 3
held within 0.5 ppm, and a whole hypothesis was built on it (the 4-chip master
`CFG_VIDPLL_SEL` branch W2K dropped). Re-measured from a clean boot, with the
skew fully reproduced:

```
chip1  +0.000 ppm   locked
chip2  +0.093 ppm   locked
chip3  +0.047 ppm   locked
```

**All four chips are locked and the picture is still skewed.** The +148 ppm was
transient and does not reproduce. Clock lock is not the fault, and phase is NOT
a usable proxy metric for it.

### Setting the master's vidpll_sel BLANKS THE SCREEN

Direct PCI-config read from inside Glide exclusive mode confirmed the master
really does differ from Win9x:

```
chip cfgVideoCtrl0 [vidpll_sel]
  0  00000001   FREERUN     <- master, bit 11 CLEAR
  1  00000803   LOCKED
  2  00000803   LOCKED
  3  00000803   LOCKED
```

That is exactly the dropped Win9x branch (`MINIVDD/SLIAA.C:1690`, *"Special Case
4 way where master also needs to sync from slave"*). **But poking bit 11 on the
master produced NO PICTURE AT ALL.** Per Databook 3.4.9 the master's
`SYNC_CLK_IN`/`SYNC_CLK_FB` are grounded, so telling it to slave its PLL to an
undriven input stops its video clock. The Win9x branch presupposes a board that
wires a slave's clock back to the master; this recreation evidently does not.
**Do not apply that patch blind** — `optimized/v56k-sli-scanout-candidates/02-master-vidpll-sel.patch`
is therefore NOT a fix and is retained only as evidence.

### What IS live: vga_vsync_offset

`cfgSliAaMisc[8:0]` — pixels[2:0] | chars[5:3] | hxtra[8:6] — is the **only
inter-chip horizontal alignment knob in the whole stack**. Read from hardware:

```
chip0  cfgSliAaMisc 00000800   [0 0 0 =  0 px]   master
chip1  cfgSliAaMisc 00000827   [7 4 0 = 39 px]
chip2  cfgSliAaMisc 00000827   [7 4 0 = 39 px]
chip3  cfgSliAaMisc 00000827   [7 4 0 = 39 px]
```

The slaves are deliberately run **39 pixels** ahead of the master. Zeroing all
three to 0x800 **visibly MOVED the bands** (still skewed, but different) — so this
register is the live lever, and the remaining question is only its value.

Our config (`dwChips=4, sliEn, !aaEn, analog`) takes Case A of
`SLIAA.C:2489-2515`, whose own comment admits the number is a fudge:

    // The desired value for the hardware is actually
    // vsyncOffsetPixels = 7, vsyncOffsetChars = 3, but the
    // vga_crtc_fast module has a bug in it which causes us to
    // have to bump the vsyncOffsetChars field
    vsyncOffsetPixels = 7; vsyncOffsetChars = 4;      // = 39 px

with a Case B else-branch ("Run slave 8 clocks ahead") at `chars = 5` = 47 px.
So 31 / 39 / 47 are all documented candidates. Sweepable live with
`sligrid --poke <chip>:AC=<val>` (multi-poke support was added for this).

### DANGER: vga_vsync_offset = 31 px HARD-FREEZES the board

Sweeping the field, `pixels=7, chars=3` (= 31 px, `cfgSliAaMisc = 0x81F`) killed
the machine outright — NIC dead, no route to host, physical power cycle needed.
The liveness gate named the step exactly, which is why every hardware sweep must
have one.

**That is the `vga_crtc_fast` bug the driver comment describes, confirmed on
silicon.** `SLIAA.C:2489-2494` says the *desired* value is `pixels=7, chars=3`
but that the module "has a bug in it which causes us to have to bump the
vsyncOffsetChars field" — so 3dfx shipped `chars=4` (39 px). The comment is
accurate and the bump is a genuine, necessary workaround, not a mistake.
**Never program pixels=7 with chars=3.** `tools/v56k/trials/vsyncsweep.py`
skips it permanently.

Values that ran without wedging: 7, 15, 23 px (and the 39 px default).

**Note the earlier research pass "eliminated" vga_vsync_offset on the grounds
that W2K, Win9x and DOS all program it identically. That reasoning is wrong:
identical across ports says nothing about whether the value is right for a board
3dfx never shipped.**

## 2026-09-04 (later) — A scanout flight recorder for the GLIDE path, and four more candidates killed

Follow-on to the entry below. The headline: **a static per-chip register dump
cannot tell "correctly programmed" from "stale but coincidentally equal"** — a
continuous recorder can, and it changed the conclusions.

### The instrument: `fxscan2 ring`

`tools/v56k/fxscan2.c` gained a `ring` command — the Glide-path equivalent of the
display driver's registry flight recorder, because the display driver is not on
this path at all (a Glide fullscreen app makes it release the hardware).

    fxscan2 ring <secs> <interval_ms> <outfile>

Samples every watched register on all four chips and writes a line whenever ANY
of them changes, plus a per-second `HB` heartbeat of each chip's `vidCurrentLine`
so a stalled CRTC is visible. **Every line is flushed** — if the box wedges, the
ring still holds the last state before the wedge, which is the entire point.
Start it BEFORE launching the game so it captures the mode transition.

### What the ring showed that the dump could not

Across the desktop → Glide transition at 640x480, the MASTER receives the full
geometry program and **chips 1-3 receive only `vidProcCfg` and `dacMode`**:

```
6562  0  vidScreenSize     00300400 -> 001E0280     (1024x768 -> 640x480)
6562  0  vidDesktopStride  00000010 -> 0000000A     (16 -> 10 tiles)
6562  0  vidDesktopStart   01E80000 -> 01F60000
6562  0  lfbMemoryConfig   001039C0 -> 000A3D58
6703  0  miscInit0         00000000 -> 077C0000     (yOrigin 479)
6703  1  vidProcCfg        33E60100 -> 33E60101     <- slaves get ONLY this
6703  2  vidProcCfg        33E60100 -> 33E60101
6703  3  vidProcCfg        33E60100 -> 33E60101
```

The pre-launch snapshot shows why the earlier static dump was misleading: with
the desktop at 1024x768 the slaves were sitting at **640x480 left over from the
previous game**. During a 640x480 run they therefore "agree" with the master by
coincidence. **A snapshot cannot distinguish that from correct programming.**

### FOUR candidates killed on hardware — do not re-propose

1. **Slave Y-origin (`miscInit0`) — the divergence is BY DESIGN.** Forcing chips
   1-3 to the master's `077C0000` (yOrigin 479) **BLANKED THE SCREEN** and needed
   a Ctrl-Alt-Del. The master flips its origin (bottom-left for GL); the slaves
   address *compacted band buffers* from 0. **"Slave register != master register"
   is NOT automatically a bug** — that framing drove two whole research passes and
   is wrong for this hardware.
2. **The SLI masks are correct.** 3dfx's own `H5/DOCS/Video SLI AA Configs.xls`
   gives, for "4 chips, analog SLI": `rmask_fetch/rmask_crt = 0x30` on every chip
   and `cmask_fetch/cmask_crt = 0x00/0x10/0x20/0x30` for chips 0-3, with
   `rmask_aafifo=0x0, cmask_aafifo=0xff` and `divide_video = 1`. The driver
   computes exactly this shape at `Miniport/H5/SLIAA.C:2677-2724`
   (`(dwChips-1)<<log2` and `i<<log2`). No discrepancy.
3. **Not tristating hsync in the analog arm is CORRECT.** The same sheet's header
   states the whole table assumes `video_tv_output_en = dac_vsync_float =
   dac_hsync_float = 0`. So the 2/4-way analog arm's *absence* of a
   `CFG_DAC_HSYNC_TRISTATE` write matches the spec; it is not the omission it
   looked like.
4. **Band height 8 is correct at 640x480, and 16 RESETS THE BOARD.** The sheet's
   header says "16-high SLI bands", so 16 was forced via
   `FX_GLIDE_FORCE_SLI_BAND_HEIGHT` — **the box rebooted** (recovered on its own).
   The arithmetic says why: group height = band x chips, and the group must divide
   the screen height. At 640x480 4-way, band 8 -> group 32 -> 480/32 = 15 exactly;
   band 16 -> group 64 -> 480/64 = 7.5. The sheet's "16-high" is the example it was
   written against (at 1024x768, 768/64 = 12, which divides).
   **This also explains Win9x's 4-chip band-height halving** (`DDFXS32.C:1272`,
   "Scott's Sellers suggestion for 4-chip optimization"): it keeps the group height
   dividing the screen height. Glide already computes the equivalent (band=8), so
   the W2K display driver's missing halving never affected the Glide path.

### Also killed earlier in the same session

The SLI hsync handover column (`vidOverlayDudx`, Napalm r1.13 s11.1.21) is 0 on
every chip and poking it **visibly changes the artefact**, so it is a live lever —
but a sweep of eight configurations (0/160/320/480/639 uniform, staggered
160/320/480/639, master-only 320, slaves-only 320) at 640x480 4-way was still
skewed in every one.

### What still stands

**Chip 2 free-runs at +148 ppm** while chips 1 and 3 hold within 0.5 ppm of chip 0
(`fxscan2 phase`), with vertical line phase aligned — i.e. a horizontal error.
The source-verified candidate for it is the 4-chip master `CFG_VIDPLL_SEL` branch
that Win9x has (`MINIVDD/SLIAA.C:1690`, *"Special Case 4 way where master also
needs to sync from slave"*) and the W2K port dropped (`SLIAA.C:3421` has the slave
branch and no else). It is guarded by `4 == dwChips`, so no board 3dfx shipped
could reach it. `CFG_VIDEO_CTRL0` is PCI **config** space, so `fxscan2 poke`
cannot reach it; `HWCEXT_PCI_OP` (0x18) can, but only from a process holding
Glide exclusive mode — i.e. from inside a Glide app (`scratchpad/skew/sligrid.c`
supports `--pci` and `--poke fn:OFF=VAL` for exactly this).

### Operational

Two hardware incidents this session, both from poking a live scanout: one hard
freeze (NIC dead, physical power cycle) from an ungated 8-step sweep, and one
self-recovering reboot from band height 16. **Liveness-gate every sweep** — the
step that breaks it IS the finding. Pattern: `scratchpad/dudxsweep2.py`.

## 2026-09-04 — The V5 6000's SLI band skew: how to SEE per-chip state, and what it is not

The Voodoo 5 6000 (now in `.191`, see `DEPLOY-191-20260904.md`) renders perfectly
and **scans out** wrong in any multi-chip config: horizontal strips displaced
sideways. Single-chip is clean. This entry records the instrument, because the
instrument is the reusable part.

### You cannot photograph this bug with software. Stop trying.

Every readback path reads MEMORY, and reads through the master's BAR1 are
**SLI-gathered in hardware** (`CFG_SLI_RD_EN` is set on every chip in every SLI
arm), so the card reassembles a correct image for any reader. That is why Quake
III's `screenshotJPEG` is pixel-perfect while the monitor is broken. Verified
dead ends, each tested rather than assumed:

- **GDI `SCREENSHOT` during exclusive fullscreen** — garbled, and the garble is
  the CAPTURE, not the bug: captured in **single-chip** mode (visually clean on
  the monitor) it comes back just as interlaced. `gdi_fs_single.png` vs
  `gdi_fs_4way.png`. CLAUDE.md's warning is correct.
- **Windowed 3D + GDI** — the window's client area captures BLACK; a Glide
  fullscreen-exclusive surface never composites into the GDI primary.
- **Per-chip framebuffer readback does not exist**: `GlideMapSlaveChips` aliases
  every slave's FB VA to the master's (`SLIAA.C:1402-1404`), and
  `HWCEXT_MAX_SLAVE_REGS` is 4 — the FB window is never returned to user mode.
- **No alternate output to sample**: the 6000's INF row is `NOTV NOLCD`, and the
  fleet has no capture hardware.

**So the only sensors are per-chip REGISTER state and an eye on the monitor.**

### The instrument: per-chip registers from user mode, NO driver rebuild

`HWCEXT_GET_SLAVE_REGS` (0x19, `HWCEXT.H:565`, handled at `HWCEXT.C:2732`) is
already answered by the SHIPPING `3dfxv5d.dll`. It returns, per chip 0..3, the
VAs of four register windows mapped **read/write** into the calling process — so
you can both read per-chip scanout state and poke it live. Tool:
`scratchpad/fxscan2.c` (`dump` / `diff` / `phase` / `poke`), mingw, run through
the agent.

Sequencing trap: do **not** send `HWCEXT_ALLOCCONTEXT` first. `hwcGetLinearAddr`
(`HWCEXT.C:785-825`) has an "if a GLIDESTATE already exists, return the old
mapping" branch that returns the OLD never-mapped bases and never fills
`glideSlaveRegBase[]` — you get four zeros. Order: `GETLINEARADDR` (0x03) then
`GET_SLAVE_REGS` (0x19). Neither is exclusive-gated, so this runs against a live
fullscreen game. (`HWCEXT_PCI_OP` at `HWCEXT.C:2409` IS exclusive-gated.)

### What the instrument ruled OUT — measured, in the failing state

Read **while Quake III was fullscreen at 640x480 in 4-way SLI**, all four chips
agreed on `vidScreenSize` (640x480), `vidDesktopStride`, `vidProcCfg`,
`vidDesktopStart`, `vidOvlEndCoord`, `lfbMemoryConfig`.

**This kills the "slaves never get `vidScreenSize`" hypothesis** — which was the
leading candidate from two independent research passes, and is what 3dfx's own
comment at `MINIHWC.C:4339` complains about (*"the w2k miniport doesn't copy this
value to the slave chips / so for now re-write it here"*, storing to
`bInfo->regInfo` = the MASTER, which does nothing for chips 1-3). The complaint
is real and the workaround is broken, but during a game `H3SetMode` on each slave
already leaves the right geometry, so it is **not** this bug. A patch for it was
written and then REVERTED on this evidence — do not re-apply it blind.

Divergence at the DESKTOP is a red herring: after a game exits, the slaves keep
the game's geometry (master 1024x768, slaves 640x480) because nothing restores
them. Only the in-game reading counts.

### What survived, and is now the live investigation

1. **`vidOverlayDudx` is 0 on every chip, and 0 is WRONG.** Napalm spec r1.13
   s11.1.21: *"if enhanced video is enabled, this register is defined to be the
   number of active pixels of a scanline before the the driver of dac_hsync is
   switched over from one chip to another"* — and the pin table: *"dac_hsync
   Pullup (for multi-chip only, where dac_hsync gets driven by multiple chips and
   transition occurs in middle of active scanline)"*. Glide hardcodes
   `vidOverlayDudx = 0UL` (`MINIHWC.C:4041`) whenever the app sets its own mode;
   the DirectDraw path sets `cxScreen >> 1` and says why (`DDFXNT.C:2606`, *"set
   this register to have hsync in the middle of the line"*). A Glide game never
   creates a DDraw surface, so it never runs. **Poking 320 into all four chips
   VISIBLY CHANGED the artefact on hardware** — the register is live and is a
   real lever; 320 is not yet the right value for four chips.
2. **The 2/4-way ANALOG SLI arm never tristates hsync.** Census of every
   `CFG_DAC_HSYNC_TRISTATE` write in `SLIAA.C`: 1927, 2609, 2858, 2929, 2950,
   3002, 3024, 3111, 3261, 3332 — none inside the arm at 2677-2731, which is the
   arm this board executes. Every other multi-chip arm leaves one chip driving
   hsync; this one lets all four drive it.
3. **W2K dropped Win9x's 4-chip master `CFG_VIDPLL_SEL`.** Win9x
   `MINIVDD/SLIAA.C:1690-1695` has `else if ((1 == i) && (4 == dwChips))` —
   *"Special Case 4 way where master also needs to sync from slave"* — W2K
   `SLIAA.C:3421` has the slave branch and **no else**. Guarded by `4 == dwChips`,
   so no board 3dfx ever shipped could reach it. Measured consequence, via
   `fxscan2 phase`: **chip2 free-runs +148 ppm** against chip0 while chips 1 and 3
   hold within 0.5 ppm. Patch written (`V56K-MASTERVIDPLL`).

### Corrections to earlier premises in this repo

- **`SSTH3_SLI_AA_CONFIGURATION` cannot select 2-way on this board.** `GPCI.C:1446`
  has no `case 2` and no `case 5` — both fall to `default:`; `GSST.C:1828` forces
  `sliCount=4` when `chipCount==4`; and `EnableSLIAA` refuses any request where
  `dwChips != numUnits` (`SLIAA.C:3510`). It is 4-way or single-chip, nothing else.
- **`FX_GLIDE_ANALOG_SLI=0` does not mean digital.** `GSST.C:2053` ends with an
  unconditional `if (gc->chipCount == 4) gc->bInfo->h3analogSli = 1;` and
  `MINIHWC.C:4277` re-forces it. Analog was active in every skewed trial.
- **`SSTH3_VIDEO_REFRESH_OPTIMIZATION` has zero references in the W2K tree** — it
  exists only in the Win9x MiniVDD. Setting it is a no-op.
- Band height is NOT the cause: Glide programs `SLICTRL chips=4 sli=4 divisor=1
  band=3 renderMask=0x18`, and the same value reaches the miniport, so both sides
  agree at 8 lines.

## 2026-09-04 — `setup-toolchain.sh` succeeds and produces an unusable Wine, if the host has default ACLs

Rebuilding the Wine/VC6/DDK toolchain on this dev host (`~/retro3dfx-toolchain`,
restored offline from the share backup — all 8 pinned inputs SHA256-verified)
finished with `Toolchain ready` and **exit 0**, and every build then died with:

```
wine: could not load kernel32.dll, status c0000135
```

The tarball extracted fine (818 MB, `lib/wine/{i386,x86_64}-windows` both fully
populated, `kernel32.dll` present and readable — `head -c2` returns `MZ`). The
mode bits looked right too: `-rwxr-x---` on `bin/wine`, `-rwxr-x---` on every
`x86_64-unix/*.so`.

**The mode bits were a lie — an ACL mask was clamping them.** `$HOME` here
carries a default ACL, so every extracted file inherited one:

```
$ getfacl wine/lib/wine/x86_64-windows/kernel32.dll
user::rw-
user:voidsstr:rwx       #effective:r--      <-- clamped
user:remote:rwx         #effective:r--      <-- clamped
group::r-x              #effective:r--
mask::r--                                   <-- the clamp
other::---
```

`ls -l` shows the ACL entry, not the effective permission, and the `+` suffix is
the only hint. Execute was stripped from the whole tree, so the loader could not
map its own DLLs.

**Fix — strip the ACLs and let the mode bits be authoritative:**

```bash
TC=$HOME/retro3dfx-toolchain
setfacl -R -b "$TC"
find "$TC" -type d -exec chmod u+rwx {} +
find "$TC" -type f -exec chmod u+rw  {} +
find "$TC/wine/bin" -type f -exec chmod u+x {} +
find "$TC/wine/lib/wine/x86_64-unix" -name '*.so' -exec chmod u+x {} +
```

Windows `.exe`/`.dll` under the prefix do NOT need the Unix execute bit (Wine
maps them itself), so only `wine/bin/*` and the `x86_64-unix/*.so` loaders matter.

**Two traps that cost time on top of it, both mine:**
- `setup-toolchain.sh` guards wineboot with `[ -d "$TC/prefix/drive_c" ]`. Its
  `timeout 180` is not always enough, and a wineboot that dies part-way still
  leaves `drive_c/` behind — so a re-run **skips** the boot and the prefix stays
  unbootable forever. Judge the prefix by
  `drive_c/windows/system32/kernel32.dll`, never by `drive_c` existing.
- `pkill -f "retro3dfx-toolchain/wine"` also matches **the shell running that
  very command** (the pattern appears in its own `bash -c` argv), so it kills
  itself mid-script. Use `wineserver -k` instead.

---

## 2026-09-04 — A staged `install.reg` re-pinned the resolution on every sync, and only GAMESYNC could undo it

**`FLEETRES.EXE` runs from a title's launcher, so it cannot fix anything
GAMESYNC writes AFTER the launcher ran.** `gs_run()` copies a title and then
calls `gs_merge_reg()`, which applies that title's staged `install.reg` — a
byte-identical constant shipped to every monitor on the fleet.

`HalfLife1/install.reg` sets `HKCU\Software\Valve\Half-Life\Settings`
`ScreenWidth`/`ScreenHeight`, and **there is no `Software\Valve\CounterStrike`
key at all** (read live on `.240`), so that one value is the mode for *every*
GoldSrc title on the machine. The file's own comment already records that
Counter-Strike **"ignores -w/-h on the command line for the same reason"** —
i.e. the defect was written down beside the thing causing it and read as a note
about CS rather than as a consequence of the merge order. Measured on `.191`
2026-09-04: **800x600**, on a box whose panel wants 1024x768.

The fix is a resolution pass in the agent (`GAMERES`, v1.81.0), run at the end
of each title's sync **after** `gs_merge_reg()`. That ordering is the whole
mechanism; re-ordering those two calls restores the bug silently.

**Two things worth keeping from building it:**

* **The "how many did you CHANGE" counter earns its keep immediately.** The
  pass reports values changed, and a settled box must report zero — the same
  contract as GAMESYNC's `files_written`. The first hardware run reported
  `4` on every consecutive pass, which named a real bug in seconds:
  `GR_OP_KV` handed its writer the bare value instead of `key=value`, so it
  replaced `ResolutionX=1024` with `1024`; that no longer parses as key=value,
  so the next pass matched nothing and **appended** another `1024`. Three runs
  left Descent 2's `DESCENT.CFG` with six junk lines and no resolution at all,
  and every run reported success. After the fix: **4 → 0 → 0** on `.191`.
* **A test of a helper passes against a broken caller.** The regression guard
  is therefore two-part: `gr_kv_line()` is pinned natively, and a SOURCE
  assertion pins that the `GR_OP_KV` branch actually calls it
  (`tests/python/test_gameres_mirror.py`). The native test alone would have
  gone green on the code that ate the file.

**Refresh rate is per RESOLUTION, not per box** (added the same day). `.191`'s
Gateway VX1120 offers 100 Hz at 1024x768 and 75 at 1280x960, so a single
"monitor refresh" is wrong for one of the two engines running at those two
targets — the same shape as one resolution for eight monitors. Three details
that are not obvious:

* **The EDID ceiling has to be applied when a mode is ADDED, not when it is
  read.** Only the best rate per resolution is kept, so a read-time clamp
  stores the rate the panel cannot sync and then has nothing to fall back to:
  it answers 0 and loses the 100 Hz the monitor really does support.
* **No EDID means no clamp AND no claim.** The answer is 0, which callers read
  as "leave the refresh alone". A 60 fallback there is the staged-constant
  mistake one field to the right, and on an analogue CRT the good outcome of
  guessing is "out of range" on a screen nobody is standing in front of.
* **Most of this library has no refresh setting to write.** Quake II's and
  GoldSrc's binaries carry no refresh cvar at all — only `timerefresh` and
  `r_norefresh` — and UE1 keeps `RefreshRate` solely under
  `[GlideDrv.GlideRenderDevice]`, which is not the device these boxes render
  on. `r_displayRefresh` IS present in every id Tech 3 binary here (quake3,
  ioquake3, jasp, sof2mp, WolfSP). For everything else the only lever that
  reaches the game is the **desktop's own persisted rate**, so the pass raises
  that — upward only, resolution untouched, EDID required, read back rather
  than trusted.

**And a file two mechanisms both write must get the same number from each.**
The launcher rebuilds `fleetres.cfg` at every start; the agent rewrites it
whenever one of its settings is missing. A one-line disagreement — a refresh
rate — makes each rewrite the other's copy forever, which would have destroyed
the `0 value(s) changed` signal that had just caught the DESCENT.CFG bug. Both
sides therefore emit `FR_HZ`, and the desktop raise is what makes that number
the highest the monitor supports.

**A related false alarm, fixed in the same pass.** `validate-staged-library.py`
failed the ENTIRE library on Quake III because `FLEETGL.BAT` uses `%FR_*%`
without calling `FLEETRES.BAT`. It is a **helper** the Play launchers call
*after* `FLEETRES.BAT`, so the variables are already in the environment. The
check now allows a file to inherit `FR_*` from a caller that satisfies the
block, and still fails a helper nobody calls or one whose callers do not.
A validator that cries wolf is one people learn to ignore.

---

## 2026-09-01 — Quake III was on the Intel chip on `.171`, and ioquake3 CANNOT be moved off it

`.171` has a Voodoo 2 pair, and Quake III had never used them. The game ran —
fullscreen, 800x600, right FOV, no error anywhere — on the box's **Intel 865G**.
That is the failure shape this project keeps paying for: the tool reported
success and there was nothing to look at.

**Why nothing selected the card.** A Voodoo 2's INF is `Class=MEDIA`. It does
not drive the desktop, so it registers **no OpenGL ICD**:
`HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\OpenGLdrivers` on that box
contains exactly one subkey, `Intel`. `opengl32.dll` can therefore never route
to it, by design — the card is reached only by an engine that loads 3dfx's
**standalone** GL directly. That DLL is `system32\3dfxvgl.dll` from the Win2K
1.02.00 kit: 336 `gl*` + 24 `wgl*` exports (and 17 `Drv*`), importing
`glide3x.dll`, advertising `GL_ARB_multitexture`, `GL_EXT_compiled_vertex_array`
and `GL_EXT_texture_env_add` — everything Quake III asks for.

Retail `quake3.exe` 1.32c with `seta r_glDriver "3dfxvgl"` picks it up first
try:

```
...assuming '3dfxvgl' is a standalone driver
GL_RENDERER: 3Dfx/Voodoo2/2 TMUs/4 MB/stand-alone (Jan 27 2000)
MODE: -1, 800 x 600 fullscreen hz:60
1260 frames, 29.6 seconds: 42.6 fps      (demo four, 800x600x16)
```

**THE EXPENSIVE PART: ioquake3 has no route to that card at all.** Three
mechanisms were tried on hardware and all three failed *silently*, each landing
back on the Intel 865G with a perfectly healthy-looking log:

| route | why it fails |
|---|---|
| `r_glDriver` | ioquake3 **dropped the cvar**. The `seta` is ignored, no warning. |
| game-local `opengl32.dll` | **`opengl32` is in XP's KnownDLLs**, so the application directory never wins. Copying `3dfxvgl.dll` in as `opengl32.dll` changed nothing. |
| `SDL_VIDEO_GL_DRIVER` | this `SDL.dll` **hardcodes `"OPENGL32.DLL"`** — `strings` finds no such variable name in the binary. |

So on a Voodoo box the engine has to be the retail one. **That does not cost
multiplayer**, which was the reason the staged tree avoided it: both fleet Q3
servers already run `com_legacyprotocol 68`, which retail 1.32c speaks. The
comment in `Play Quake III Arena - retail 1.32c.bat` saying that binary "CANNOT
join the fleet Q3 server" is stale.

**The fix is per box, in the staged tree** — `Games-Library/Quake3-TeamArena/FLEETGL.BAT`,
called by all three launchers, keyed on `system32\3dfxvgl.dll` existing (true
only where the Voodoo 2 driver is installed, so the other seven boxes keep
ioquake3 unchanged). It appends `r_glDriver` plus the 16-bit colour/texture/
depth settings to the mod's `fleetres.cfg` — the file the launcher already
writes fresh at every start, which is exec'd LAST and therefore beats the
latched cvars. Guarded by `tests/python/test_q3_voodoo2_gl.py`.

**Two smaller things worth keeping:**
- `SCREENSHOT 0` on a Voodoo 2 box photographs the **desktop**, not the game:
  the 3D output leaves over the passthrough cable and is not in the primary
  surface. This is a genuine "GDI cannot see it" case, unlike most XP titles.
  Use the engine's own `screenshotJPEG` bind — synthetic `UIKEY` does reach it.
- In an id Tech 3 **in-game** console a line without a leading `/` is sent as
  **chat**, so `timedemo 1` silently became a say. At the MENU console the same
  line runs as a command. Drive benchmarks from the command line instead.

## 2026-09-01 - A NEW V5-6000 BOX (.185), and why "our Glide hangs" was a red herring

A second Voodoo 5 6000 is live on **192.168.1.185** (NSC-AB862B3CF23, XP SP3,
AMD w/ 3DNow!, 511 MB) - `PCI\VEN_121A&DEV_0009&SUBSYS_0001121A`, same board ID
as the .133 card. AmigaMerlin 3.1-R11 was installed on it at 18:11 that day.

Our user-mode stack was deployed there (glide2x 258,048 / glide3x 339,968 /
3dfxogl 708,608 = `retro3dfx 0.5.0`), same set that gave +8.3% on .143.
Quake 3 then died inside `LoadLibrary(3dfxogl.dll)`, and `C:\3dfxogl.log` ended at
`attach: calling grGlideInit()` - i.e. our Glide never returned from init. That
reads exactly like a 4-chip Glide bug (V56K-PLAN item 3, `hwcMapBoard`'s hardcoded
32 MB BAR map).

**It was not ours.** Restoring AmigaMerlin's own files (Mesa 6.3 ICD + retail
glide3x) and re-running the identical Q3 command failed too, one step later, at
`GLW_ChoosePFD`. No Glide of any kind could open a context on that box.

Root cause, found in one registry read:

```
HKLM\SYSTEM\CurrentControlSet\Control\Session Manager
  PendingFileRenameOperations = ... \??\C:\WINDOWS\system32\SET12.tmp
                                  ! \??\C:\WINDOWS\system32\3dfxvs.dll
```

`3dfxvs.dll` in system32 was still the **2001 inbox** driver (689,216 B,
dated 08/17/2001) while `SET12.tmp` (610,240 B, dated at the install) waited for
the next boot. The box was running the **old display driver against
AmigaMerlin's new miniport** - an install that had never been completed. Nothing
user-mode can open a Glide context in that state.

**Rules taken from this:**
- **Before A/B-ing any ICD/Glide on a freshly-driver-installed box, check
  `PendingFileRenameOperations`.** A queued `3dfxvs.dll` means the box has not
  finished its driver install; every 3D result until reboot is noise.
- **Two ICDs failing the same way is the signal.** One failing ICD points at the
  ICD; two independent ones failing at adjacent init steps points at the layer
  underneath both. That A/B cost one command and saved a day of Glide debugging.
- Recorded as fleetbook recipe #21.

### Also: `retro-3dfx/tests/predeploy.sh` was failing for a bogus reason

`toolchain-3dfx/prefix` had become a **real directory holding a stale 30-file
partial copy** of the build tree, instead of the symlink to
`~/retro3dfx-toolchain/prefix` that its siblings (`bin`, `wine`, `devtools`,
`downloads`, `extract`) all are. So the gate's repo-tree-vs-build-tree sync check
compared against a tree that mostly did not exist and reported 21 spurious
`FAIL sync ...` lines plus `DLL not found`. All 30 stale files were byte-identical
to the real tree, so nothing was lost; replaced with the symlink (stale copy kept
at `prefix.stale-copy-20260901`) and the gate returns **PASS**. A gate that fails
for an environment reason trains you to ignore it - check the symlink first.

## 2026-09-01 — `UIKEY` DOES reach an id Tech 3 game in exclusive fullscreen. The rule is about MENUS.

**CLAUDE.md says "id Tech 3 ignores synthetic keyboard input in exclusive
fullscreen", and that measurement (on SoF2) was about a MENU.** In-game the
engine takes synthetic keys fine: at fullscreen 1920x1080 on `.123` and `.240`,
`UIKEY F5` fired a bound `say` and `UIKEY F6` opened the scoreboard, on
ioquake3, on retail Quake II 3.20 and on retail RTCW `WolfMP.exe` alike.

This is what made a **six-box** LAN proof possible with nobody at a keyboard:
give each machine `+exec lan.cfg +connect <ip>:<port>` with
`seta name "Fleet<octet>"` and a `say` bind, and the in-game scoreboard is the
evidence — a chat line sent from one box appearing on another cannot be faked
by a process list or a bound port.

**It does NOT generalise to every engine.** `halo.exe -window` — the obvious
next experiment, since windowing is what unlocks SoF2's typing — reaches Halo's
main menu and then ignores `UICLICK` on MULTIPLAYER *and* `UIKEY DOWN`; the
highlight never leaves CAMPAIGN. Refuted on `.240`, screenshot kept. So the
windowed workaround is an **id Tech 3** workaround, not a fleet-wide one.

## 2026-09-01 — A green server on a port nothing can dial: Tribes 2 had no client, ever.

`tribes2-server` (docker, UDP 28000, TribesNext) has been in every server table
and answering `healthcheck.py` for months, and **there is no Tribes 2 client in
the staged library and none on any fleet box.** `compat.py record` refuses the
title outright because there is no `Games-Library/Tribes2` directory.

"Tribes 2 has never been LAN-tested" therefore never meant a test that failed.
It meant a title nobody staged — and a health check that was, correctly and
uselessly, green the whole time. **A server's own liveness says nothing about
whether anything can reach it**, and this fleet now has one documented case of
exactly that.

## 2026-09-01 — A per-installation value in a staged tree drifts BACK. Halo's CD keys had.

Halo PC allows **one simultaneous player per CD key** and rejects the rest with
the generic *"Your CD Key is invalid"*. Keys were assigned per box on
2026-08-31. On 2026-09-01 `audit_keys.py` found **every live box that has
`halo.exe` carrying the same `DigitalProductID` again** — byte-identical to the
leftover blob on two boxes that do not even have the game. Exactly one machine
could have joined a Halo game, and nothing said so.

The likely mechanism is the one Red Alert 2's `Serial` was fixed for: a
`GAMESYNC` of `Halo\install.reg`, which is copied **byte-identically to every
box** and therefore cannot carry a per-installation value. RA2 generates its
serial **on the box** in the launcher for this reason; Halo does not.

**And verify the post-condition, not the tool's OK.** `assign_keys.py` prints a
fingerprint of the KEY; `audit_keys.py` prints a fingerprint of the resulting
DPID BLOB. They are different hashes of different things and never agree, so
comparing them reads as "the write failed". It had not — a direct `REGREAD` of
the blob on all five boxes is what settled it.

---

## 2026-09-01 — Halo 2 RUNS. Three sessions of "it is DRM-locked" was nobody ever running the game binary.

**Halo 2 for Windows Vista reaches its main menu on `.246` (Win7 32-bit),
fullscreen 1024x768, from the staged launcher, with no crack and without ever
being asked for a product key.** The prior verdict — *"WITHDRAWN, this title
cannot be licensed on this fleet, it needs Vista's Software Licensing
Service"* — was wrong in every part, and each part failed the same way: a
conclusion drawn about **`startup.exe`**, which is not the game.

- **`startup.exe` is the DISC AUTORUN/INSTALLER, not the launcher.** The disc's
  own instructions say *"RUN SETUP.EXE OR STARTUP.EXE"* — to install. Run from
  an *installed* tree it starts an install and fails asking for
  `halo2.exe.dtz`, a compressed disc-only payload no installed tree carries.
  Every inference of the form *"`startup.exe` never creates `halo2.exe`,
  therefore the licence check blocks the game"* was about the installer.
  **Nobody had tried `halo2.exe` itself.** It works.

- **"Files are missing or damaged in the installation directory" WAS TRUE, and
  the tool to prove it was already in the binary.** `startup.exe` writes
  `%TEMP%\startup.log` when **`TNP_LOG`** is set in the environment, and it
  names the file it wanted: `Exiting, launching program
  'C:\Games\Halo2\StartMenu.cab'`. `StartMenu.cab` (994,930 B) is on the disc
  root and was never staged. The message had been recorded in three documents
  as *"THAT MESSAGE IS A LIE"* on the strength of the tree being byte-exact
  against the **library** — which it was; the library was simply missing a file
  the disc has. **Byte-exact against your own staging is not the same as
  complete.**

- **A 6 KB DLL killed the process before `main()` and looked exactly like DRM.**
  The disc's `XP PATCH` ships `dwmapi.dll` **for WinXP and deliberately not for
  Win7** — its own instructions say so in a column. The stub exports one
  function; Vista+ ship a real 67,072-byte `dwmapi.dll`; **a DLL beside the exe
  shadows `system32`**, so on Win7 both `startup.exe` and `halo2.exe` died
  instantly with `0xC0000139 STATUS_ENTRYPOINT_NOT_FOUND` — no dialog, no log,
  no process. That is why the earlier `.246` test "reached the licensing wall":
  **nothing was ever alive to reach it.** Proven by control, not inference —
  dropping Win7's *real* `dwmapi.dll` into the tree brought `startup.exe` back,
  and removing the stub took `halo2.exe` to its menu. It now ships as
  `dwmapi.dll.xpshim` and the launcher places it per box. Same shape as the
  per-box resolution rule: one staged tree, two OS families, no staged constant
  is right.

- **The licensing evidence was all read from the wrong store.**
  `sldl_dll.dll` imports **no `slc.dll`** — it is a self-contained XrML store —
  so `slmgr /dlv all` could never show a Halo 2 SKU no matter what. Running
  `H2V-licr.msi` with `/l*v` shows the opposite of what was recorded: **every
  licence installs**, `SLDLInstallLicense returned: 0` for Halo2 Publishing,
  UL-OOB, UL-PHN and the Product PPD in both OEM and Retail flavours. And the
  `0xC004F050` that condemned the owner's keys came from
  `SoftwareLicensingService.InstallProductKey` — the **Windows product-key
  API**. Halo 2 is not a Windows SKU; it refuses any game key. The two vaulted
  keys are still unused and still undisproved, and their vault tag
  (`verified=BLOCKED … do not re-try`) is now misleading.

- **A loader's error message can be a `%s` bug, not a fact.** `Loader.exe`
  prints `ERROR: Failed to load the executable: %s [%s]` with a **wide string
  through a narrow `%s`**, so it emits only the first character (`h [...]`).
  "Loader.exe refuses `halo2.exe`" was recorded as a property of the loader; it
  was `0xC0000135 DLL_NOT_FOUND` for a missing `d3dx9_31.dll`. Once DirectX was
  installed the same command worked.

**What a box actually needs**, all of which fail as a silent instant exit:
`xlive.dll` (Games for Windows LIVE — `redists\XLiveRedist1.0.6027.msi`, and
its own MSI condition proves it supports **XP SP2+**: `VersionNT = 501 AND
ServicePackLevel >= 2`), `d3dx9_31.dll` (`redists\DXSETUP.exe /silent`), the
VC++ 2005 SxS CRT, and on XP `Loader.exe` to redirect the Vista-only
`ADVAPI32!RegGetValueA` into `Wow.dll`. `.246` had all of it already; `.123`
had **neither** GFWL nor DirectX, both installed from the disc's own redists
with `/qn /norestart REBOOT=ReallySuppress` and `/silent` — no reboot, which
matters because `.123` is unactivated and must never restart.

**Still open:** on `.123` (XP SP3, Radeon HD 3850 AGP 512 MB, sm3.0 — far above
the game's own 128 MB/SM2 floor) `halo2.exe` now loads, holds ~362 MB, takes its
single-instance mutex and creates a fullscreen `Halo 2` window — **and never
paints it.** GDI captures pure black (extrema 0,0,0), `-windowed` gives a titled
window with a black client area, and the process exits on the first keystroke.
That is a real render failure, not a capture limit.

**Provenance, checked the expensive way because the sizes collide.** The disc
carries a `CRACK` folder whose `Startup.exe` is **the same 1,705,336 bytes** as
the retail one — precisely the trap CLAUDE.md warns about. By md5 the staged
file is the **original** (`17ac0bd2215c86bcdb2c688b6baaab18`, vs the crack's
`dcf81e93d7e7d7a3b89fbcf295e4493c`), and all six shim files match the disc's
`CRACK\XP PATCH` copies byte for byte. Nothing from the crack is staged.

**And the media question that started it: all three "copies" are one image.**
`Games/Windows XP/Halo 2 PC/Halo2.iso` and the ISO inside
`Halo 2 Vista + Serial Keys.zip` are **byte-identical** — full md5
`f278f73ae1ee884d65ca0a7d75d62c99` over all 4,110,188,544 bytes, CRC32
`4D6C4FA4` both. The `Inbox/…anikuni…` copy is **the same image still
downloading**: a sparse file, 303 of 400 probes all-zero and **97 of 97
downloaded probes byte-identical** to it. Identical file sizes were the hint;
the sparse map is what made it certain. The `nosTEAM` repack self-describes as
"already cracked" and was refused unexamined.

---

## 2026-09-01 — A disc image can be missing the very protection its exe checks. Comanche 4 and Blue Shift both refused on hardware, for the same reason.

**The version check we already do is only HALF the question.** CLAUDE.md tells
you to read the SafeDisc version before planning around it, because that decides
whether DAEMON Tools 3.47 can help. It does not tell you to ask whether the
IMAGE still carries anything to emulate — and today two titles were taken to
`.143` on the strength of an exe-level audit and both refused.

**COMANCHE 4.** `C4setup\C4.EXE` is **SafeDisc 2.40.011** — a version 3.47
targets — and it is the *intact retail* binary, not a crack (its `.text` is
ciphertext; the `Crack\c4.exe` beside it, the same 2,505,453 bytes, decrypts to
ordinary `55 8b ec` x86, so the crack really is an added folder). It **renders**
— the NovaLogic splash comes up — then says *"Cannot locate the CD-ROM"*, and
kept saying it with all four DAEMON Tools emulation options ON (verified by the
tray checkmarks **and** by `d347bus\Cfg\khjeh` changing) and with the disc's own
`DRVMGT.DLL`/`00000001.TMP` copied into the game directory.

**The media is why.** SafeDisc 2 authenticates by reading sectors that MUST
FAIL, which in a 2352-byte dump survive as sectors whose stored EDC disagrees
with their own bytes:

| image | sectors | bad EDC |
|---|---|---|
| `SystemShock2/_disc/System Shock 2 (USA).bin` | 284,667 | **793** (673 runs, 819–10058) |
| `MaxPayne/_disc/MaxPayne.bin` | 357,635 | **600** (536 runs, 347779–357324) |
| `Comanche.4/FLT-COM4.BIN` | 358,557 | **0** |

The first two are SafeDisc titles that *work* here under DAEMON Tools — the
control, and the reason this is a finding and not an observation. **Emulation
replays a protection the image must still carry; it cannot invent one.**

**BLUE SHIFT, one protection along.** The "try a real mounter" experiment that
had been the last open question was run: the unmodified ISO mounted as
`BLUESHIFT_UK` with the right contents and the game still said *"Wrong disc
inserted."* — with SecuROM emulation on too. Label, CD key and mounter are now
all refuted. The cause: `bshift.exe` is **SecuROM** (sections `.cms_t`/`.cms_d`,
entry point RVA `0x000e8a6d` inside `.cms_t`, entropy 7.17; Razor 1911's own
`.nfo` says `Protection: Securom`), which authenticates by **Data Position
Measurement** — the angular position of sectors on a pressed CD. `Blue Shift.iso`
is exactly 150,257 × 2048: a plain ISO with no raw sectors and no DPM.

**Two transferable rules:**
- **A string search that comes back empty is evidence of a WRAPPER, not evidence
  there is no check.** "Wrong disc inserted." is in neither the game tree nor the
  disc, in ASCII or UTF-16LE, because it lives in the encrypted section.
- **A `.iso` is a THIRD state, not "clean".** 2048-byte sectors have no EDC field,
  so the question is unanswerable from that format — never report it as zero.

Tool: `retro-agent/scripts/fleet/discprotect.py` (`exe` and `image`). Tests:
`tests/python/test_disc_image_carries_protection.py`. Neither title is staged.

---

## 2026-09-01 — `xcopy` through the agent copies NOTHING and returns 0, because it is waiting for a stdin

Not "broken on several fleet XP boxes", which is what three separate pieces of
machinery in this project were built around. `xcopy` asks whether the
destination is a file or a directory and reads the answer from **stdin**;
`EXEC`/`EXECW` run children hidden with no stdin handle, so it exits at that
read having done nothing — no output, no error, exit code 0.

Diagnose it in one command, and the command is the point: ask xcopy for its own
**help**. `EXEC cmd /c xcopy /?` prints *nothing*; `xcopy /? < nul` prints the
full help. That rules out the share, the paths, the quoting and the box in a
single step. The fix is the same redirect: `EXECW 900 cmd /c xcopy "SRC" "DST"
/E /I /Y < nul` turned a silent no-op into `147 File(s) copied` on `.143`.

`cmd /c start /wait "" xcopy ...` also works — a new console brings a stdin with
it — and is the worse fix, because `start` detaches and the exit code you then
check belongs to `start`, not to xcopy.

---

## 2026-09-01 — Halo 2 INSTALLS on XP and still cannot run: the shim fixes the APIs, and nothing can fix the LICENCE. Withdrawn.

Follow-on to yesterday's entry, which stopped one step too early. Everything it
said about the loader and the shim is confirmed and now goes further: the
retail installer runs to completion, and the game still refuses, for a reason
that is neither the media nor the hardware.

### THE INSTALL IS REAL, AND IT WAS DONE THE RIGHT WAY THIS TIME

Installed in the **build VM** (`~/retro-vm/run-build.sh`), not on a fleet box —
the retail `Startup.exe` under `Loader.exe`, "Customize game install" → "Full
install only", ending on **"Halo 2 for Windows Vista has been successfully
installed."** No crack, no key requested at any point. The captured tree is
**byte-exact**: 134 files / 4,563,180,528 bytes, zero missing, zero extra, zero
size mismatches against the guest.

Two mechanics worth keeping:

* **`halo2.exe` is not a file on the disc — `halo2.exe.dtz` IS RAW ZLIB.** It
  begins `78 da` and `zlib.decompressobj()` returns the whole 14.7 MB PE with
  zero `unused_data`. That is how its imports were read before installing.
* **The agent's `DOWNLOAD` caps at `MAX_FRAME_SIZE` = 32 MB** and fails with
  "File too large or error getting size" — a 36-byte text file written in place
  of your data, which looks like a short read, not an error. 28 of the 134
  files are over the cap. Route them through a store-mode volumed archive
  (`7z a -mx0 -v30m`); 7-Zip 9.20's `-tsplit` is READ-ONLY and will not create
  one.

### THE REAL BLOCKER: halo2.exe CONSUMES A SOFTWARE LICENSING RIGHT AT STARTUP

Its import table from `sldl_dll.dll` is the whole story:

    SLDLInitialize, SLDLOpen, SLDLConsumeRight,
    SLDLGetLicensingStatusInformation, SLDLGetSLIDList, SLDLGetInformation

`SLDLConsumeRight` fails with no licence, and the game aborts on a message that
sends you looking in entirely the wrong place:

    "Initialization failed. Either insufficient system resources were found to
     run the game, or game data is missing or damaged."

That says *hardware or data*. It is neither. Measured on **.246**, Windows 7
Professional **32-bit** (so no Wow6432Node redirection excuse), the one box
that needs **no shim at all**:

| step | result |
|---|---|
| `H2V-licr.msi` (the disc's "Halo 2 License Installer Program") | installs; every SLDL custom action returns 1; log ends `Installation success or error status: 0` |
| `slmgr.vbs /dlv all` afterwards | **no Halo 2 SKU exists.** Windows SKUs only |
| genuine owner key via `SoftwareLicensingService.InstallProductKey` | **`0xC004F050`** — SLS rejects it because there is no SKU to bind to |
| `sc query slsvc` | **"The specified service does not exist"** — Win7 runs `sppsvc`, the SUCCESSOR |
| XP (build VM): `sc query slsvc` / `sppsvc` / `slc.dll` | none, none, **absent** |

So Halo 2 Vista needs **Windows Vista specifically** — not "Vista-era APIs",
which the shim genuinely does supply, but Vista's **Software Licensing
Service**. There is no such service on any of the nine machines.

**The key is not disproved.** 25 characters, correct alphabet, rejected by the
OS rather than by the game. Both owner keys are re-tagged `verified=BLOCKED`
with the `0xC004F050` detail so nobody burns another session re-trying them on
XP or Win7.

### AND THIS IS WHY THE DISC PAIRS THE SHIM WITH A CRACK

Yesterday's entry treated `/CRACK/XP PATCH/` and `/CRACK/Startup.exe` as two
unrelated things that happened to share a folder. They are not unrelated: the
shim makes the binaries LOAD, and the 7-byte patch (`call <validate>` →
`mov eax,0x19111911`) is what answers the licence check that no non-Vista
machine can answer. **The shim alone was never sufficient**, and the pairing is
the giveaway. We do not use the crack, so the shim alone is all we have.

### DISPOSITION

Staged, validated (47 titles, 0 failures), **GAMESYNC-deployed to .246 with
`failed_files: 0` and `titles_done 47/47`, 52,183/52,183 MB** — and then
**WITHDRAWN**, because a desktop icon that opens "Initialization failed" is the
Soldier-of-Fortune mistake again. The tree is intact at
`trashbox/Files/Games-Library/Halo2` with the whole measurement in its
`README-FLEET.txt`; restore it if a Vista box ever joins the fleet.

The gate had it right on hardware, for the record: `.123` `.145` `.246` run,
`.240` **no — 1490 MB free, needs 4500**, `.143` **no — CPU lacks sse**, `.133`
**no — CPU lacks sse2**. That GPU floor is not marketing copy either: the
game's own `pccompat.dll` prints it — 128 MB VRAM, pixel shader 2, vertex
shader 2 — when it refuses the VM's Cirrus.

---

## 2026-09-01 — Seven new LAN servers on .132, and four probes that would each have called a healthy one dead

**The brief was "a dedicated LAN server on this host for every staged title",
priority RTCW first.** Quake III, Quake II and SoF2 already had one. RTCW did
not, despite being listed in the game-servers skill's table — it was there
aspirationally ("no directory, no install script, no game data") while the game
was staged and being played box-to-box. Added, with six others:

`rtcw-server` :27963 · `unrealgold-server` :7807 · `doom3-server` :27666 ·
`deusex-server` :7790 · `ssam-tfe-server` :25600 · `ssam-tse-server` :25610 ·
`shogo-server` :27888. The host now runs **24 game servers**, all `enabled`,
linger on.

**RTCW proven two-box:** `.123` and `.240` both joined
`192.168.1.132:27963` from the staged retail tree, appeared in the server's
player list with live pings, took Axis and Allied, **each saw the other's
chat**, and survived the `vstr` rotation from `mp_beach` to `mp_village`.
**DOOM 3 proven two-box:** both boxes in the same `d3dm1` match, same match
clock, both scoreboards showing two players.

### The traps, in order of how much time they would have cost

- **RETAIL RTCW SPEAKS PROTOCOL 60; ioRTCW SPEAKS 61.** `com_legacyprotocol`
  defaults to exactly 60, which is why this works at all. `getstatus`
  advertises `com_protocol\61` and **`getinfo` advertises `protocol\60`** —
  getinfo is the one the client browser filters on. Read the right reply.
- **27963 IS NOT AN ARBITRARY FREE PORT.** The Quake III engine's LAN scan
  broadcasts to `27960..27963` and nowhere else; OpenArena, Quake III and Team
  Arena hold the first three. A server outside that window is invisible in
  RTCW's own LAN browser no matter how healthy it is.
- **`qagame.mp.x86_64.so` comes from the ioRTCW download, not the retail
  paks** (those ship Windows DLLs). Without it: `VM_Create on game failed`,
  which reads like a corrupt install rather than a wrong-platform file.
- **UNREAL 227 AND DEUS EX ANSWER `\info\`, NOT `\status\`.** UT99/UT2004
  answer `\status\` with hostname, maptitle and numplayers; Unreal 227 answers
  the SAME packet with only the basic block — no name, no map, no count — so
  the UT probe renders a healthy server as `? | map=?`.
- **DOOM 3 ANSWERS NEITHER.** id Tech 4's out-of-band message is
  `short 0xFFFF` + NUL-terminated command + long, and its `infoResponse` puts
  the echoed challenge and protocol — **eight raw bytes containing NULs** —
  before the key/value pairs, which therefore start at **offset 23**.
  Splitting from byte 0 puts every value against the wrong key and the server
  reads as nameless.
- **SHOGO SPEAKS GAMESPY ON THE GAME PORT ITSELF** (27888), not port+1 like
  the UT family and Serious Sam.

### Two "it says it is running" failures, both real

- **Shogo: do NOT untick "Communicate with GameSpy" in its wizard.** It reads
  like a dead master uplink; it is the switch for the server's own **query
  responder**. Unticked, `ShogoSrv.exe` binds UDP 27888 and answers nothing at
  all — a listening socket no browser can see, the same shape as the Red
  Faction trap. There is also **one more modal after Finish** ("Power users can
  specify the -go command-line parameter…"): until it is dismissed the window
  list reads "Shogo Server", which looks exactly like a running server while
  the port is unbound. And ShogoSrv commits its settings only on a **clean
  exit**, which a service never gets — so the wizard is driven with xdotool on
  every start (~70 s, `TimeoutStartSec=300`).
- **Serious Sam: `ser_bWaitFirstPlayer = 1` is the shipped default** and means
  the process is up, the log is clean, and the server is not hosting until
  somebody happens to arrive. Both fleet configs set it to 0. Separately,
  **TSE needs `ModEXT.txt` (contents `MP`) at the tree root** or the engine
  loads TFE's module set and dies with `Cannot load DLL file
  'Bin\Entities.dll': Module not found` — naming a file the TSE tree never had.

### Serious Sam's CLIENT needs its connection settings chosen once per box

The `ssam-tfe-server` join was proven from `.240` (server went
`0 players / paused` → `1 player / openplaying`, `player_0 Serious Sam` at
ping 38, live fullscreen play on DesertTemple) — but only after two
client-side screens that a fresh box always shows and that `+connect <ip>`
cannot skip:

1. a modal, *"SeriousSam is starting for the first time…"*
2. a full-screen **CONNECTION SETTINGS** page — *"Before joining a network
   game, you have to adjust your connection parameters"* — with **`LAN
   gaming`** in the list.

Until that is answered the process just sits there, which reads exactly like a
broken server. It IS drivable remotely, and the detail that matters:
**a click only HIGHLIGHTS the row.** The page's own footer says
`Enter - load this`, and that is what loads it. Sequence at 1920x1080:
`UICLICK 960 584` (OK) · `UICLICK 487 463` (LAN gaming) · `UIKEY ENTER` ·
`UICLICK 958 738` (START). Where the choice persists has not been found —
`Scripts/PersistentSymbols.ini` carries no `net_`/`cli_` symbol for it — so it
is per-box until somebody locates it.

### RTCW's limbo menu DOES follow an absolute click

The staged tree's own `Main/autoexec.cfg` says it does not: *"UICLICK sets an
ABSOLUTE pointer position, which that menu does not follow… a fleet box has no
way to pick a team, and a two-box LAN proof cannot get either end into the
game."* Measured again 2026-09-01 at `r_mode 3`, clicking **AXIS** switched
the panel to the SPAWNING tab and clicking **CLOSE** took both clients out of
limbo. What is true is that the coordinates have to come from a screenshot at
the resolution the game is actually running, and that `UIKEY CONSOLE` does not
open RTCW's console from limbo — the keys land in the limbo CHAT box, which
turned out to be the better proof anyway.

### Deus Ex's dedicated server is blocked by a CD check, invisibly

`DEUSEX.EXE -server` runs headless and draws no window, so "is there a window"
proves nothing. Under Wine it stopped dead on a modal titled **"Cd Required At
Startup"** with the process at 0% CPU and its log file 0 bytes —
indistinguishable from a hang. `[Core.System] CdPath` points at
`C:\Games\DeusEx\`, right on a fleet box and meaningless in a container.

### Three tools disagreed about how many servers this host runs

`healthcheck.py` checked **18**, `gameservers.py` knew **17+3**, and
`host-duties.py` — the thing you run after a reboot to ask "is the host back?"
— hand-listed **nine** and answered ALL HOST DUTIES UP. `descent3-server` and
`farcry-server` had been live and absent from healthcheck.py the whole time.
`host-duties.py` now derives its game-server list from `gameservers.py` instead
of keeping a second copy, and `rtcw-server` came off its
`NEVER_INSTALLED_HERE` set — leaving it there would hide a real outage behind
a reassuring word.

### RTCW favourites had to be made local-only

RTCW is a Quake III **engine** but a different **game**, so it shares the `q3`
bucket in the favourites agent — and the deliberate "do not filter a master's
output" rule handed a WolfMP client **sixteen live Quake III Arena servers**,
every one of which refuses it on connect. New `local_only` flag; the list is
now one server, ours.

### Gametype correction

The game-servers skill said RTCW's `g_gametype` was 3=Objective 4=Stopwatch
5=Checkpoint. It is **5=Objective (GT_WOLF), 6=Stopwatch, 7=Checkpoint**, and
the binary says so itself: `strings qagame.mp.x86_64.so` →
`g_gametype %i is out of range, defaulting to GT_WOLF(5)`.

## 2026-08-31 (late) — Halo 2 RUNS ON WINDOWS XP: the blocker is three missing imports, not the PE subsystem; Half-Life 2 is dead on this whole fleet for a reason that has nothing to do with its media

Staging request was Halo 2 + Half-Life 2 + popular HL2 mods. One of the three is
possible. Everything below is measured, not recalled.

### HALO 2's PE SUBSYSTEM IS 4.0 — THE SiN GOLD TEST PASSES, SO THE XP PATCH IS REAL

The standing rule is that `SubsystemVersion >= 6.0` is Vista-only and **XP's
loader refuses it before a single instruction runs** (SiN Gold shipped one and
was unloadable fleet-wide). That test was applied here first, and Halo 2 passes
it outright:

    halo2.exe   MajorOSVersion 4  MajorSubsystemVersion 4  Subsystem 2 (GUI)
                14,677,368 bytes, PE32 i386, 5 sections

So the loader will map it. **Halo 2's Vista dependency is entirely in its import
table**, which is a different and much weaker problem:

    dwmapi.dll   MF.dll   MFPlat.DLL      <- do not exist on XP
    xlive.dll  sldl_dll.dll  d3dx9_31.dll <- ship with the game / its redists

Confirmed absent on real hardware (`.145` and `.123`, both XP SP3): `dwmapi.dll`,
`mf.dll`, `mfplat.dll` and `xlive.dll` are all missing from `system32`;
`d3dx9_31.dll` is already present.

`halo2.exe` is NOT a loose file on the disc — it is `halo2.exe.dtz`, and **a
`.dtz` is raw zlib**: the file begins `78 da` and `zlib.decompressobj()` returns
the whole 14.7 MB executable with zero bytes of `unused_data`. That is how the
PE above was read without installing anything.

### THE XP PATCH IS A PURE API SHIM SET, AND EVERY DLL PROVES IT BY ITS EXPORTS

The patch ships **on the Halo 2 disc itself**, at `/CRACK/XP PATCH/`. A
case-insensitive sweep of the entire share (`-iname '*xp*patch*' '*dwmapi*'
'*mfplat*' '*halo2*' '*h2v*'`) finds **no other copy anywhere**, and
`Files/Game Updates/` has no Halo 2 entry. Its export tables are the evidence
that it is a compatibility shim and not a crack — each DLL exports exactly the
Vista API that XP lacks, and nothing else:

    dwmapi.dll     1 export   DwmEnableComposition
    mf.dll         7 exports  MFCreateMediaSession, MFCreateTopology, MFGetService, ...
    MFPlat.dll     2 exports  MFStartup, MFShutdown
    XTaskDlg.dll   2 exports  TaskDialog, TaskDialogIndirect
    Wow.dll        3 exports  CreateProcessWithTokenW, RegGetValueA, RegGetValueW

`Loader.exe` is a console injector (`CreateProcessW` + `VirtualAllocEx` +
`WriteProcessMemory` + `ResumeThread`, and the only string it carries is
`wow.dll`). It exists because **the retail launcher's problem cannot be fixed by
dropping a DLL next to it**: `Startup.exe` statically imports
`CreateProcessWithTokenW` *from ADVAPI32*, and XP's advapi32 has no such export.
Creating the process suspended lets the import table be redirected to `Wow.dll`
before ntdll's loader ever resolves it.

**Proven on `.123` (Athlon 64 2.4 GHz, Radeon HD 3850, XP SP3), both directions:**

    C:\H2SRC\Startup.exe                              -> EXIT=-1073741511
                                                          = 0xC0000139
                                                          = STATUS_ENTRYPOINT_NOT_FOUND
    Loader.exe C:\H2SRC\Startup.exe                    -> EXIT=0, Startup.exe alive
                                                          at 27,464 K, and a window
                                                          titled "Halo 2 for Windows
                                                          Vista" (class MainWindow)
                                                          rendering its four-item menu

The negative control is the whole point: the identical binary dies at load
without the shim and reaches an interactive installer with it. Prerequisite is
`redists\vcredist.msi` (VC8) — the shims link against MSVCR80/MSVCP80.

**Trap that cost a cycle:** `cmd /c prog & echo EXIT=%errorlevel%` always prints
`EXIT=0`, because `%errorlevel%` expands at parse time, before the program runs.
Use `cmd /v:on /c prog ^& echo EXIT=!errorlevel!`.

### THE SAME DISC ALSO CARRIES AN ACTUAL CRACK, AND IT IS SEVEN BYTES

`/CRACK/Startup.exe` is **byte-for-byte the same SIZE** as the retail
`/Startup.exe` (1,705,336) and a different file — md5 `dcf81e93...` vs
`17ac0bd2...`. This is the "never compare candidate exes by SIZE" rule paying
for itself. `cmp -l` says the difference is **7 bytes in 2 places**:

    file offset 0x7060   e8 74 e6 00 00   ->   b8 11 19 11 19
                         call <validate>       mov eax, 0x19111911
    file offset 0x158    PE OptionalHeader CheckSum, fixed up to match

A call to the licence-validation routine replaced by a constant return. That is
protection removal, it is NOT used, and nothing named CRACK was uploaded to any
box — the shim folder was renamed `XP-COMPAT-SHIM` and the staged `Startup.exe`
md5 was re-checked against the retail hash before transfer.

Also on the disc: `HALO 2 PRODUCT KEYs.txt`, **282 unique well-formed keys**.
Every one uses exactly the Microsoft alphabet `BCDFGHJKMPQRTVWXY2346789`, so the
format check that killed a bad Halo 1 key in seconds does not disqualify these —
but well-formedness is precisely what a keygen produces. **Not used. Ask the
user for keys they own.**

### HALF-LIFE 2 IS UNSTAGEABLE FOR A REASON THAT SURVIVES ANY CHOICE OF MEDIA

The share's `Half.Life.2.PC..WwW.DivX-Es.CoM.ISO` (4,221,749,248 B, volume dated
2004-11-16) is not a retail disc at all. It is **a ripped Steam client directory**:

    /Steam.dll.bak   948,736 B   <- the genuine Valve Steam.dll, renamed aside
    /bin/Steam.dll    61,440 B   <- a 61 KB replacement
    /bin/Steamy.dll   53,248 B   <- not a Valve file
    0 x .gcf                     <- content extracted loose into hl2/ and cstrike/

A legitimate Steam install keeps its content in GCF archives and has no
`Steamy.dll`. This is a no-Steam crack.

**But the decisive fact needs none of that.** There is no Steam client that runs
on any operating system this fleet has: Valve ended Steam support for **Windows
XP and Vista on 2019-01-01**, and for **Windows 7/8/8.1 on 2024-01-01** (the
client embeds Chromium, which dropped those platforms). The fleet is eight XP
boxes and one Windows 7 box. So retail HL2, a Steam key, and a legitimate
purchase are *all* equally unlaunchable here, and **every Source mod goes with
it** — Source mods install under `steamapps/sourcemods` and are launched by
Steam. `Demos & Shareware/HL2_Demo.zip` is no escape either: its
`Half-Life-2-Demo.exe` is a Wise installer whose payload identifies itself as
`Steam Install`.

HL2 is therefore not "blocked on a crack" — it is blocked on a client that
cannot exist on this hardware. Nothing was half-staged.

### WHICH BOXES CAN ACTUALLY TAKE HALO 2

Published minimum is 2.0 GHz / 1 GB / a 128 MB SM2.0 card, and the installed
tree is about 7 GB. Measured against live `HWPROFILE` reads:

    .123  2402 MHz  2047 MB  HD 3850  sm3.0  189,618 MB free   RUN (installer proven here)
    .145  3093 MHz  3316 MB  8400 GS  sm3.0  139,486 MB free   RUN
    .246  3093 MHz  3317 MB  HD 5450  sm3.0  150,801 MB free   RUN - Win7, needs NO shim
    .240  2403 MHz  1022 MB  X800     sm2.0    1,487 MB free   NO - DISK ONLY (needs ~7 GB)
    .143  1000 MHz   511 MB  6800     sm3.0                    NO - cpu and ram
    .171  2793 MHz   509 MB  865G     fixed                    NO - ram, vram, gpu 2 levels short
    .133   701 MHz   255 MB  Ti 4600  sm1.x                    NO - cpu and ram
    .124   845 MHz   511 MB  GF2 GTS  tnl                      NO - everything
    .243   165 MHz                                             NO

**`.240` is refused on free space, not on hardware** — it is otherwise the
fourth capable box, and freeing ~6 GB would let it in. That distinction matters
because the gate reports the limiting factor and "X800 is too slow" would be
wrong.

Intended `requires.json` when the tree exists (`min_os` is `winxp`, not `vista`,
*because* of the shim):

    { "requirements_version": 1, "title": "Halo 2", "year": 2007,
      "min_cpu_mhz": 2000, "min_ram_mb": 1024, "min_vram_mb": 128,
      "disk_mb": 7000, "gpu_feature_level": "sm2.0",
      "cpu_features": ["mmx","sse","sse2"], "min_os": "winxp" }

Blocked only on product keys the user owns. The disc's own installer menu offers
**"INSTALL DEDICATED SERVER FOR HALO 2"**, which is the hook for the `lanservers`
lane if Halo 2 lands.

---

## 2026-08-31 (late) — the last deployed-but-untested cells: Soldier of Fortune has never loaded a level anywhere, and a "locked" DAEMON Tools unit was a leaked process

Closing the remaining never-tested cells on `.124` (GeForce2 GTS, 845 MHz, 511 MB,
XP SP3), `.123`, `.240` and `.246`. Four things worth not re-deriving.

### SOLDIER OF FORTUNE 1 REACHES ITS MENU ON EVERY BOX AND LOADS A LEVEL ON NONE

The staged tree's `README-FLEET.txt` said, in bold prose, *"Single player is fine
without a disc"*. It is not, and it never was. What was actually observed on the
boxes that recorded `verified` was **the ARC main menu rendering full screen** —
which is beautiful, is genuinely hardware OpenGL, and is not a game.

    .123   SoF.exe +map arm1                 -> WON Error! Please insert the SOF CD
    .240   SoF.exe +map nyc1                 -> the identical dialog
    .124   SoF.exe +map nyc1  AND  +newgame  -> the identical dialog, BOTH with a
           foreign disc in the virtual drive AND with device 0 unmounted so the
           CD-ROM drive was empty

`newgame` is a real console command in `SoF.exe`'s string table, so the command
line is not taking a different path from the menu. **The post-condition for this
title is a LOADED LEVEL, not a menu** — that single substitution hid the defect
for a day across four boxes. The staged README has been corrected on the share.

Second `.124` measurement, for whoever tries to click through it next: **the ARC
menu is RELATIVE-MOUSE.** Absolute `UICLICK` reaches the left-hand icon column
(two clicks — the first moves, the second activates) and cannot press START GAME
at all; arrow keys and ENTER do nothing. This is the CLAUDE.md triage table's
"not automatable" row, and recognising it early is worth an hour.

### A "LOCKED" DAEMON TOOLS UNIT WAS A LEAKED daemon.exe FROM AN EARLIER SESSION

`.124` was recorded earlier the same day as having a DAEMON Tools unit that
answered *"Unable to mount image. Unit is locked."* and could not be cleared
without a reboot. It was carrying **a leaked `daemon.exe` (pid 940) plus two
orphaned `cmd.exe`** from that earlier attempt. One `taskkill /f /pid 940` and
the very next mount succeeded first try — and then **four more image swaps in a
row** succeeded with no unmount between them (SeriousSamTFE -> SeriousSamTSE ->
JediAcademy_CD1 -> BF1942_1). So before believing a unit is locked, **list the
processes**: a stuck `daemon.exe` sitting behind an invisible modal looks exactly
like a kernel-level lock and needs no reboot.

### TWO MAP-NAME / INPUT TRAPS THAT COST A LAUNCH EACH

* **Deathmatch Classic's map is `dmc_dm2`, not `dm2`.** `+map dm2` starts the
  engine full screen and then prints `map change failed: 'dm2' not found on
  server` over the lambda screen — which reads as a broken mod, not a typo.
* **The Serious Sam menu takes `UICLICK` but ignores synthetic ENTER** (it reads
  the keyboard through DirectInput). A click selects a list row and highlights
  it; nothing then loads it. Use `SeriousSam.exe +level "Levels\..."` instead —
  `+level`, `+game`, `+connect`, `+script`, `+goto` are all in its string table.

### BF1942: THE MOUNT SUCCEEDS AND THE GAME STILL REFUSES — ON BOTH MOUNTERS

Confirmed on `.124` (DAEMON Tools 3.47) and `.246` (WinCDEmu): the disc image
mounts, the volume label is right (`BF1942_1`), the launcher writes **no**
`mount-error.txt`, and `BF1942.exe` still puts up *"Cannot locate the CD-ROM"*.
That is the SafeDisc 2.80.010 wrapper in `Mods\bf1942\Mod.dll`, not a mount
problem, and mounting it again on a third mounter will not change it.

### `.123` HAS NO OPTICAL DRIVE AT ALL, AND THAT IS `n/a`, NOT `failed`

`wmic logicaldisk where "DriveType=5"` returns *No Instance(s) Available*, so
`HWPROFILE` reports `disc_mount:false`, the gate suppresses both Jedi Academy
shortcuts, and the desktop correctly carries no Jedi Academy icon while the tree
(including its `_disc` image) is fully deployed. Running the launcher by hand
refuses **loudly**, with the boxed banner naming every path it searched and
saying *"this is an INSTALL problem, not a mount problem"*. Nothing is broken;
the remedy is a mounter, and installing one is a driver-class install needing a
reboot, which `.123` (unactivated XP) must not have.

---

## 2026-08-31 — `.240`: a card swap mid-session, a gate that took the ICON off a working game, and three library claims that only ever covered a MENU

Everything below was measured on `.240` (XP SP3, Athlon 64 3300+, 1022 MB).
**Its RADEON 9800 XT was replaced with a RADEON X800 Series part-way through
the session** (`PCI\VEN_1002&DEV_4A4B`), so any `.240` result older than
2026-08-31 17:00 describes a different GPU. `profile_hash` went
`e4f69a245d795af3` -> `4df7d2475bf5722c`; every render verdict recorded here
was re-measured on the X800 afterwards.

### A REFUSED TCP CONNECT ON AN XP AGENT IS NOT PROOF THE AGENT DIED

This wasted two diagnoses. Both failure shapes look identical to a client:

| ports | what it really is |
|---|---|
| 9898/9899/9897 refused **and 139/445 refused** | the whole MACHINE is down |
| 9898/9899/9897 refused, **139/445 OPEN** | the agent is *usually* fine — its accept loop is blocked inside a long `EXEC` and the listen backlog is full, so Windows RSTs new connects (`ECONNREFUSED`) |

The second one was read as "the agent died" and sent an hour into SMB recovery
routes that cannot work (XP Pro workgroup ForceGuest refuses every credential,
including the right one). It came back on its own 12 s later, and `SYSINFO`
then reported an **uptime spanning the whole outage** — which is the cheap
proof it never restarted. **Ask the agent its uptime after it returns before
concluding anything died.** A third occurrence was a genuine auto-update
(1.79.2 -> 1.79.4) and `uptime_seconds` told those apart in one command.

### The gate suppressed the SHORTCUT of a title that was installed and VERIFIED

`gs_gate_allows_title()` already knew a `disk` verdict is not final — it defers
to GAMESYNC's own room check, which credits the tree already on the volume.
`gs_gate_allows_shortcut()` never learned it, **and that is the later call
site**: the tree is on disk and `gs_file_exists(target)` has just confirmed the
launcher is there. Measured:

```
FarCry: SHORTCUT SUPPRESSED "Far Cry" (Play Far Cry.bat)
        - disk: not enough free disk (have 1492 MB, needs 3700)
done: 46/46 title(s) copied, 0 skipped, 0 gated, 0 file error(s)
```

Far Cry occupies **3609 MB of that box's own volume**, which is precisely why
only 1492 MB is free. So the game was installed, previously recorded
`runs=verified`, and left with **no desktop icon** — while `titles_gated` read
**0** and the summary line said nothing was gated at all. Fixed in agent
**1.79.4**; regression
`tests/python/test_gamesync_enumeration.py::test_a_disk_refusal_does_not_suppress_a_SHORTCUT_either`,
verified to fail against the old branch condition.

### The AGP Radeon X800 was not in the capability gate's GPU table at all

`HWPROFILE` reported `feature_level: "unknown"` for the card driving the
screen. The only R4xx row was `0x5D48-0x5D6F` (PCIe R423/R480); the AGP R420
ids `0x4A48-0x4A6F` and the `0x5548-0x557F` block were absent. It fails open,
so nothing was wrongly refused — the gate was simply **blind to that machine's
GPU**, which is worse than it sounds because it is silent. That row also said
`SM3`: **no R4xx has Shader Model 3.0**, the family tops out at SM2.0b, and
SM3.0 was NVIDIA's NV40 differentiator that generation. Both fixed and mirrored
into `scripts/gamegate/rules.py` (agent **1.79.4**).

### THREE library claims that only ever covered reaching a MENU

The same mistake three times, in three different trees. A menu rendering
fullscreen at the right mode is **not** the title working, and a
process-presence or mode-change test scores all three as passing.

* **Opposing Force** — `Opposing Force.bat` reaches its console fullscreen at
  1280x960, and then `map op4ctf_crash` makes `hl.exe` **disappear**: no
  window, no process, desktop snaps back. `-condebug` wrote
  `gearbox\qconsole.log` with box-133's exact signature and nothing after it —
  `Can't register variable mapcyclefile, already defined` / `servercfgfile` /
  `lservercfgfile`. `HOW-TO-RUN.txt` claimed *"gearbox (Opposing Force)
  PROVEN: map op4ctf_crash"* — that proof was **`.171` only**, and
  `op4ctf_crash` is exactly the map that kills it elsewhere. The doc now says
  so; `.123` and `.133` record the same failure.
* **Soldier of Fortune** — the tree's README says *"Single player is fine
  without a disc"*. It is not. `SoF.exe +map nyc1`, a **single-player** map,
  raises the identical modal *"WON Error! Please insert the SOF CD and try
  again."* that the README attributes to multiplayer only. The verified fact
  was only ever that the staged `won_set_key` gets you to the ARC main menu.
  Its menu is also **relative-mouse** — an absolute `UICLICK` at (639,526)
  moved the in-game cursor from (115,281) to (115,328), i.e. by the delta —
  and `UIKEY` reaches neither menu nor modal, so the menu's own New Game path
  needs a human once.
* **BF1942** — and here the *mount* is the thing that was doubted and is
  actually fine. Post-condition verified, not assumed: `wmic logicaldisk`
  shows `F:` DriveType 5 VolumeName `BF1942_1`, and the launcher wrote **no**
  `mount-error.txt`. The game still puts up *"Cannot locate the CD-ROM"*. So
  the disc is present and correct and the refusal is the SafeDisc **2.80.010**
  wrapper in `Mods\bf1942\Mod.dll`. Do not re-litigate this as a mount fault.

### Red Alert 2 / Yuri's Revenge: the shell is ALWAYS 800x600, and that is not a fault

`ScreenWidth`/`ScreenHeight` in `RA2MD.INI` govern **gameplay only**. Proved by
setting 1280x960 and then the launcher's own 1920x1080: an 800x600 menu both
times, the configured mode in-game both times. So an 800x600 menu screenshot is
**not** evidence of a resolution bug, and this title's resolution cannot be
judged from a picture of its menu. (Yuri's Revenge verified in-game at
1920x1080 fullscreen, driven entirely with absolute `UICLICK` — unlike SoF,
this menu is not relative-mouse.)

### A bare ini filename does not go where you think

`FLEETRES.EXE -ini RA2MD.INI ...` with a **relative** name writes
`C:\WINDOWS\RA2MD.INI` — `WritePrivateProfileString` resolves an unqualified
path against the Windows directory. The staged launchers correctly pass
`"%~dp0RA2MD.INI"`; a hand-run command that drops the path silently edits a
file in `C:\WINDOWS` and the game reads the untouched original.

---

## 2026-08-31 — `.133`: a 256-colour screen was photographed in the SHELL's palette, and a modal dialog was scored as a crash

Two separate defects on the same box, both of the project's signature shape:
**the tool reported something and it was believed.**

### 1. `SCREENSHOT` of an 8-bpp display returned the geometry and the WRONG colours

StarCraft, Jedi Knight and Warcraft II all run 640x480x**8**. Every frame came
back the right size, from a live process, with the picture's structure plainly
visible — and every colour nonsense. A previous session had already recorded a
`verified` compat cell on one of those frames, which is how far they get before
anyone notices. Worse than a black frame: a black frame is obviously useless.

**Cause.** On an 8-bpp display `CreateCompatibleBitmap` makes an 8-bpp DDB, so
`BitBlt` copies palette **indices** and `GetDIBits` is the step that must turn
them into RGB. It does that with the palette selected into the HDC it is handed,
and a fresh `CreateCompatibleDC` carries only the 20 static system colours.

**Fix, agent 1.79.1** (`agent/src/screen.c:screen_palette_for_capture`):
`GetSystemPaletteEntries` → `CreatePalette` → `SelectPalette` +
`RealizePalette` into the memory DC before `GetDIBits`, on **both** capture
paths (`SCREENSHOT` and `SCREENDIFF` — a tile diff comparing noise against
noise is the same bug in different clothes). It returns NULL above 8 bpp so the
normal 16/32-bpp path is byte-for-byte unchanged; `peFlags` is zeroed because
`PC_*` bits make the logical palette *mapped* rather than copied and
reintroduce the very error being removed. Test:
`retro-agent/tests/python/test_screenshot_palette.py`.

**A/B PROVEN on hardware, not inferred.** Same 640x480x8 desktop, same box,
minutes apart: under **1.79.0** the icon labels are black-on-black and only the
20 static colours survive; under **1.79.1/1.79.2** it is full colour and
readable.
`/home/voidsstr/lan-proof/box133/palette_AB_1790_before.png` vs
`…/palette_AB_1792_after.png`.

**THE LIMIT, ALSO MEASURED — do not re-derive it.** A **DirectDraw
exclusive-mode** game programs its 256 entries into the DAC *without* updating
GDI's system palette, so there is nothing correct for GDI to translate with.
StarCraft, Jedi Knight and Warcraft II photograph identically wrong under
1.79.2. So for that class of title a wrong-coloured frame is a **capture**
limit, not a rendering fault, and the geometry in it is real.

### 2. "GDI SCREENSHOT is black" had been copied onto six rows and was false on five

An automated sweep wrote that sentence into `.133`'s `AliensVsPredator`,
`DeusEx`, `JediKnightDF2`, `MasterOfOrionII`, `RedneckRampage` and
`WarcraftII` rows. Re-measured: **only AliensVsPredator is actually black**
(extrema (0,0) across the frame, before and after ESCAPE/SPACE and a 30 s
wait). The other five photograph fine and are now `verified`. The
"GDI returns black on fullscreen" rule is a **Windows 7** fact and a
**per-title** DirectDraw fact; it is not a property of an XP box.

### 3. Max Payne's `-skipstartup` does NOT skip its startup dialog — `-nodialog` does

`MaxPayne` was recorded `failed — "no GAME process after 90s"` on `.133`,
`.123` and `.240`. It was never a crash: retail v1.05 opens
`CMaxPayneStartupDialog` (Play / Options / Parental Lock / Quit) and
`-skipstartup` leaves it up, so `MaxPayne.exe` sits **alive and idle at a modal
dialog forever**. A process-presence sweep cannot tell that from a crash.
Measured three times with the disc mounted: `-nodialog` boots straight to the
main menu in ~30 s, and the game then plays fullscreen at 1280x960.

**Fix went in the SPEC, not the artefact.** `Play Max Payne.bat` is *generated*
from `provisioning/discmount/specs/MaxPayne.json` + the shared mount template,
so a hand-edit of the shipped launcher is erased by the next
`make-mount-launcher.py` run — and `tests/python/test_mount_launcher_template.py`
goes red the moment the two disagree. `GAMEARGS` is now
`-nodialog -skipstartup` in the spec, regenerated and republished, proven by a
purge-free redeploy (`GAMESYNC` `state=done`, `titles_done 41/46`,
`failed_files 0`) plus a cold run with the drive unmounted.

### 4. Two more small ones from the same session

* **`/mnt/retro-share` caches.** An `md5sum` of a file *just* written through
  another mount can read the OLD content and then agree seconds later. Re-read
  before believing a mismatch — and never the other way round.
* **The Unreal `Running.ini` trap applies to Deus Ex too.** A hard `taskkill`
  leaves `System\Running.ini` and the next bare-exe launch comes up as a
  "Deus Ex Recovery Mode" dialog. The staged Play bat deletes it; a raw
  `DeusEx.exe` launch does not. `DeusEx.exe` also **ignores a map name on the
  command line**, so there is no menu bypass that way — unlike `jasp.exe`
  (Jedi Academy), where `+map t1_sour` is the working route past an
  id Tech 3 relative-mouse menu.

---

## 2026-08-31 — `.246`: a parenthesis in `GTITLE` broke Soldier of Fortune II's launcher on EVERY box, and it reported nothing

`Play Soldier of Fortune II.bat` died instantly with

```
] was unexpected at this time.
```

and started **no process at all**. Through the agent this is invisible: the
`EXEC ... start ""` returns success, `WINLIST` shows nothing, and the title
simply never appears — which reads as "the game is broken", not "the launcher
never parsed".

**Cause, line 67 of the staged bat:**

```bat
set "GTITLE=Soldier of Fortune II: Gold (single player)"
```

The script then does `echo [%GTITLE%] ...` **inside `if ... ( ... )` blocks**, so
the `)` inside the expanded variable closes the block early and cmd aborts
before anything runs. **This is the THIRD time this exact character has cost
this project time** — the generated `onboard.cmd` had it with game NAMEs
containing `(BC Romania)`, and the "no parentheses in a generated filename" rule
came from a `.bat` whose *name* contained them. The rule was written about
filenames; the same defect simply moved into a variable's *value*.

**So the rule generalises:** a value that will be `echo`-ed inside a
parenthesised block must not contain `(` or `)` either. Fixed to
`... Gold - single player`; it was the only staged bat with parens in `GTITLE`
(all of them were checked). Verified the whole loop: published to the share,
md5-compared through a *different* mount, launcher purged from the box,
`GAMESYNC` (46/46 titles, `titles_skipped` 0, **`failed_files` 0**) restored a
byte-identical copy, and the game then started — `Soldier of Fortune 2 : Double
Helix`, fullscreen 1024x768.

## 2026-08-31 — `.246`: Serious Sam TFE is an OpenGL-ONLY build, so "just use D3D" is not available

`.246` (Radeon HD 5450, Win7) fails Serious Sam TFE at startup, every time,
before any window:

```
Cannot set display mode!
Serious Sam was unable to find display mode with OpenGL acceleration.
```

The obvious move — force Direct3D, as the sibling TSE does — **cannot work, and
the reason is in the binaries, not the config**:

| | TFE `Bin\Engine.dll` (1,560,576 B) | TSE `Bin\Engine.dll` (1,929,274 B) |
|---|---|---|
| `OpenGL` strings | 18 | 10 |
| `Direct3D` / `d3d8.dll` | **0 / 0** | 5 / 1 |

TFE's engine has **no Direct3D renderer at all**. Three configuration attempts
all failed identically and none could have worked: `sam_iDriver=1` in
`Scripts\PersistentSymbols.ini` (already set by an earlier session),
`sam_iDriver=1` in `Scripts\Game_startup.ini` (held in place with `attrib +r`
so the launcher's rewrite could not clobber it — verified by reading the file
back), and dropping 1920x1080 to 1024x768 in case the OpenGL mode list lacked a
widescreen entry.

Two corollaries worth keeping:

- **`sam_iDriver` is TFE's symbol and does not exist in TSE's exe** (TSE uses a
  different one). The `sam_iDriver=1` line an earlier session wrote into the
  *TSE* tree is therefore a no-op — TSE's Direct3D is the engine's own default,
  not that setting. A per-box fix that appears to work can still be inert.
- TSE runs here at native 1920x1080 and reports the mode in its own window
  title, `Serious Sam (FullScreen 1920x1080)` — the cheapest fullscreen
  evidence available on a box whose GDI capture returns black.

## 2026-08-31 — `.246`: which engines you can PHOTOGRAPH fullscreen, and which you cannot

`.246`'s GDI capture returns a pure-black frame for every exclusive-fullscreen
3D surface, so "is it running?" and "can I photograph it?" are different
questions there. Measured across the whole staged library this session:

| engine | GDI fullscreen | synthetic input reaches it fullscreen | fullscreen capture route |
|---|---|---|---|
| GLQuake / Hexen II family | black | **yes** | `~`, `bind F12 screenshot` → `id1\quakeNN.tga` |
| id Tech 3 (Quake III, RTCW) | black | **yes** | `~`, `screenshotJPEG` → `<mod>\screenshots` |
| Quake II | black | yes | staged `bind F11 screenshot` → `baseq2\scrnshot` |
| Unreal Tournament 436/469e | black (436) / **captures** (469e) | yes | `F11=Shot` → `System\Shot####.bmp` |
| **GoldSrc** (HL, CS, TFC, DMC, OpFor) | black | **NO** | none found — windowed only |
| **Serious Engine** (TSE) | black | **NO** | none found — window title states the mode |
| DirectDraw (Tiberian Sun, Yuri's Revenge) | **captures fine** | yes | plain `SCREENSHOT` |

The two `NO` rows are the ones that matter: on GoldSrc and Serious Engine you
cannot get a fullscreen frame *at all* on this box, because you can neither
BitBlt the surface nor reach the engine's own screenshot command. A windowed
frame proves the title renders but **not** that it survives the exclusive-mode
set, so those cells are honestly `runs`, never `verified` — and the limitation
is CAPTURE, not the game. UT 469e is the useful exception: its D3D9 path
photographs fine fullscreen, while 436's OpenGL path does not.

## 2026-08-31 — `.246`: Counter-Strike 1.6 joins a server WINDOWED and stalls FULLSCREEN

Same command line, one token different:

```
hl.exe -game cstrike -window ... +connect 192.168.1.132:27018   -> joins, plays
hl.exe -game cstrike -full   ... +connect 192.168.1.132:27018   -> hangs
```

Fullscreen the client logs `Connection accepted by <server>` and then **nothing
further** — no `BUILD ... SERVER`, no `connected`, black screen indefinitely.
Reproduced against `:27015`, `:27018` and `:27019`, and at both 1920x1080 and
1024x768, so it is **not** the resolution: the mode set itself succeeds
(`DISPLAYCFG` really changed to 1024x768). One fullscreen run did reach
`connected` and was then dropped with `timed out`.

**A retracted conclusion, recorded because it was the expensive kind.** The
first fullscreen attempt happened to target `:27015`, the a2s proxy, and the
hang was written up as "the proxy accepts the handshake but does not forward the
game channel" — which would have been a real bug in the game-server tooling and
sent someone after it. It is false: Half-Life Deathmatch later joined through
the sister proxy `:27020` and the server printed `Player has joined the game`.
**The proxies forward fine.** Two variables were changed at once (port *and*
fullscreen) and the wrong one got the blame — the project's standing warning
about phantom bug reports, in its natural habitat.

## 2026-08-31 — `.246`: the HalfLife1 tree cannot join our Half-Life Deathmatch server; the CounterStrike16 tree can

The client refuses the connection itself, with the reason on screen:

```
This server is using a newer protocol ( 48 ) than your client ( 45 ).
```

`HalfLife1\hl.exe` is the WON build 1.1.0.8 (protocol 45). `CounterStrike16\hl.exe`
is 1.1.2.7/Stdio (protocol 48) and joins the same server without complaint —
in-game on `snark_pit` with a full HUD. The staged `launch.txt` already puts the
"Half-Life Deathmatch" shortcut in the **CounterStrike16** tree, which is
correct and worth not "tidying" into the HalfLife1 tree, where it could never
work. Its target port `:27020` (the a2s proxy) was verified to forward game
traffic, so that launcher needs no change.

## 2026-08-31 — Sizing inside the `FindFirstFile` loop TRUNCATED the library on Win9x: `.243` saw 25 of 46 titles and called it `done`

The user's report was *"the pentium 1 computer needs the compatible games staged
i dont see any games on the desktop"*. Part of that is arithmetic on a 1.2 GB
disk (below). Part of it was a bug that made the machine's library **21 titles
shorter than it is**, silently.

`GAMESYNC STATUS` on `.243` (Win98SE, Pentium 1 165 MHz, agent 1.78.1) read:

```
state=done  titles_done=2  titles_total=25  titles_gated=22  titles_skipped=1
```

The staged library is **46** titles, and the published verdict file for that
box's profile hash says so in its own header (`# titles=46`). Nothing anywhere
said 21 were missing.

**Cause.** `gs_run()` called `gs_dir_size()` — a full recursive walk of a whole
title tree, over the same SMB connection — from *inside* the
`FindFirstFileA`/`FindNextFileA` loop, so the outer search handle stayed open
across minutes of further redirector traffic per title. **The Win9x redirector
does not keep that search context alive**: `FindNextFileA` returns FALSE
partway down the library, the `do { } while (FindNextFileA(...))` loop ends
normally, and the run completes reporting success.

**Why it survived so long:** it cannot happen on XP, and every other box in the
fleet is XP or Win7. `.243` is the only Win9x machine actively syncing.

**Fixed in agent 1.78.3** (`agent/src/gamesync.c`): collect the directory names,
`FindClose`, *then* size them — the handle now lives for one directory listing
instead of the whole sizing pass. And, because this project's signature failure
is a tool reporting success:

* a `FindNextFile` error that is not `ERROR_NO_MORE_FILES` is logged as
  `library enumeration STOPPED EARLY after N title(s)`;
* the `titles[]` cap was a bare `64` in three places and silent; it is now
  `GS_MAX_TITLES` (96) and logs when hit;
* the published verdict file carrying **more** rows than were enumerated is
  flagged — on the box that had the bug that reads *"covers 46 of 25"*, which is
  a free, direct detector.

Pinned by `retro-agent/tests/python/test_gamesync_enumeration.py`; all six
assertions fail against the previous `gamesync.c`.

### What `.243` can actually hold, which is the other half of "no games"

`HWPROFILE`: **C: is 1,220 MB total, 604 MB free.** `GS_FREE_MARGIN` is a flat
**300 MB**, sized in its own comment for XP — so a quarter of this volume is
reserved and the games budget is about **300 MB**. Against that, the six titles
the gate approves measure: Quake1 53, Descent1 31, HexenII 99, MasterOfOrionII
331, ShadowWarrior 377, JediKnightMotS 437 MB.

**So the honest ceiling is three games** — Quake1 + Descent1 + HexenII, 183 MB —
until disk is freed. Two were already on the box; HexenII is the one the
truncation and the numbers between them cost it. The other three cannot fit at
all, and reporting them as "gated" was the second defect (next entry down).

### THE ACTUAL "no games on the desktop": a swept icon is never put back

The engine index (`~/.retro-fleet/gameservers.db`) had walked `.243` at **14:25**
and found:

```
c:\games\Descent1   c:\games\HexenII   c:\games\Quake1
c:\games\HEXEN      c:\games\HERET3TV  c:\STARCRAFT
```

An hour later the desktop held `Retro Agent`, `Retro Chat` and one
`Quake - Software Renderer.pif`. **Hexen II was installed on that machine and
had no icon.** The games were on the box; the icons were in
`C:\retro-desktop-backup`.

`gs_run()` begins with `gs_sweep_desktop()`, which moves **every** `.lnk`/`.pif`/
`.url` off both desktops — and the only call to `gs_make_game_shortcut()` is
inside the copy branch:

```c
if (gs_copy_tree(src, dst)) {
    ok_titles++;
    gs_merge_reg(dst, titles[i]);
    gs_make_game_shortcut(dst, titles[i]);   /* <-- the ONLY caller */
}
```

So **the first sync that gates or skips an installed title deletes its icons
permanently.** Every later sync gates or skips it again, and nothing ever puts
them back. That is a far better explanation of the user's report than anything
about staging, and it is fleet-wide, not a `.243` quirk — any box whose disk
fills, or whose library grows past what fits, quietly loses the icons of games
it still has.

**Fixed in agent 1.79.0**: both `continue` paths now call
`gs_restore_shortcuts_if_installed()`, which rebuilds the shortcuts from the
DEPLOYED tree's own `launch.txt` when `C:\Games\<title>` exists.

**Why this is safe for a GATED title, which is the non-obvious part.**
`gs_make_game_shortcut()` goes line by line through `gs_shortcut_from_line()`,
which asks `gs_gate_allows_shortcut()` **per shortcut**, and
`gg_req_parse_shortcut()` parses the title-level requirements first and then
overlays the shortcut's own. So a title-level hard NO still suppresses every one
of its icons, and a per-shortcut floor suppresses only the icon that fails it —
on a box with no 3D, Hexen II gets its software-renderer shortcut back and none
of its three OpenGL ones. The gate stays the authority; the icons stop being
collateral damage.

### ...and the fix will NOT self-apply, because the marker idles the boot sync

`CLAUDE.md` said *"GAMESYNC re-runs every boot, so it returns by itself once the
box is fixed."* **It does not, and never has.** The startup thread is:

```c
if (gs_file_exists(GS_MARKER)) {              /* C:\RETRO_AGENT\gamesync.done */
    log_msg(LOG_GS, "already provisioned (%s present) - idle", GS_MARKER);
    return 0;
}
```

So a provisioned box does **no** boot-time sync at all: a suppressed shortcut
stays suppressed, a title newly added to the library never reaches the machine,
and `.243` would have kept its two games forever on the strength of a marker
recording a run that had seen 25 of 46 titles. `GAMESYNC RESET` (clears the
marker) then `GAMESYNC START` is required — which is exactly what the staged-game
fix loop's *"then push it to every connected box"* step is, and it is
load-bearing rather than a courtesy. CLAUDE.md corrected.

**Delivery while the box is dark:** both commands are queued in the deferred
task queue (`scripts/retro_enqueue.py 192.168.1.243 "GAMESYNC RESET"` /
`"GAMESYNC START"`), which the chat daemon drains the moment it next connects —
so the re-sync happens on its own when someone powers the machine back on. Note
queued tasks expire after 24 h.

### `EXEC command.com /c find ... > file` KILLS the Win98 agent too — the ban is not just `type`

CLAUDE.md bans `EXEC ... type` for reading a file, on the grounds that EXEC
buffers the child's entire stdout into one frame. So the obvious workaround is
to REDUCE on the box and download the small result:

```
EXEC command.com /c find "to copy; C:" C:\RETRO_AGENT\agent.log > C:\GS1.TXT
```

**That kills the agent as well.** Measured 2026-08-31 19:22 on `.243`, minutes
after a clean boot: `PING`, `HWPROFILE`, `GAMESYNC STATUS` and `DIRLIST` all
answered normally on the same connection; the very next command was the `find`
above, it never returned, and the agent was gone — 139 open, 9897 accepting,
9898/9899 **refused**. Second power-cycle of the day, and the second one caused
by trying to read that log.

Note the redirect means the pipe the agent captures gets **nothing**, so the
"large stdout" explanation does not apply. The output size is not the whole
story; running `command.com` under EXEC to walk a ~300 KB file on a 165 MHz /
127 MB single-threaded agent is enough on its own.

**So on a Win9x box, to read a file, use `DOWNLOAD` — full stop.** It streams as
binary instead of going through the command path. Do not reach for `find`,
`findstr` or `more` as a "safe" reduction; they are not safe here. The other
sanctioned route is `retro_agent.exe -l <path on the share>`.

**Corollary for recovery work: prefer agent-INTERNAL commands.** `REGREAD`,
`REGDELETE`, `UPLOAD`, `DOWNLOAD`, `FILECOPY`, `GAMESYNC`, `RESTART` all run
inside the agent and spawn nothing. On this machine that is the difference
between finishing a job and losing the box for an hour.

### A dead agent on Win98 has NO remote recovery route — confirmed by probing

The agent died mid-session (after a plain `DIRLIST`, not a large read). The
documented signature held exactly:

| port | state |
|---|---|
| 139 | **open** — the OS and networking are perfectly fine |
| 9897 | accepts a socket, never answers a protocol `PING` |
| 9898 / 9899 | refused |

and then 9897 went to refused as well. Every remote route was tried and none
exists: `445` refused, and `nmblookup -A` shows the box registers
`N5R5L9<00>`, `WORKGROUP<00>`, `N5R5L9<03>`, `ADMIN<03>` and **no `<20>`** — no
File Server Service, so there is no SMB share to reach in through either. On
Win9x the `HKLM\...\Run\RetroAgent` value fires only at logon and nothing
supervises the process, so **a dead agent there is strictly a keyboard job**.
Do not spend time looking for a remote way back in.

---

## 2026-08-31 — The capability gate's `disk` rule does NOT credit an already-installed tree, and it runs BEFORE the code written to fix exactly that (.240)

On `.240` (C: 1,578 MB free of 76,285) `FarCry` reads **`gated`, limiting
`disk`, have 1578 / need 3700** — while `C:\Games\FarCry` is **sitting on that
disk**, fully deployed, and its `runs` cell is **`verified`**. The staged tree
measures 3,610 MB, so the title is occupying more than twice the space the gate
says the box does not have.

`gs_run()` (`agent/src/gamesync.c`) asks two different disk questions in the
same loop iteration, and only the second one is right:

```c
/* ~3103: the CAPABILITY GATE - no credit for an existing install */
if (!gs_gate_allows_title(library, titles[i], why, sizeof(why))) {
    log_msg(LOG_GS, "GATED %s - %s", titles[i], why);
    g_gs.gated_titles++;
    continue;                       /* <-- leaves before the credit below */
}

/* ~3120: GAMESYNC's OWN room check - credits it correctly */
if (gs_file_exists(have)) {
    existing = gs_dir_size(have, &nfiles);
    if (existing > 0 && freeb >= 0)
        freeb += existing;          /* "updated, not added" */
}
```

The comment on that second block already states the principle and the incident
that produced it — *"an installed game could never be patched on a full disk: a
6 GB box kept its OLD Unreal Tournament 436 while the patched 469e sat on the
share, skipped for 'needing' a gigabyte it was already using. The server runs
469e and a 436 client cannot join it."* **The gate `continue`s twenty lines
above it and never reaches it.**

**Consequences, in order of how much they matter:**

1. **An installed large title can never be patched once the disk fills.** The
   UT-436 incident is live again on `.240` for every title whose `disk_mb`
   exceeds free space — silently, because a gate skip is a normal log line.
2. **The matrix lies about capability.** `gated` means "this machine cannot run
   it", and `.240` reads `deploy=gated, runs=verified` for FarCry — two cells
   contradicting each other, with the wrong one being the alarming one.
3. `skipped` (did not fit) and `gated` (cannot run it) are deliberately
   different counters with different follow-ups, and this collapses a
   disk-space fact into the capability column.

**The fix belongs at the CALL SITE, not in the rules.** `agent/shared/gamegate.h`
is mirrored by `scripts/gamegate/rules.py` and pinned by
`tests/python/test_gamegate_mirror.py`, which compiles the header and compares
every answer — so changing the `disk` rule breaks the mirror. Credit the
existing tree against `free_mb` in `gs_gate_allows_title()`'s profile for this
title (the same `gs_dir_size(have)` the block below already computes) and the
rules stay untouched.

**NOT FIXED HERE, deliberately:** `.240` went off the network mid-session, so
this could not be verified on hardware, and shipping an unverified agent binary
fleet-wide to fix a reporting defect is a worse trade than reporting it.

---


## 2026-08-31 — `smbclient put` to the NAS stamps the file **Oct 2007**, and GAMESYNC's resume test is size AND mtime

`CLAUDE.md` says the dev host can only write the share through the gvfs mount
and that `smbclient -A` is "not an available route" because the credentials are
root-only. **That is out of date: `fleet-nas-192-168-1-122-user` and
`fleet-nas-192-168-1-122-password` are in the vault**, so

```bash
python3 scripts/fleet/keyvault.py get fleet-nas-192-168-1-122-user   # into a 0600 authfile
smbclient //192.168.1.122/files -A <authfile> -c 'cd "..."; put local remote'
```

works headless — which matters, because the **gvfs mount is a per-login-session
thing and was simply absent** in this session (`/run/user/1000/gvfs/...` did not
exist) while `/mnt/retro-share` is mounted `ro`. That was the only host-side
write path documented, and it was not there.

**But the file it writes carries a write_time of `Wed Oct 31 2007`.** Measured,
deterministic, and independent of the negotiated dialect:

```
opt=''        write_time: Wed Oct 31 05:42:42 PM 2007 EDT
opt='-m SMB3' write_time: Wed Oct 31 05:42:42 PM 2007 EDT
opt='-m SMB2' write_time: Wed Oct 31 05:42:42 PM 2007 EDT
```

The **time of day is correct and the date is 19 years stale**, and a neighbouring
file written by any other route reads a normal 2026 date — so this is the NAS's
set-file-time handling for smbclient, not a clock problem on either end.

**Why this is dangerous rather than untidy.** Since agent **v1.62.0**
`gs_copy_file()` skips a file only when size **AND** last-write time match, and
it stamps the destination with the SOURCE's mtime. A staged file whose source
mtime is frozen at 2007 is self-consistent, so it deploys once and then looks
settled forever — and **the next same-size edit published the same way is
skipped on every box, silently, with `state=done, failed_files: 0`.** That is
exactly the half-applied-patch failure v1.62.0 was written to end, re-entering
through the publishing tool instead of through the sync.

Nothing was lost this time only because the edit changed the size
(9,473 -> 11,017 bytes). **So: after any `smbclient put` into `Games-Library`,
either make sure the size changed, or restamp the file from a Windows box
(`copy /Y` through a temp name restamps it to now) — and verify with
`smbclient -c allinfo`, never by assuming the put was faithful.**

---


## 2026-08-31 — `.133` corroborates the Gearbox-mod diagnosis on a SECOND box, and three details the `.143`/`.123` write-ups do not have

The Blue Shift / Opposing Force entries below were reached independently on
**`.133`** (P3-DUAL, 701 MHz, 255 MB, GeForce4 Ti 4600) and every measurement
agrees, which upgrades that diagnosis from "one box" to "the staged tree".
Three things `.133` adds:

* **The staged tree ships the PROOF of what the original install was.**
  `bshift/qconsole.log` is dated 2026-08-27 and was captured on the machine the
  tree was built from (`D:\blue-shift\`). It records `Protocol version 40`,
  `Exe build: 02:23:49 Feb 28 2001 (1588)`, and the mod loading as
  `cldll - 0`, `nomodels - 1`, `Adding: D:\blue-shift\bshift\dlls\bshift.dll`.
  The tree's engine is **protocol 45, build 1792**, and the staged
  `liblist.gam` says `cldll "1"` and `gamedll "dlls\hl.dll"`. So the graft is
  documented inside the library itself — nobody had to guess the original
  configuration, and nobody had read the file.
* **`bsinstall.EXE` is NOT a Wise/InstallShield/cab archive** — the entry below
  calls it Wise. Scanned byte-for-byte for `MSCF` (cab), `ISc(` (InstallShield),
  `PK\x03\x04` and `Rar!`: **zero hits anywhere in all 49,023,877 bytes.** It
  cannot be unpacked on the Linux host by any of the usual routes, so the
  re-stage genuinely needs the installer RUN on a Windows box. Worth knowing
  before someone spends an hour on `7z x`.
* **Opposing Force dies on its own MULTIPLAYER maps too**, not only SP: measured
  `op4_bootcamp` DEAD alongside `of0a0` and `of1a1`. And the engine names the
  fault in `gearbox/qconsole.log` (`-condebug`, 210 bytes total) before dying:

  ```
  ]map of0a0
  Can't register variable mapcyclefile, already defined
  Can't register variable servercfgfile, already defined
  Can't register variable lservercfgfile, already defined
  ```

  **TFC's log through the identical path has no such lines and 2fort loads**, so
  this is a positive signature rather than noise: `opfor.dll` re-registers cvars
  that build 1792 already owns. Note the staged `opfor.dll` is 1,519,685 B while
  the retail ISO's is 1,450,047 B — the staged one is a LATER build, so "revert
  to retail" is not the remedy.

### The reverse trap: substituting valve's DLLs makes it look *more* broken, in a different place

Recorded because it wasted a cycle. With bshift's own `client.dll` the engine
access-violates at **init**; swap in valve's and it survives init and 60 s at the
console, so the natural next move is to swap the gamedll too — at which point it
hard-crashes with `0xC0000005` and the console log stops at `]map ba_tram1` with
**no** version-mismatch banner. The banner is the useful message and the
substitution *suppresses* it. Keep the mod's own gamedll while diagnosing.

## 2026-08-31 — `.133` renders UT2004 fullscreen and in-game while the capability gate calls it a HARD NO

`scripts/gamegate` gives profile `b65fa1fee4df292c` the verdict **`no`**,
`limiting=cpu_mhz`, *"CPU too slow (have 701 MHz, needs 1000)"*. Measured on the
box the same afternoon: UT2004 runs **fullscreen at 1280x960x32**, main menu and
then **in-game on DM-Rankin** ("Press [Fire] to join the match!"), 114 MB working
set, stable across 150 s of observation. Screenshots are on both cells in the
compat DB.

This is a **`no`, not a `marginal`** — 701/1000 is 30 % below, outside the 25 %
band — so the gate never escalated it and no LLM ever saw it. That is the gate
working as designed and still being wrong, which is the case the 25 % band cannot
catch by itself. It is a pending **user decision** on lowering `min_cpu_mhz`, not
a bug to patch silently. Note `min_ram_mb` is 256 and the box has **255**, so
lowering only the clock still leaves a second unmet floor.

**The method note that made it testable:** UT2004's menu is a UE2 GUI driven by
**relative** mouse deltas and does **not** respond to absolute `UICLICK` — the
main menu did not move under a click on "Instant Action". Bypass the menu
entirely from the command line:

```
UT2004.exe "DM-Rankin?Game=XGame.xDeathMatch?NumBots=2?Difficulty=3"
```

That is the UE2 equivalent of id Tech's `+map`, and it turns an "unautomatable
menu" title into a one-command in-game screenshot.

## 2026-08-31 — Tiberian Sun's menu is a FIXED 640x400 shell; a menu screenshot looks exactly like a resolution bug and is not one

On `.133` the staged launcher correctly wrote `SUN.INI` `[Video]
ScreenWidth=1280 ScreenHeight=960` (read back on the box) and the desktop was at
1280x960 — yet the main menu renders as a small 640x400 panel marooned in the
middle of a black screen. That is **Tiberian Sun's normal behaviour**: the
Westwood shell is a fixed-size image and only the in-game map view honours
`ScreenWidth`/`ScreenHeight`. Driven through to a Skirmish (Grand Canyon 2-4) the
match fills the screen properly, sidebar at full 1280x960 height.

So **do not "fix" the resolution from a menu screenshot** on this title, and do
not record it as a fullscreen defect. Its menu *is* absolute-clickable, unlike
UE2's — main menu -> Multiplayer Game -> Skirmish -> OK all worked through
`UICLICK`, which is how the in-game frame was obtained.

## 2026-08-31 — GoldSrc fullscreen IS GDI-capturable on XP; the "black frame" rule is a Windows 7 fact wearing a fleet-wide label (.240/.123/.133/.246)

`Games-Library/HalfLife1/HOW-TO-RUN.txt` tells every agent, without
qualification, that

> The agent's SCREENSHOT command is a GDI BitBlt and captures a black frame from
> an exclusive-fullscreen GoldSrc window.

and sends them to the engine's own `F11` -> `snapshot` bind instead. **That is
true on exactly one box on this fleet, and it is the one that is not XP.**

| box | OS | plain `SCREENSHOT 0` of the fullscreen GoldSrc surface |
|---|---|---|
| .123 | XP SP3 | **captured** — `tfc-123-2fort-1280x960-fullscreen.png`, 1280x960, 2fort in 3D with the TFC 1.5 MOTD |
| .133 | XP SP3 | **captured** — `/tmp/b133/shots/tfc_2fort.png`, 1280x960 |
| .246 | **Windows 7** | black, and recorded as such in the compat DB |

The mechanism is the desktop compositor: **XP has no DWM, so a BitBlt of the
screen DC sees the OpenGL front buffer; Vista/7 composite, and the same BitBlt
returns black.** The correlation is perfect across every GoldSrc render row in
the database and the one exception is the only non-XP box.

**Why this cost time rather than merely being untidy.** The doc names the slow,
fragile route as primary and dismisses the one that works on seven of eight
fleet boxes. Worse, the recommended route is itself unproven: on **.240** the
staged `bind "F11" "snapshot"` produced **no .bmp at all** — three attempts, two
of them with `-condebug`, with the engine confirmed fullscreen (window class
`Half-Life` at 0,0-1280x960, `DISPLAYCFG` reading 1280x960x16). It was not
root-caused before the box went off the network; the untested hypothesis is
**keyboard focus**: the game is started by `start ""` from a HIDDEN `EXEC`
console, so it can render fullscreen while never becoming the foreground window,
and synthetic keys then land nowhere. If you pursue it, `UICLICK` the centre of
the screen first.

So: **on an XP box, try the plain `SCREENSHOT` first.** It is one command and it
is what actually produced every GoldSrc fullscreen frame in the database.

### The WON engine's 4:3-only mode table, re-measured on .240
`FR_W43`/`FR_H43` resolves to **1280x960** on this 1920x1080 panel and the engine
takes it: desktop switched to **1280x960x16**. This confirms the launcher comment
that a 16:9 mode drops the engine to 400x300 — do not "simplify" those launchers
back to `FR_W`/`FR_H`.

### Leaving hl.exe running fullscreen correlates with losing the box
`.240` went off the network **at layer 2** (`ip neigh` -> `FAILED`, every port
including 139/445 unreachable, not merely the agent's) minutes after a fullscreen
`hl.exe` was left running across two capture attempts. Correlation only — the
user was also power-cycling hardware by hand, and `.133` dropped in the same
window — but the cheap precaution is free: **`taskkill /f /im hl.exe` belongs in
a `finally:` block, not at the end of the happy path.**

---

## 2026-08-31 — Counter-Strike 1.6 has been SOFTWARE-RENDERED fleet-wide; one missing `-gl` (FIXED in the library)

`Games-Library\CounterStrike16\Play Counter-Strike.bat` launched
`hl.exe -game cstrike -full -w .. -h ..` with **no `-gl`**, and this GoldSrc build
defaults to the **software renderer** when nothing selects otherwise. So every box
has been playing CS 1.6 software-rendered.

**This is the exact defect already fixed in the `HalfLife1` tree on 2026-08-29** —
every launcher there passes `-gl`, and the fix was simply never applied to the
Counter-Strike tree.

**It hid because nothing ever errors.** The game starts, fills the screen, and
reports itself fullscreen either way. The tell is a registry value, not a message:

```
HKCU\Software\Valve\Half-Life\Settings\EngineDLL
   sw.dll   <- staged launcher, plain -full
   hw.dll   <- identical launch + -gl        (same box, same resolution)
```

Render quality confirms it independently: the software frame captured **4,779
distinct colours at 16 bpp**, the fixed one **50,972 at 32 bpp**.

**Fixed in the staged tree** (`Play Counter-Strike.bat` *and*
`Play Half-Life Deathmatch.bat`, both with a comment saying `-gl` is
load-bearing), and proven by the whole loop rather than by the edit: both `.bat`
were purged from `.143` **and `EngineDLL` was reset to `sw.dll`** so leftover
per-user state could not manufacture a pass, then `GAMESYNC START` →
`state=done, failed_files=0, titles_done 43/46, titles_gated 3` (43+3=46),
`files_written 32`. The 1,792-byte fixed launcher redeployed and took
`EngineDLL` `sw.dll` → `hw.dll`.

> **Check the other GoldSrc trees for the same omission.** The rule is that a
> WON/GoldSrc launcher without `-gl` is software-rendered, and no log, dialog or
> `state=done` will tell you.

**Left open deliberately:** these two bats use `%FR_W%/%FR_H%` rather than the
4:3 pair `%FR_W43%/%FR_H43%` that the WON `HalfLife1` launchers must use. Harmless
on a 1024x768 box and **unverified on the 16:9 boxes** — do not "fix" it without
measuring there, since the two trees run different engine builds.

### Publishing to the share when gvfs is absent

The dev host's read-write gvfs mount is **per-login-session** and was **absent**
here, so the library edit went out through a fleet box's UNC
(`UPLOAD` → `copy /Y \\192.168.1.122\files\...`) and was then verified by
reading back through the read-only `/mnt/retro-share` — **a different mount than
it was written through**, which is the stronger check.

---

## 2026-08-31 — UnrealGold cannot start on `.143`, and the nGlide worry there is already solved (.143)

`UnrealGold` was recorded `runs` on `.143`. It does **not** start. Reproduced from
a verified-clean state (no `Unreal.exe` alive, desktop 1024x768x32): the staged
`Play Unreal Gold.bat` raises a **Critical Error** and never renders. The engine's
own `System\Unreal.log` names it:

```
Log: Bound to D3DDrv.dll
Init: No fullscreen display modes found (DD_OK)
Log: 3d hardware initialization failed
```

Unreal 1's `D3DDrv` is **DirectDraw-based** and enumerates **zero** fullscreen
modes on this box's GeForce 6800 / ForceWare 71.89. FLEETRES picks it —
`FR_UE1DEV=D3DDrv.D3DRenderDevice`.

**It is not a one-line renderer swap.** Both alternatives were tried on hardware
and neither is a drop-in:

| device | result |
|---|---|
| `D3DDrv` (staged) | `No fullscreen display modes found` -> Critical Error |
| `OpenGLDrv` (`OpenGlDrv.dll` **is** shipped) | enumerates pixel formats, then `ChangeDisplaySettings failed: 1024x768` -> `OpenGlDrv.Errors.ResFailed` |
| `GlideDrv` | gets furthest — a real Unreal viewport window instead of an instant Critical Error — but raises its own `Error` dialog |

### The nGlide wrapper is NOT hiding the Voodoo5 here — the library already handles it

Worth recording because the standing warning says to check it: on `.143`
FLEETRES reports **`FR_GLIDE=1`**, and `Play Unreal Gold.bat` acts on it —
after a launch, `System\` contains only **`glide2x.dll.nglide`**. The
1,310,720 B wrapper has been moved aside and a Glide path would use the **real**
`system32\glide2x.dll` (258,048 B). So for UnrealGold the per-box mechanism
works and needs no fix. (`Carmageddon2` still carries its own 1,310,720 B copy —
not checked whether its launcher does the same.)

### Why "does Glide work on .143?" CANNOT be answered remotely

`HWPROFILE`: the Voodoo5 5500 is present (`VEN_121A&DEV_0009&SUBSYS_0002121A`,
AmigaMerlin 3.1-R11) but **`attached_to_desktop: false`** — the GeForce 6800
drives the panel. Glide renders to the Voodoo5's **own connector**, so a GDI
`SCREENSHOT` of the GeForce framebuffer is black whether Glide is working
perfectly or not working at all. **Do not read that black frame as a failure,
and do not read it as success.** Telling the two apart needs a person at the
monitor or the cable moved to the Voodoo5. This is the one box where the
distinction can arise, since it now holds the fleet's only 3dfx silicon.

## 2026-08-31 — A Glide/UE1 run can WEDGE the display driver so no mode can be set (.143)

After the `GlideDrv` attempt above, the box was left at **800x600x4bpp @ 1 Hz**
and **every** `DISPLAYCFG set` was refused with *"mode not supported by display
driver"* — 800x600x32, 1024x768x16, 640x480x32, 1024x768x32 at 75 and at 0 all
failed. Counter-Strike 1.6, launched next, then raised a **"Video mode change
failure"** dialog, which looks exactly like a CS regression and **is not one** —
it is the wedged driver.

**So: after any 3dfx/Glide experiment on `.143`, check `DISPLAYCFG get` before
believing the next title's failure.** Recovery is a reboot (via
`scripts/fleet/safe-reboot.py`, never a bare `REBOOT`); no mode set of any kind
recovers it in place.

---

## 2026-08-31 — GoldSrc: Blue Shift and Opposing Force are broken IN THE LIBRARY, and the engine says why (.143)

`HalfLife-BlueShift` had been recorded `failed` on **four** boxes (.123, .133,
.143, .246) with **no cause on any of them**, which is how it survived. It is a
staged-tree defect, not a per-box one, and the WON engine states it verbatim once
you ask it with `-condebug`:

```
Game DLL version mismatch
The game DLL for bshift appears to be outdated, check for updates
Host_Error:
```

The staged `bshift/` carries **Blue Shift 1.0-era DLLs grafted onto the shared
build-1792 (HL 1.1.0.8 WON) `hl.exe`**. Two separate faults, both real:

* `bshift/cl_dlls/client.dll` is **102,400 B and exports only SIX symbols**
  (`HUD_Init`, `HUD_Redraw`, `HUD_Reset`, `HUD_UpdateClientData`, `HUD_VidInit`,
  `Initialize`) against ~500 for `valve`/`tfc`/`dmc`/`gearbox`. It faults
  **0xC0000005** at map spawn, reproducibly.
* `bshift/dlls/hl.dll` is what triggers the version-mismatch banner above.

**The isolation that settles it, and the one worth copying:** run the mod's
gamedir against a **valve map**. `-game bshift +map c0a0` crashes while
`-game valve +map c0a0` runs — so it is the gamedir's DLLs, never the maps or the
WADs. The same test convicts Opposing Force: `-game gearbox +map c0a0` also dies,
so `gearbox/dlls/opfor.dll`'s map-spawn path is broken too. OpFor reaches its
menu fullscreen and renders it, then dies the instant a map spawns — proven by
**two independent paths**, `+map` and clicking NEW GAME -> MEDIUM in the engine's
own menu. `of0a0.bsp` is present in `gearbox/pak0.pak`, so it is not a missing map.

**Remedy (identified, not yet applied):** Blue Shift is a standalone product with
its own engine. `Blue Shift.iso` on the share ships `hl1106.exe` (engine 1.1.0.6)
and `bsinstall.EXE` (a **Wise** installer, 49 MB) holding the real game files. The
tree needs Blue Shift's own engine + DLL set, not 1.0 DLLs on a 1792 engine.
Substituting `valve`'s DLLs is NOT a fix: valve's `client.dll` renders `ba_tram1`
once but is not stable, and valve's `hl.dll` dies right after
`Using secondary sound buffer`.

### Three method traps this cost time on, all of which report success

* **`qconsole.log` is not written at all unless `-condebug` is passed**, so its
  absence proves nothing. Worse, **its presence proves little either**: TFC's log
  is *also* only 30 bytes (`Using secondary sound buffer`) on a run that fully
  worked. Never read log truncation as a crash point.
* **`cmd /c cd "<dir>" & ren ...` silently fails** through `EXEC` — the same shape
  as the `move` trap. Two "identical" runs then disagree because the first one
  never actually swapped the file. Always `dir` the result; use absolute paths.
* An `EXEC ... start` that times out can leave a **second engine instance** alive,
  and two GoldSrc engines fighting over the same sound/display device produce a
  spurious `0xC0000005` that looks exactly like the real bug.

### GoldSrc fullscreen IS capturable — unlike id Tech 3

The agent's GDI `SCREENSHOT` returns a **real frame** from GoldSrc's
exclusive-fullscreen surface (TFC at 1024x768: 360 distinct colours, 1.2 % black),
so no windowed relaunch is needed to evidence a GoldSrc title. What does *not*
work is the staged `autoexec.cfg` `F11 "snapshot"` bind — synthetic `UIKEY` does
not reach the fullscreen engine. `UIKEY ESCAPE` and `UICLICK` **do** drive the
GoldSrc menu, which is how OpFor's New Game path was tested.

## 2026-08-31 — The Second Encounter's menu says "THE FIRST ENCOUNTER", and the game is fine (.143)

`SeriousSamSecondEncounter`'s main menu reads **`SERIOUS SAM - THE FIRST
ENCOUNTER v1.05`**, which looks exactly like a mis-staged tree. It is **cosmetic
only** — do not "fix" it by restaging the title. The engine's own `SeriousSam.log`
loads `SE1_00.gro` + `SE1_00_Levels.gro` (3142 + 49 files) and those archives hold
the genuine TSE campaign (`1_1_Palenque`, `1_3_Teotihuacan`, `2_1_Ziggurrat`,
`2_2_Persepolis`, `2_4_TowerOfBabylon`, `3_1_GothicCastle`, `3_2_LandOfDamned`),
and the menu border art is TSE's Mayan, not TFE's Egyptian. Only the `LogoText`
texture is mislabelled. Ruled out: no loose `Data/` logo shadowing the `.gro`, and
`wmic` confirmed exactly one `SeriousSam.exe` running from the *SecondEncounter*
path.

**Both Serious Sam titles stop on a modal first-run dialog** — *"SeriousSam is
starting for the first time..."* (`#32770`, OK button) — and an **unattended
launch parks there forever**. It is dismissable with `UICLICK` and does not recur
once the engine writes its config, but a redeploy that restores the tree brings it
back, so any automated sweep of these titles must expect it.

---

## 2026-08-31 — Four titles on `.123` were recorded "failed" by a sweep that had bypassed the gate that stopped them

**An automated per-box sweep launched each title's `Play <Game>.bat` DIRECTLY and
recorded `runs=failed, "no GAME process after 90s"` for StarCraft, SystemShock2,
RedFaction and MaxPayne.** All four are disc-image titles, `.123` has no optical
drive and no mounter, and the capability gate had **already suppressed all four
shortcuts** — verified as a post-condition, not inferred: a full listing of both
Desktop folders on the box contains no `.lnk` for any of them (nor for
JediAcademy), while every non-disc title is present.

`HWPROFILE` says `{"disc_mount": false}` and each `requires.json` declares
`requires_capabilities: ["disc_mount"]`. So the gate worked and the harness
walked around it.

**The generalisable rule: a test harness that invokes the launcher directly is
not testing what the fleet does.** The gate expresses itself by *not creating a
shortcut*; a sweep that never looks at the shortcuts cannot see it, and every
title it gates comes back as a failure. Four cells now read `runs=n/a`
(`mp=blocked` for the two with LAN), because **never-tested, tested-and-failed
and not-applicable are three different facts** and only the third was ever true.

---

## 2026-08-31 — `EXEC cmd /c cd /d <dir> && <cmd>` SILENTLY RUNS AGAINST `C:\`

**Measured on `.123` (agent 1.78.1), and it cost two experiments that reported
success while doing nothing:**

```
EXEC cmd /c cd                                   ->  C:\
EXEC cmd /c cd /d C:\Games\HalfLife1 && cd        ->  C:\        <-- not the new dir
EXEC cmd /c pushd C:\Games\HalfLife1 && cd       ->  C:\
EXEC cmd /c cd C:\Games\HalfLife1 && cd          ->  C:\
EXEC cmd /v:on /c cd /d C:\Games\HalfLife1 ^& cd ->  C:\Games\HalfLife1   <-- works
```

The directory change does not survive `&&`; escaped as `^&` it does. It behaves
as though the command is split on the unescaped separator and each piece run in
its own shell.

**Why this is expensive rather than merely annoying:** every *relative* path
after the `&&` then resolves against `C:\`, so `move dlls\opfor.dll
dlls\opfor.dll.1108` quietly moves nothing — and because the chain ends in
`& echo DONE`, the command still prints DONE and looks like it worked. It is the
project's signature failure shape: a tolerated failure that reports success. I
lost two backup files that way and only noticed on a later `dir`.

**So: in `EXEC`, use ABSOLUTE paths on both sides of every file operation.** If
you genuinely need a working directory, put it in a `.bat` and `LAUNCH` that
(`cd /d` behaves normally inside a batch file), or escape the separator as `^&`.
And read the post-condition — `dir` the thing you just renamed.

---

## 2026-08-31 — GDI `SCREENSHOT` is NOT black on `.123`, including exclusive-fullscreen DirectDraw and OpenGL

**The fleet-wide assumption that an exclusive-fullscreen surface photographs as
a black frame is a PER-BOX fact, not an engine fact.** On `.123` (Radeon HD 3850
AGP, XP SP3) a plain `SCREENSHOT 0` captured, in fullscreen:

- **Tiberian Sun** (DirectDraw, 1920x1080x16) — intro movie, main menu, and an
  in-game skirmish, all fully rendered;
- **Return to Castle Wolfenstein** (OpenGL, 1152x864) — the main menu.

This matters because it changes what evidence is obtainable. `TiberianSun` had
been recorded `runs` rather than `verified` with the note *"exclusive fullscreen
surface - GDI SCREENSHOT is black, so the mode change and the live process were
the evidence"*; on this box it simply is not black, and the title is now
`verified` from a real in-game frame. RTCW's `Main/autoexec.cfg` likewise carries
a `bind F12 "screenshot"` added because *"GDI cannot read an exclusive fullscreen
OpenGL surface (a solid black frame on .246)"* — true on `.246`, false here, and
in fact the F12 bind produced no `.tga` while the plain capture worked.

**Before concluding a title cannot be photographed, try the plain capture on THAT
box.** The workaround is per-box and so is the problem.

---

## 2026-08-31 — Opposing Force on `.123`: isolated to `gearbox\dlls\opfor.dll`, and four good theories refuted

Companion to the Blue Shift entry below; same tree, same engine, different half.
All measured on `.123`, each line a launch and a `WINLIST`.

**Harness control first** — `-game valve +map crossfire` renders, so the launcher
and the probe are sound.

- `-game gearbox +map of1a1` → dies at map load. `+map crossfire` **also** dies,
  so it is not the OpFor map content.
- `-game gearbox +map crossfire` with `gamedll` swapped to `valve\dlls\hl.dll`
  → **renders** (window class `Half-Life`, title `Opposing Force`). That is the
  isolation: the OpFor **game DLL** is what kills the engine.
- The retail 1999 `opfor.dll` (1,450,047, off the OpFor ISO) dies too, so it is
  not one bad file but an engine/game-DLL contract mismatch — the same shape as
  Blue Shift. The staged tree is the OpFor **1.1.0.8** update (`readme1108.txt`,
  and the two maps 1.1.0.8 added, `op4cp_park` and `op4ctf_power`, are present),
  `liblist.gam` declares `hlversion "1108"`, and the staged engine is dated
  2001-09-11/21.

**Refuted — do not re-run these:**

- *"`startmap of0a0` does not exist"* — **wrong, and it was in the record.**
  `gearbox\pak0.pak` holds 56 `.bsp` including `of0a0`, `of1a1` and every
  `ofboot`/`op4` map. Only the 12 CTF maps are loose in `maps\`, and the loose
  directory was mistaken for the whole set. Read the pak index, not the folder.
- *the mod `client.dll`* — refuted both ways: moving it aside still dies, and
  gearbox's own 614,472 `client.dll` was present in the run that DID render.
- *`decals.wad` over GoldSrc's 224-decal limit* — a good theory with a suspicious
  fit (valve 222 lumps and tfc 7 work; gearbox `DECALS.WAD` 245 and bshift
  `decals.wad` 226 fail). Renaming both oversized WADs aside so the engine falls
  back to valve's 222 fixed **neither** mod.
- *pak files* — `valve\pak0.pak` is 302 MB and works.
- *`server.cfg` / `listenserver.cfg` / the fleet `autoexec.cfg`* — all five mods
  carry the same stock files.

**`gearbox\DECALS.WAD` and `OPFOR.WAD` are UPPERCASE** and were invisible to a
`ls *.wad` from the Linux host — the case-sensitivity trap this repo already
documents, hit again.

**Two dead ends for whoever finishes Blue Shift** (its own engine, recovered by
the `.240` session to `/home/voidsstr/box240-work/bshift-engine/`): I tried both
obvious placements on `.123` and **neither works**. `bshift.exe` in a `bsengine\`
subdirectory with `-basedir C:\Games\HalfLife1` produces no window and no
`qconsole.log`; copying `bshift.exe` + its April `hw.dll`/`sw.dll` into the tree
root (Half-Life's set renamed aside) does the same. In the second case the
process **stays alive** with no visible window and writes no log, and Dr Watson
records **no new exception** — so it is not crashing, it is exiting or blocking
early, which points at retail Blue Shift's own CD/registry check rather than at
the engine swap. The tree was restored byte-for-byte afterwards and Half-Life
re-verified as still running.

---

## 2026-08-31 — Half-Life: Blue Shift is broken in the staged library, and the retail media is WHY: it ships its own engine

**`HalfLife-BlueShift` has never run on any fleet box, and the reason is not a
bad stage — it is that retail Blue Shift is not a mod you run with Half-Life's
`hl.exe`.** Measured on `.240` (agent 1.78.1, Radeon 9800 XT).

The engine says it itself, in `bshift\qconsole.log`, and nobody had read it:

```
Game DLL version mismatch
The game DLL for bshift appears to be outdated, check for updates
Host_Error:
```

**The dates are the whole story.** Every other mod's DLLs were built against
the staged engine; Blue Shift's were built five months earlier:

| file | PE date |
|---|---|
| `hl.exe` / `hw.dll` (the staged engine) | 2001-09-11 / 2001-09-21 |
| `valve` / `tfc` / `dmc` / `gearbox` client+game DLLs | 2001-08-30 .. 2001-12-14 |
| **`bshift/cl_dlls/client.dll`** | **2001-04-05** |
| **`bshift/dlls/hl.dll`** | **2001-04-07** |

Symptoms, which look like three unrelated bugs and are one:

- `-gl`: access violation (`0xC0000005`) before a window ever appears, so the
  title looks like it "does nothing". The GL renderer calls into the client
  DLL's studio-model interface; the April build answers an older contract.
- software renderer: starts and reaches the menu, so a casual test *passes*.
- either renderer, the moment a map loads: the version check above fires.

**The staged tree is FAITHFUL — do not "fix" it by re-staging from the ISO.**
The two DLLs were extracted byte-for-byte out of the media's own installer
(`Blue Shift.iso` → `bsinstall.EXE`) and are identical to what is staged. What
the library dropped is the rest of the install: **retail Blue Shift ships a
complete April-2001 engine of its own** — `bshift.exe` (1,259,651 B, PE
2001-04-20), `hw.dll` (933,888 B) and `sw.dll` (892,928 B) — and the library
staged only the `bshift\` game directory, leaving it to be launched by
Half-Life's September engine. Those three files are recovered to
`/home/voidsstr/box240-work/bshift-engine/`.

**Candidate fix, NOT YET PROVEN ON HARDWARE** (`.240` dropped mid-test): ship
those three engine files and launch Blue Shift with `bshift.exe`, not `hl.exe`.
The open question is placement — `hw.dll`/`sw.dll` load from beside the exe and
would collide with Half-Life's own, so it likely needs its own directory plus
`-basedir`, and the engine binaries are only ~3.1 MB, so cost is not the
obstacle. Substituting Half-Life's Sep-2001 `client.dll` and `hl.dll` into
`bshift\` was tried and is NOT the answer: the menu renders, and a map load
then access-violates anyway.

**`bsinstall.EXE` is a Wise installer and 7-Zip cannot open it.** What works,
and is worth keeping: scan every byte offset with `zlib.decompressobj(-15)`,
decompress 8 bytes, and keep the offsets whose output begins `MZ`. Twenty
embedded PEs fell out of a 49 MB installer in about two minutes, each one
identifiable by its PE timestamp and import table. No Windows box needed.

---

## 2026-08-31 — "Disc-locked" is not one thing: Serious Sam has NO copy protection, and its official patch ADDS some

**Both Serious Sam Encounters were withdrawn from the staged library as
"disc-locked and unfixable". They are back, and the withdrawal was a wrong
conclusion drawn from a correct observation.** The cost of the wrong conclusion
was two of the fleet's best showcase titles.

**The check, read out of the binary at `0x420950` (retail TFE), is forty bytes:**

```
for ch in 'C'..'Z':
    if GetDriveTypeA("<ch>:\\") == DRIVE_CDROM:      # 5
        _fnmCDPath[0] = ch                           # patch the letter in place
        f = fopen(_fnmCDPath + "Bin\\SeriousSam.exe", "rb")
        if f: fclose(f); return TRUE
return FALSE
```

`_fnmCDPath` starts as the literal `"C:\Install\"`, so the predicate is exactly
*some drive reporting DRIVE_CDROM holds `Install\Bin\SeriousSam.exe`*. The
identical loop is in retail TSE (two `GetDriveTypeA` xrefs, `0x423358` /
`0x427f2e`). There is **no `stxt774`, no `stxt371`, no `BoG_ *90.0&!!  Yy>`, no
`secdrv`** — it is not SafeDisc, and it needs no SafeDisc *emulation*, which is
precisely what separates it from Generals and BF1942. DAEMON Tools 3.47
satisfies it completely.

**A CD-ROM-typed drive is NECESSARY AND NOT SUFFICIENT, and that is the whole
mistake.** Six of seven live boxes already had `DRIVE_CDROM` volumes when the
title was withdrawn — every one holding another game's disc (SYSTEMSHOCK2,
SHOGO, RF_2, STARCRAFT) or nothing at all. *"The fleet has mounters"* was
mistaken for *"the fleet has this disc"*. Measured both ways: `.240` with SHOGO
in `F:` raised the modal; the same box with its own image mounted started.

### The generalisable rule: read the VERSION of the protection, then measure the patch

"Apply the latest official patch" is a rule this repo follows for multiplayer
parity, and here it would have destroyed the title.
**`serious-sam-tse-1.07.exe` replaces the 442,434-byte retail `SeriousSam.exe`
with a 1,777,634-byte SafeDisc-2-wrapped one and ships `secdrv.sys` +
`drvmgt.dll` beside it, dropping `GetDriveTypeA` entirely.** It ADDS the
protection retail never had. That is the exact inverse of Doom 3, where id's
official 1.3 patch REMOVED the wrapper. Neither direction is a rule; both are
measurements. The TFE 1.05 patch is clean (442,368 bytes, `GetDriveTypeA` and
the message both intact, no markers).

The regression test therefore looks for **the wrapper, not a version number** —
`tests/python/test_serioussam_staging.py::test_staged_binaries_carry_no_copy_protection`.

### Three more things that cost time here

* **A raw `.bin` declaring `TRACK 01 MODE2/2352` starts its filesystem at +24,
  not +16.** A Mode 2 Form 1 sector is the same 2352 bytes as Mode 1 but carries
  an 8-byte subheader after the header. Converted at +16 you get a full-size ISO
  with no volume descriptor anywhere, which reads as *"the image is corrupt"*
  rather than *"we used the wrong stride"*. `scripts/fleet/mdf2iso.py` now
  carries the geometry, asserted both ways so it cannot steal an ordinary Mode 1
  `.bin`.
* **`launch.txt`'s icon column only has to RESOLVE.** Serious Sam ships **no
  icon anywhere** — both game binaries, the disc's `Setup.exe`, both official
  patch installers and both demo installers have an entirely empty PE resource
  directory, and there is no `.ico` on either disc. Pointing the column at
  `SeriousSam.exe` passes `validate-staged-library.py` and puts three generic
  white pages on the desktop. Note also that a `.rsrc` **section header** is not
  evidence either way: both binaries have one and neither has any resources —
  only `DataDirectory[2]` answers the question.
* **`Scripts\PersistentSymbols.ini` must not be staged.** The engine writes it
  on exit, so GAMESYNC's size+mtime test always fires and copies the pristine
  one back — resetting `sam_bFirstStarted` so the modal *"SeriousSam is starting
  for the first time"* returns after **every** sync, on boxes with nobody to
  click it. Same rule Doom 3 already carries for `DoomConfig.cfg`/`config.spec`.

### And one non-finding, recorded so it is not re-diagnosed

**TSE's main menu reads "SERIOUS SAM - THE FIRST ENCOUNTER - v1.05" and the tree
is correct.** `SE1_00.gro` ships TFE's menu-logo textures byte for byte
(`sam_menulogo256a/b.tex`, identical md5 in both games). The campaign it loads is
TSE's snowy `1_0_InTheLastEpisode`; TFE is entirely Egyptian. Checked the running
exe's path with `wmic ExecutablePath` first, because a leftover process from the
other Encounter would look exactly the same.

Likewise, **DAEMON Tools 3.47 CAN mount over an already-occupied unit** —
verified on `.240`, which swapped its single virtual drive from SHOGO to
SERIOUS_SAM_RC2 and then to SamSE. An earlier "unit is locked" modal on `.124`
was two agents mounting at the same moment, not a launcher defect. I nearly
"fixed" a bug that was not there.

### And the renderer is not the launcher's to choose either (same day)

`sam_iDriver` selects Serious Engine 1's OpenGL (0) or Direct3D (1) path, and
the fleet launcher pinned it to **0 at every start**. On `.246` (Windows 7,
Radeon HD 5450) that kills the game before it opens a window:

```
Fatal Error: Cannot set display mode!
Serious Sam was unable to find display mode with OpenGL acceleration.
```

The identical tree on `sam_iDriver=1` starts and renders. Worse than the wrong
default: writing it every launch also **overwrote the engine's own auto-detected
answer**, which it saves in `PersistentSymbols.ini` — so a box fixed by hand was
un-fixed on its next start, and the fix looked like it "did not take". The
launcher now writes only the resolution; the engine owns the API. A per-box
override goes in that box's own `PersistentSymbols.ini`, which is per-box state
and deliberately not staged.

Two capture notes that go with it, because both can be mistaken for failure:
a **solid black GDI frame** on `.246` is the documented exclusive-fullscreen
limitation on that box, not a dead game (check the window title and the
process); and the OK button of a MessageBox is **centred on XP and
right-aligned on Win7**, so a `UICLICK` at bottom-centre silently misses and
the dialog looks unresponsive.

## SIX OF SEVEN BOXES HAVE A DISC MOUNTER — the docs said one (2026-08-31)

**`docs/lan-multiplayer-status.md`, `scripts/gamegate/SCHEMA.md` and two staged
titles' README-FLEET all asserted that only `.240` had a virtual disc mounter,
and four titles were parked as "needs a person" on the strength of it.** It was
never true on the day it was written down, and nobody re-measured.

    sc query d347bus  +  wmic cdrom get Drive,Caption,MediaLoaded

    .123  NONE - and no optical drive at all ("No Instance(s) Available")
    .124  DAEMON Tools 3.47, d347bus + d347prt RUNNING
    .133  DT 3.47   .143  DT 3.47, FOUR virtual drives   .171  DT 3.47
    .240  DT 3.47   .246  WinCDEmu

A DT virtual drive reports `Caption = "Generic DVD-ROM SCSI CdRom Device"`;
that string separates it from a real drive. **Re-measure a capability claim
before you plan around it** - this one cost a day across two agents.

## A DAEMON TOOLS UNIT CAN BE LOCKED, AND IT FAKES A WORKING MOUNT (2026-08-31)

On `.124` and `.240`, `daemon.exe -mount 0,"<image>"` answers with a modal
**"Unable to mount image. Unit is locked."**. So does `-unmount 0`. Neither
`net stop d347bus` nor `d347prt` will stop them (kernel drivers, "the requested
pause or stop is not valid"), and `daemon.exe -lock` simply BLOCKS - it timed
out at 25 s and had to be tree-killed. **No reboot-free way to clear it was
found.**

Three things make this expensive rather than merely annoying:

* **The modals STACK and each one wedges the next call.** `.240` was carrying
  THREE of them; while one is up every later `daemon.exe` invocation hangs, so
  a second agent's mount attempt looks like a hung box.
* **The mount launcher's fallback then starts the game against whatever disc is
  already parked in a drive** - its `:anydisc` branch. So a locked unit does
  not present as "the mount failed", it presents as "the game ran". That is the
  same shape as the 2026-08-29 incident where Brood War was launched against
  the SHOGO disc.
* `.143`, whose device 0 held a disc that was NOT locked, mounted first try with
  `rc=0`. So the syntax `-mount 0,"image"` is right; the unit state is the
  variable. Do not go looking for a switch-spelling problem.

**What it is NOT: "cannot mount over an occupied unit."** Refuted by the
serioussam agent, which had started writing an unmount-first fix on that theory:
`.240` swapped its single virtual drive SHOGO -> SERIOUS_SAM_RC2 -> SamSE with
**no unmount at all**. Occupancy is fine; a lock is a lock, and unmount-first
would have been ceremony that fixed nothing.

**Likeliest cause, and the reproducible one: TWO AGENTS MOUNTING AT ONCE.**
`.124` locked at the moment a Serious Sam launcher and a Jedi Academy launcher
raced each other. That needs no SafeDisc title and can be reproduced on demand.

A weaker second candidate, recorded because it is not excluded: a SafeDisc title
issues PREVENT_ALLOW_MEDIUM_REMOVAL and the lock outlives the game - both locked
boxes were parked on a SafeDisc disc (`.124` SYSTEMSHOCK2 1.11.000, `.240`
SHOGO). Neither is proven, and the launcher fix does not depend on which is
right. My own first write-up led with the SafeDisc theory on the strength of a
coincidence; two boxes sharing a property is not a cause.

## THE SAFEDISC VERSION DWORDS ARE AT THE MARKER **+ 0x20** (2026-08-31)

CLAUDE.md says the three major/minor/subminor dwords sit "immediately after" the
`BoG_ *90.0&!!` marker at file offset `0xfd4`. Both halves mislead:

* the full magic is `BoG_ *90.0&!!  Yy>` **plus 14 zero bytes**, so the dwords
  are at **marker + 0x20**;
* `0xfd4` is where the marker happens to sit in *some* binaries. Carmageddon 2's
  is at `0x3d4`. **Find the marker, then add 0x20** - reading a fixed 0xfd4
  gives garbage (1598517058.809052704.556150830).

Validated by reproducing two independently hand-measured values: BF1942
`Mods\bf1942\Mod.dll` = 2.80.010 and `MaxPayne.exe` = 2.51.020.

New measurements from the same scanner: **Carmageddon 2 = SafeDisc 1.01.034**
(within DT 3.47's emulation, so it is NOT protection-blocked), System Shock 2 =
1.11.000, and **Jedi Academy, Soldier of Fortune, Red Faction, Turok 2, Hidden &
Dangerous, Shogo and Aliens vs Predator carry no wrapper at all** - plain
`GetDriveTypeA` checks that any virtual drive satisfies.

**Sweep the TREE, not the main exe.** BF1942's SafeDisc is in
`Mods\bf1942\Mod.dll`; `BF1942.exe` is clean and scanning only it says
"unprotected".

## SOLDIER OF FORTUNE 1: THE DISC IS NOT THE GATE (refuted 2026-08-31)

> **SUPERSEDED 2026-11-12 - the disc IS the gate, but only once `FFC11.DLL` is
> staged.** SoF's CD check (`CDTOKEN`, `SoF.exe` 0x2006bcb0) first opens
> `FFC11.DLL` beside the exe (a disguised data file from the retail disc's
> `SETUP\`, 120,012 B, md5 `1b14f9765f52381d84ace85a49304461`); absent, the
> token is 0 and every level load fails, disc or not - which is why the mount
> below changed nothing. With it, the token needs the mounted retail image WITH
> its audio track (MCI cdaudio), so `sof.cue` + `sof.bin`, never an `.iso`.
> Staged 2026-11-12 with three mount launchers; all 8 boxes then played one
> deathmatch. The leads below are wrong as well: the message is a client drop
> reason (`NEED`), not one of the "Won error messages". Specs:
> retro-agent `provisioning/discmount/specs/SoldierOfFortune-*.json`.

The staged tree asserted that "a disc image labelled SOF, mounted, is what
satisfies it" - read out of the binary, never tested. Tested now on two boxes
with two different mounters:

    .143  DAEMON Tools mounted sof.cue, E: reads SOF, no mount-error.txt
    .246  WinCDEmu mounted the same, D: reads SOF, no mount-error.txt
    both  -> "WON Error!  Please insert the SOF CD and try again."
    .123  no mounter at all (the control) -> the IDENTICAL message

**Same failure with and without the disc.** The 795 MB image was removed from
the library again rather than shipped to seven boxes for nothing.

The message is not a literal in `SoF.exe` - it is a localised string in
`base/pak0.pak` under `REFERENCE NEED`, inside a block headed
`DESCRIPTION "Won error messages"` next to "You disconnected" and "Server
Quit!". `cd_nocd` exists in the exe but is the Quake II CD-**audio** cvar.

**A near-miss worth recording:** the host bound UDP 28910 and 28901, and I
briefly took that as "the server started, so the check passed". It had not -
SoF binds those sockets before the check. Verify the post-condition you actually
care about (a rendered frame, a player line), not a proxy for it.

## JEDI ACADEMY IS UNBLOCKED, AND ITS CHECK IS PLAIN (2026-08-31)

`jamp.exe`/`jasp.exe` build `"%s%s\%s"` from a drive letter, `gamedata\gamedata`
and `jamp.exe`, and compare the volume label against `JEDIACAD` - the ordinary
id Tech 3 `Sys_ScanForCD`, no wrapper anywhere in the tree. Staging the retail
disc 1 image (`JEDIACAD_1`, 615 MB, md5 verified after the copy) and launching
through the fleet mount template was enough: on `.143` the client loaded
`maps/mp/ffa1.bsp` from the fleet `jka-server`, appeared in `getstatus` with
`g_humanplayers 1`, and spawned into the map.

Two mechanics worth keeping:
* the **marker must be unique to that disc** - `GameData\GameData\jamp.exe` is
  literally the path the game builds, unlike AUTORUN.INF which is on every CD;
* the in-game menu is relative-mouse and ignores `UICLICK`, but **windowed, the
  console takes synthetic keystrokes** - `SHIFT+TILDE` then `team f` joined the
  match where clicking "Join Game" did nothing.

## A LAUNCHER'S VOLID CAN SILENTLY NEVER MATCH (2026-08-31)

> **WRONG - superseded 2026-12-04 (see the top entry of that date).** The
> direction is backwards: `Max Payne` WAS the label Windows shows - the image's
> Joliet descriptor - and a `.124` hardware test had already set it on
> 2026-08-30. This entry's PVD-only check reverted it to `MAX_PAYNE`, the value
> that never matched, and from then on only MARKER has found the disc - and it
> still does on each box until the 12-04 library fix reaches it. VOLID is
> `Max Payne` again in the library, and the validator now reads the label `vol` prints
> (`iso_volume_label()`), matching the WHOLE label. The "check whether the
> measurement is what is broken" lesson below applied to this entry itself.

Max Payne shipped `set "VOLID=Max Payne"` against an image whose real ISO9660
label is `MAX_PAYNE`. `:finddisc` does `vol %%D: | find /i "%VOLID%"` - a
substring match - so it could never hit; only the MARKER fallback was saving it,
and a launcher whose primary test is dead is one edit from silence.

`scripts/validate-staged-library.py` now reads the label **out of the image
itself** (handling 2048 / 2352 / 2448-byte sectors - the PVD is at
`16*sector + offset`, so a flat 32768 gets zeros on the last two) and fails the
library on a mismatch. It found this on its first run.

**And the check's own first version was the broken thing**, which is the lesson:
it used `find_ci(dir, name)` on a multi-component path and reported that ELEVEN
working launchers all pointed at missing images. Before escalating "this affects
the whole fleet", check whether the measurement is what is broken.

---

## `EXEC ... type <big file>` KILLS THE WIN98 AGENT — use DOWNLOAD (2026-08-31)

**I took `.243` (Win98SE, Pentium 1, 127 MB) off the network by reading its own
log the wrong way**, roughly an hour after it had finally come back. It now
needs someone at the keyboard. Recording it because the mistake is easy, the
symptom is misleading, and the correct method was already documented.

**What I did:** `EXEC command.com /c type C:\RETRO_AGENT\agent.log` — a
**204 KB** file. `EXEC` captures the child's entire stdout into memory and
returns it in one frame. On a 127 MB single-threaded Win9x agent that is enough
to kill the process; the call hit its 120 s timeout first, so the connection was
also torn down mid-capture, which Win98 Winsock handles badly (CLAUDE.md's
existing "abrupt disconnect crashes Win98 Winsock" warning).

**The symptom lies about which layer failed:**

| port | state | meaning |
|---|---|---|
| 139 | **OPEN** | the OS and networking are perfectly healthy |
| 9898 | refused | the agent's main listener is gone |
| 9899 | refused | discovery gone |
| **9897** | **accepts, then never answers** | the alt listener is still bound |

That last row is the trap. A TCP connect *succeeds*, so any check that probes
reachability by connecting reports the box as up — it took a protocol-level
`PING` (which timed out) to show the agent was dead. This is the same shape
CLAUDE.md records for pre-1.20.0 shutdowns; **the fixed shutdown path does not
help when the process dies rather than exits.**

**Rules that follow:**
- **Never `EXEC ... type` a file to read it. Use `DOWNLOAD`.** It streams as
  binary and does not buffer the whole thing through the command path. For a
  Win9x agent log CLAUDE.md already prescribes
  `retro_agent.exe -l <path on the share>` — that advice existed and I did not
  follow it.
- **Treat `EXEC` output as small-by-contract on Win9x.** Anything that could
  return more than a few KB wants `DOWNLOAD`, a `find /c` count, or redirection
  to a file that is then downloaded.
- **A successful TCP connect is not liveness.** Probe with a protocol `PING`;
  9897 will accept a socket from a dead agent.
- **Recovery on Win9x needs a person.** Nothing supervises the agent there —
  the `HKLM\...\Run\RetroAgent` value only fires at logon — so a crashed
  agent means a keyboard, exactly as CLAUDE.md warns about `QUIT`. The box is
  otherwise fine; a reboot or double-clicking the exe restores it.

## The fleet compatibility matrix: two ways to be confidently wrong about a box (2026-08-31)

Building the per-box x per-title compatibility database (`retro-agent`
`scripts/fleet/compat.py`, tables in `~/.retro-fleet/fleetbook.db`). Both bugs
had this project's signature shape - **the tool reported success and the
operator believed it** - and neither crashed.

**1. `installed_games` IS AN ENGINE-AWARE INDEX AND CANNOT PROVE ABSENCE.**
`gameservers.db.installed_games` looks like a per-box inventory of `C:\Games`
and is not: `scripts/game-servers/gameservers.py` walks the drive looking for
**engines it recognises**, and there is no `game_key` for Doom 3, Far Cry,
Halo, Turok 2, Master of Orion II, Shadow Warrior or Warcraft II. Reading "not
in this table" as "not on the box" marked **Doom 3 absent on `.123`** - a box
where Doom 3 is LAN-verified against `.246` and visibly present. The table can
prove PRESENCE and nothing else. Real absence needs a real directory listing.

**2. `DIRLIST` RETURNS A BARE JSON ARRAY, NOT `{"entries": [...]}`.**
The obvious guess is wrong, and the damage came from the `except Exception:
continue` wrapped around the parse: every box returned an empty set, so **414
cells were reported `absent`** - including the LAN-verified ones - with no
error anywhere and a cheerful `ok probe 368 row(s)`. A parse failure must
poison the whole box to *untested*, because **"I could not read the answer" and
"the directory is empty" must never render the same.** An unreachable box is
already handled that way; the parse path was not.

The general lesson, which is the same one the `rd /s /q` and `GAMESYNC
state=done` entries teach: **a tolerated failure must SAY it is a failure.** A
blanket `except` around a parse converts a wrong schema guess into confident
data, and confident wrong data is worse than a crash because nobody goes
looking.

**3. The matrix must be a CROSS JOIN, not a list of rows that exist.** A cell
nobody has ever looked at has to be a row reading `untested`; if it is simply
missing, every renderer downstream is free to style it as blank, and blank
reads as fine. `deployed != runs != verified`, and `never tested != tested and
failed != not applicable` - three states, never two, on every axis.

**4. Where the fleet actually stands: 0 of 477 cells have a verified
rendering.** 392 titles are deployed and 53 have a two-box LAN proof, but
nobody has ever recorded *watching a game render* on a named box with a
resolution attached. That is not a regression - it is the first time the gap
has been countable.

---

## The per-box verification matrix: every staged title measured on every live box (2026-08-31)

**Nobody could previously answer "which games are verified on which box."**
`docs/lan-multiplayer-status.md` records the PAIR of boxes that proved each
title, which says nothing about the other five; the capability gate holds a
PREDICTION per box, which is not a verification. The compat DB had **0 cells
with a verified rendering**. This sweep measured **276 of 322 cells** (46
titles x 7 live boxes, 86%): now **201 verified, 75 runs, 12 failed** in
`fleetbook.db`, each with a screenshot on disk.

**1. THREE TITLES RENDER 640x480 ON ALL SEVEN BOXES - AND THEY ARE EXACTLY THE
THREE WITH NO `FLEETRES` LAUNCHER.** AliensVsPredator, JediKnightDF2 and
JediKnightMotS are the only trees in the library containing no reference to
FLEETRES, and the only three whose measured mode is identical everywhere. AvP
has no `Play *.bat` at all - `launch.txt` names `avp.exe` directly - so nothing
sets its per-box resolution and a 1920x1080 panel gets a 640x480 exclusive-D3D
mode. Found twice independently: a share-side grep, and 7x46 measurements.

**2. A CRASHED PROCESS KEEPS ITS NAME IN `PROCLIST`, SO "the game's own exe is
running" IS NOT EVIDENCE.** This is a sharper form of the rule we already have.
UnrealTournament 469e on the three non-SSE2 boxes dies on its first vectorised
instruction, yet `unrealtournament.exe` sat in the process list 30s later -
held by Windows Error Reporting - with the DESKTOP still on screen. The sweep
scored it `runs` on `.133` and `.143` until the screenshot was actually looked
at.

The decisive measurement is the exit code, and it needs one trick:
**`%errorlevel%` is expanded at PARSE time**, so `game.exe & echo
RC=%errorlevel%` prints `RC=0` whatever happened. It must be
`cmd /v:on /c "game.exe & echo RC=!errorlevel!"`. With that: `.124` and `.133`
give `0xC000001D` STATUS_ILLEGAL_INSTRUCTION, `.143` gives `0xC000001E`. **The
gate refuses this title on exactly those three boxes and the gate is right**,
confirmed three independent times.

**3. A HELPER PROCESS ALSO SCORED A PASS.** `daemon.exe` (the Daemon Tools
mounter) appearing while a disc-mount title was still mounting made two cells
on `.240` read `runs` with the game never started - this project's signature
failure reproduced inside the tool built to detect it.

**4. A 30s SETTLE IS A MEASUREMENT ARTIFACT, NOT A GAME DEFECT.** Re-running
every failure at 90s turned four "failures" into passes - `.133` RedFaction and
StarCraft, `.246` UnrealTournament436 - because a Daemon Tools mount there
takes longer than 30s. Never report a title broken on one short timeout.

**5. THE GATE IS HONEST: 1 WRONGLY REFUSED, 9 WRONGLY ALLOWED, OUT OF 276.**
The only title refused that actually runs is **UT2004 on `.133`** (`CPU too
slow, have 701 MHz needs 1000`) - a rule floor 30% above the real one, and a
title wrongly withheld is as much a defect as one wrongly deployed. The nine in
the other direction are not gate errors at all: they are the **`disc_mount`
capability**, which by design does not change the verdict.

**6. `.123` HAS NO DISC MOUNTER AND FOUR TITLES DIE OF IT - BUT THE SUPPRESSION
WORKS.** MaxPayne, RedFaction, StarCraft and SystemShock2 all fail there, each
having written the launcher's own `mount-error.txt` saying `NO DISC MOUNTER IS
INSTALLED` - the boxed-banner design working exactly as intended, and nobody
had ever read one. **Checked before reporting a defect: `.123` carries NO
desktop shortcut for any of the four**, so the capability suppression did its
job; the sweep only saw them fail because it launched the `.bat` directly,
behind the suppressed icon. The trees deploy, the icons do not, and that is
correct.

**7. THE `disc_mount` PROBE ONLY KNOWS DAEMON TOOLS, SO `.246` IS REPORTED
WRONG.** `HWPROFILE` decides `disc_mount` from `d347bus` alone. `.246` has
**WinCDEmu** instead, so it reports `disc_mount: false` while mounting fine -
it ran all four titles `.123` cannot. The launchers already look for both
products; the capability probe does not. A capability used to suppress
shortcuts must know every mounter the fleet has, or it suppresses on a box that
works.

**8. YOU CANNOT MEASURE A BOX ANOTHER AGENT IS WORKING ON.** `.133`'s
UnrealTournament frame is its DESKTOP, carrying a DOSBox crash dialog,
InstallShield, and modal `Cannot locate the CD-ROM: BF1942.exe - No Disk` boxes
left by a concurrent agent. Unlike `.123`, `.133` HAS Daemon Tools and wrote
**no** `mount-error.txt` at all, so its remaining disc-title failures are not
attributable to those titles - a stuck No-Disk modal blocks disc access for
everything behind it.

**9. `.171` RENDERS THREE TITLES ABOVE ITS OWN 800x600 CEILING.** Carmageddon2,
MaxPayne and UnrealGold all came up at **1280x1024** on the box whose
`ResCapW/H` exists because its 3D is a Voodoo 2 with a hard 800x600 limit - and
1280x1024 is 5:4 on a 4:3 tube. Every other title there obeys the cap.

**10. TWO FLEET-WIDE FACTS THE MATRIX SETTLES.** AliensVsPredator black-captures
on all seven boxes exactly as its own README predicts (exclusive D3D, GDI
cannot see it) - so a black frame is recorded as `runs`, never `verified`,
because nobody watched it render. And `.243`, the Win98 Pentium 1, is ONLINE
and carries **none** of the 44 staged Windows titles, which is correct: it has
its own DOS library.

---

## Five new LAN titles: Serious Sam is disc-locked, and RTCW lies about its resolution (2026-08-31)

Staging five new LAN-multiplayer titles into `Games-Library`. Seven findings, in
rough order of how much they will cost the next person.

**1. SERIOUS SAM (BOTH ENCOUNTERS) IS DISC-LOCKED, AND THE TREE LOOKS PERFECT.**
The retail CD's `Install\` directory IS the installed tree — pure file copy, no
registry, no CD key — so it stages beautifully and then puts up a modal
*"CD check / Please insert the game CD"* and refuses to start. Measured on
`.143` and `.246` against: every `.gro` local (including the
`1_00_ExtraTools.gro` first left out), `Setup.exe` staged, a `C:\Install\` decoy
holding `Bin\SeriousSam.exe` + `Setup.exe`, and `+cdpath` at the tree both with
and without a trailing backslash. **`SeriousSam.exe` imports `GetDriveTypeA`,
and the strings immediately before the message are `C:\Install\`,
`Bin\SeriousSam.exe`, `Setup.exe`** — it walks the drive letters for a
CD-ROM-*typed* volume carrying the game. `subst` gives `DRIVE_FIXED` and a share
gives `DRIVE_REMOTE`, so nothing but a mounted disc satisfies it. **The Doom 3
route does not exist here:** The Second Encounter is already retail v1.05, and
it has the same check. Withdrawn from the library and purged from both boxes.

**2. RTCW 1.41 HAS NO `r_mode -1` BRANCH — AND CARRIES THE CVARS THAT SAY IT
DOES.** `WolfMP.exe`/`WolfSP.exe` have `r_customwidth`, `r_customheight` and
`r_customaspect` in the cvar table, **save** whatever you set, print no error,
and render 640x480. On `.246`: a `fleetres.cfg` asking for `r_mode -1` +
1920x1080 came up 640x480 and wrote `seta r_mode "3"` back beside an intact
`seta r_customwidth "1920"`; the same at 1280x1024 with `r_colorbits 32`, also
640x480; a plain `seta r_mode "8"` came up 1280x1024 at once. **The cvar table
is not evidence that a branch exists.** RTCW now sits beside SoF2 in
`stage-fleetres.py`'s `IDTECH3_NO_CUSTOM_MODE`.

**3. `FR_Q3MODE` CAN NAME A MODE THE BOX CANNOT SET, AND THIS ENGINE ANSWERS
THAT WITH A WINDOW.** *(Fixed same day in `fleetres.c` `26dbe12`; the tail of
this entry is now the more interesting half — see the note at the end.)* On `.246` (1920x1080) `FR_Q3MODE` is 7 = 1152x864, and
`DISPLAYCFG set 1152 864 32` on that same box returns
`{"status":"error","error":"mode not supported by display driver"}`. RTCW
accepted `seta r_mode "7"`, kept it, set the **desktop** to 1280x960 (the
driver's nearest) and drew into a **1152x864 window** with `r_fullscreen` still
`"1"` and the taskbar visible around it. **The real fix is in `FLEETRES.EXE`:**
`provisioning/fleetres/fleetres.c` already enumerates the driver's mode list
into `g_modes[]` for its own `-report`, and `q3_mode_for()` / `q2_mode_for()`
simply never consult it — teaching them to skip a table entry the driver does
not offer would fix every id Tech 2/3 title at once and could only ever move a
mode *down* to one that exists. **`SoldierOfFortune2` and `JediAcademy` take
`FR_Q3MODE` today and are exposed to this on all three 1080p boxes.** Until
then RTCW is called with `-cap 1024 768`.

**FOLLOW-UP, AND THE PART WORTH REMEMBERING: THE WORKAROUND OUTLIVED THE DEFECT
AND BECAME IT.** `q2_mode_for()`/`q3_mode_for()` were taught to consult the
adapter's enumerated mode list (`26dbe12`), and RTCW's `-cap 1024 768` — put
there the same morning to dodge exactly this — turned into the only thing still
broken. Re-measured with the FIXED `FLEETRES.EXE` on all seven live boxes:

| box | uncapped `FR_Q3MODE` | with `-cap 1024 768` |
|---|---|---|
| `.124` `.143` `.246` | 6 (1024x768) | 6 |
| `.133` | 7 (1152x864) | 6 — loses a mode it can drive |
| `.171` | 4 (800x600) | 4 |
| **`.123` `.240`** | 7 (1152x864) | **3 — 640x480, the floor** |

Capping the *target* at 1024x768 asks the fixed selector for the largest
**offered** entry that fits inside 1024x768, and those two adapters do not
enumerate 1024x768 at the queried depth. **A workaround for "this engine renders
640x480" had become a way to render 640x480** — silently, with `r_fullscreen`
still 1 and `r_mode` reading back what was asked for. `IDTECH3_MODE_CAP` is now
empty and documented as needing a *new* measurement before anything goes back
in. Whenever a defect is fixed upstream, go and delete the workaround: it is not
inert, it is code that now runs against different behaviour.

**4. GDI CANNOT READ AN EXCLUSIVE FULLSCREEN SURFACE, AND THE WORKAROUND IS
PER-ENGINE.** `SCREENSHOT` returns a solid black frame for RTCW's OpenGL
surface on `.246` (Win7) while the game is plainly running, and for **Warcraft
II's 8-bit DirectDraw surface on BOTH XP and Win7** — the mode change to
640x480x8 is visible through `DISPLAYCFG` and the picture is not. For an id
engine there is a route: `bind F12 "screenshot"` in the staged `autoexec.cfg`,
then `DOWNLOAD` the `Main\screenshots\shotNNNN.tga` it writes. **For Warcraft II
there is no route at all** — the title runs and cannot be photographed by the
agent. Note the asymmetry that wasted time: the same RTCW at 640x480 on `.143`
(XP + GeForce 6800) *was* capturable, so "the capture worked last time" proves
nothing about the next box.

**5. RTCW'S LIMBO MENU IS A RELATIVE-MOUSE MENU; ITS KEYBOARD IS FINE.** Two
absolute `UICLICK`s straight on ALLIES left SPECTATOR selected on `.143`. But
keys *do* reach the engine in-game — a `UIKEY TEXT:` landed as chat — and it is
only the **console key** that will not open the console in-game (it works at the
main menu). So `bind F9 "team allies"` / `bind F10 "team axis"` are the route
the menu never offered, and they are what made a two-box RTCW proof possible.

**6. GOG'S WARCRAFT II `_dx` BUILD IS INSEPARABLE FROM A VISTA-ONLY DLL.**
`Warcraft II BNE_dx.exe` `LoadLibrary`s the game-local `ddraw.dll` **by name**
(`vidinimo_PC.cpp line 113`) and dies with *"Direct Draw Error — unable to find
the file ddraw.dll"*. That wrapper's PE `SubsystemVersion` is **6.0** — XP's
loader refuses it — and a game-local `ddraw.dll` **shadows system32**, so
staging it to satisfy the `_dx` build would have taken the ORDINARY build down
on every XP box. The plain `Warcraft II BNE.exe` needs no wrapper. Second time a
GOG repack has produced a Vista-only image here (SiN Gold was the first).

**7. HOST-SIDE PLUMBING, three things that each cost a detour.**
- **`smbclient -Tx` is the reliable write path to the NAS.** A `cp -r` through
  the gvfs mount died with *"error writing ... Invalid argument"* part-way
  through an 800 MB tree and left a directory `rm -rf` could not remove;
  `smbclient //192.168.1.122/files -U admin%password -m SMB2 -D <dir> -Tx t.tar`
  put the same 805 MB up in **3m13s**, and `-c 'deltree <dir>'` removed what
  gvfs could not. Credentials are the vaulted NAS ones.
- **`/mnt/retro-share` serves STALE METADATA right after a write.** Four
  launchers written through smbclient still read as the old size and mtime
  through the CIFS mount minutes later. Verify a write with
  `smbclient -c 'ls'`, not with `ls /mnt`.
- **`taskkill /f /im <game>.exe` killed ONE instance.** Four `WolfMP.exe`
  accumulated on `.143` across a session, and the extras were why the game
  stopped going exclusive-fullscreen and started landing in a window. Count the
  processes in `PROCLIST` afterwards; `PROCKILL <pid>` per pid is what actually
  cleared it.

**8. ABSOLUTE `UICLICK` DOES NOT DRIVE A DOSBOX GAME'S MOUSE CURSOR - AND THE
KEYBOARD DOES.** Measured across all three DOSBox titles in this batch on
`.143`: `UIKEY` reaches the game reliably (Shadow Warrior's SETUP.EXE menu was
navigated end to end with DOWN/ENTER, Master of Orion II's intro was skipped
with ESCAPE, Warcraft's title screens advanced), while `UICLICK` straight on a
menu button does nothing - Master of Orion II's MULTI PLAYER stayed unselected
under two clicks on it, and Warcraft's "Start a new game" needed several
attempts before it took once. DOSBox turns host mouse MOTION into DOS mouse
deltas; a `SetCursorPos` with no motion, to an unfocused window, produces none.
Setting `autolock=false` in the conf did not change it. **So a DOSBox title
whose multiplayer lives behind a MOUSE-ONLY menu (Master of Orion II, Warcraft:
Orcs & Humans) cannot be put into a network game by an agent** - which is the
same class as CLAUDE.md's relative-mouse triage, one layer down. The three
staged Build/DOS LAN launchers establish the IPXNET tunnel correctly (verified:
`IPX Tunneling Client connected to server at 192.168.1.143.` on `.246`, UDP 213
listening on `.143`); it is the in-game gather that needs a human at the mouse.


## DOS/IPX + peer-hosted LAN: Descent 3 hosts on the DEV HOST under Wine, and Carmageddon's front end cannot be driven (2026-08-31)

Verifying the DOS/IPX and peer-hosted titles (Descent 1-3, Carmageddon 1/2,
Redneck Rampage, System Shock 2, Far Cry, Halo). Six findings worth keeping.

**1. A Windows-only dedicated server can live on the DEV HOST, in a container,
under Wine.** Neither Descent 3 nor Far Cry ever shipped a Linux server, and
this host has no Wine (installing one needs root, which needs a password). A
`debian:bookworm` + `wine` image solves it - the same precedent as the Tribes 2
container. `descent3-server` (TCP+UDP 2092) and `farcry-server` (UDP 49001) are
now `systemd --user` units. **That is the difference between "a Descent 3 game
costs you a fleet box" and "a server that comes back after a reboot."**

**2. `wine <game>.exe` RETURNS as soon as wineserver owns the process.** A unit
whose ExecStart was `xvfb-run wine main.exe` therefore "succeeded" in about a
second, xvfb-run tore its X server down, the game died with it - and systemd
still read `active (running)`, because the *docker client* was alive. Block on
`wineserver -w`. Two further shapes of the same trap: `xvfb-run` as the
container's own CMD never executes its argument at all (Xvfb up, no wine, no
WINEPREFIX - wrap it in `bash -c "exec ..."`), and `xdotool type --window <id>`
sends **no modifier state** to a Win32 edit control under Wine, so Far Cry's
console echoed `start-server mp-monkeybay` and `g-gametype ffa` and answered
"Unknown command" four times while the container looked healthy. Type through
XTEST (no `--window`).

**3. Descent 3's `+connect` was never the problem - the PILOTS modal was.**
`_patches/README.txt` recorded "+connect only reaches the main menu", and that
was `+connect` ALONE. `main.exe -launched -nointro -pilot SDF -directip
+connect <ip>` joins straight into the game: verified .240 -> the dev host, with
the server console logging `sdf has joined the Anarchy`. All three switches are
in main.exe's own string table. Descent 3 is now VERIFIED LAN, and it has
`Host Descent 3 - LAN.bat` (its own dedicated server) and
`Join Descent 3 - LAN.bat` staged.

**4. Far Cry's "you should save a server-profile in the game" is HALF TRUE.**
The same banner lists `start_server <map>`, which needs **no profile at all**:
`g_gametype FFA` + `start_server mp_monkeybay` took the server from no bound
port to `Precaching level ... done` with UDP 49001 open. So Far Cry can be
hosted with nobody at a keyboard. The CLIENT still cannot be driven - CryEngine
takes DirectInput exclusively even WINDOWED, so neither `UIKEY TEXT:` nor
single named keys reach the console prompt (measured on .246, windowed, console
visibly open with a `>` and nothing arriving).

**5. Carmageddon 1's network browser is not automatable, and it is not a
relative-mouse problem - the screen is inert.** The main menu accepts clicks
(highlight moves, `NEW NETWORK GAME` opens). The browser it opens then ignores
mouse AND keyboard entirely - ESC and ENTER do nothing, `HOST GAME` never
fires - while its player-name caret keeps animating, so the process is alive.
Everything up to that point is proven: the tunnel comes up on the host
(`IPXSERVER: Connect from ...`) and the joiner attaches
(`IPX: Connected to server. IPX address is 192:168:1:123:17:204`). A human must
click HOST GAME. Two DOSBox facts worth keeping from the attempt: **`autolock`
does not make Carmageddon's cursor absolute** (DOSBox falls back to relative for
any game that fakes relative motion through a huge absolute range), and
**`UIDRAG` moves a DOSBox cursor where `UICLICK` cannot**, because it
interpolates real motion events.

**6. Two staged LAN launchers were wrong in the same way: they made the player
wait at something.** Carmageddon 1's LAN path ran the full ~2 minute opening FMV
and then sat on a menu with an **attract-mode timeout** - the first player to
arrive is thrown back into the intro before the second one gets there, and ESC
from attract restarts the opening rather than returning. Redneck Rampage's LAN
path went through the collection menu's `@choice`, so both machines waited on a
keypress and Build's IPX gather (which happens in the first seconds of the game)
never saw a second player. Both now have their own `*_lan.conf`
(`-nocutscenes` / straight to `rr.exe %RRARGS%`); single player keeps its
cutscenes and its menu. Separately, **every DOSBox Join launcher now issues
IPXNET CONNECT four times**: DOSBox gives up after a 5 s timeout and then runs
the game anyway, so a joiner that beat a slow host to the tunnel landed in the
netgame browser with no connection and nothing on screen saying why.

---

## GoldSrc LAN proven per-mod; three staged titles were silently un-hostable (2026-08-31)

Two-box LAN verification of the GoldSrc tree and the standalone shooters
(host `.171`, joiner `.133`/`.124`). Four findings, every one of which had been
reporting success.

**1. Deathmatch Classic could never host. `dmc\events\` held only `door\`.**
`map dmc_dm2` died instantly with `Host_Error: EV_Precache: file events/axe.sc
missing from server`. `dmc.dll` and `dmc\cl_dlls\client.dll` each precache 19
events by name; the staged tree had 4 (the `door\` subdirectory) and the base
`valve\events\` fallback covered only 3 more, leaving **12 unresolvable**. The
files are inert placeholders — Valve's own dmc `.sc` files are **zero bytes**,
and the four `door\*.sc` already staged are byte-identical to Valve's — so the
engine only needs them to EXIST so client and server agree on the event index.
Restored from Valve's own HLDS (`steamcmd` app 90, `mod dmc`); the `door\*.sc`
there md5-match the staged ones, which is what proves the provenance.
**The client-side symptom is worse than the server's**: a joiner missing the
files connects, holds a slot (`players: 2 active` with only one listed) and
sticks on "Server # 1" forever with no error anywhere. GAMESYNC both ends.

**2. The HalfLife1 tree is protocol 45, not 46 — so no host-side dedicated
server is reachable from it.** The tree's own doc said 46. The engine banner
reads `Half-Life 45/1.1.0.8 (hw build 1792)`, and a Steam-era HLDS stood up on
this host (app 90, `Exe version 1.1.2.2/Stdio`, port 27020) refused it with
*"This server is using a newer protocol ( 48 ) than your client ( 45 )"*.
So standing up valve/gearbox/tfc/dmc servers on `.132` would produce servers no
fleet box can join. The only route to one is to run those mods on the
**CounterStrike16** tree's engine, which IS protocol 48 — a re-staging job, not
a config change.

**3. Hidden & Dangerous' LAN launchers passed an option the binary does not
implement.** Both passed `net_connection_provider tcpip`, quoting HDE.exe's own
`-help` text. That help text is stale: the parsed option table in `Bin\HDE.exe`
is `safe language profile datadisk net_port net_address net_session_name
sound_caps graph_caps net_cpu_schedule net_player net_num net_log net_join
net_host sleep stop mission launch_app direct_trans releasedll position
resolution help` — **no `net_connection_provider`, no `net_connect`** — so the
parser choked on the next token and the game died on
`Unknown command-line option: tcpip`. Removed from both launchers. **A binary's
help text is not its option table; read the table.**

**4. Red Faction refuses ALL multiplayer until `HKCU\...\Volition\Red Faction\
UpdateRate` is non-zero — and the dedicated server hides that behind a bound
port.** Client MULTI and `rf.exe -dedicated dm` both print *"You have not
properly selected your network connection in the launcher"*; the server then
prints "Hit a key to exit..." **after** it has already bound UDP 7755, so
`netstat` shows a listening port for a server that is dead. The value is a rate
in **bytes per second**, not an enum: `0x30d40` = 200000 = the launcher's
"T1/LAN" radio. There is no `ConnectionSpeed` under HKLM — that was tried first,
merges cleanly and does nothing. Seeded in the title's `install.reg`; with it,
`rf.exe -dedicated dm` reaches "Game Initializing / Red Faction Initialized /
Level Initializing" and stays up. Joining is still unproven: "Get Servers"
always contacts the dead THQ Game Tracker even in LAN-Only mode and with
`-lanonly`, and Add Server + Refresh All leaves the list empty.

**Measured negatives worth keeping.** Blue Shift is **single-player only** —
`liblist.gam` says `type "SP Mission"`, `maps\` is empty and `pak1.pak` holds 37
maps every one of which is `ba_*` campaign; its `mpentity` line is inherited
boilerplate, not a capability. Max Payne 1 has **no multiplayer** — `MaxPayne.exe`
imports no WS2_32/WSOCK32/DPLAYX at all. **Aliens versus Predator Gold DOES have
LAN multiplayer** despite importing no networking DLL: it creates DirectPlay
through COM (`ole32`), and `avp.exe` contains `DPSPGUID_TCPIP`, `DPSPGUID_IPX`
and `IID_IDirectPlay4A` plus an `IP_Address\` store and `-server` / `-ip %%s` /
`-n %%s` switches — but it is exclusive-fullscreen Direct3D with no windowed
mode, so the agent's GDI screenshot is an **all-black frame** and its menus
cannot be seen or driven. Turok 2's `+connect <ip>` (which its README claimed
was the LAN join path, from a string in the exe rather than a test) answers
*"Unable to contact the GameManager."* — while the joiner's own GameSpy Lite
browser lists the host correctly, so discovery works and only the connect step
does not.

---

## DOOM 3 staged; C&C Generals still walled by SafeDisc 2.80 (2026-08-31)

Two copy-protection findings, one solved and one measured to a stop.

**1. A CD key was never Doom 3's only blocker — retail 1.0 is SafeDisc-wrapped.**
The previous note read "genuinely ONE FILE away from done: `base\doomkey`". Half
true. On `.123` with no disc and no key, retail `Doom3.exe` raises a modal
**"Cannot locate the DVD-ROM" before any key prompt**. It is plain in the PE:
sections `stxt774`/`stxt371`, and the three dwords after the
`BoG_ *90.0&!!  Yy>` marker **at file offset 0xfd4** read `3 / 0x14 / 0x16` =
**SafeDisc 3.20.022**. That offset+3-dword read is the cheap way to get an exact
SafeDisc version out of any wrapped binary and it is worth doing FIRST — it
would have redirected a whole session.

**2. id's OFFICIAL 1.3 patch ships an exe with no wrapper at all**, which is what
actually unblocked the title. Pull it without installing: run the InstallShield
setup once, take `%TEMP%\_is2\Doom 3.msi`, `7z x` it, and the 5,832,704-byte
stream `_02405D10997B49D29A16742747F2174E` is the exe — six ordinary sections
including `.reloc`, no `stxt*`, no `BoG_`, no `secdrv` string. Verified on `.133`
end to end: retail installed from the owner's three images, official 1.3 applied,
image **unmounted**, game reached its main menu with every optical drive empty.
**The scene crack on the same share is byte-for-byte the same SIZE** (5,832,704),
so size proves nothing; the digests differ —
official `7cd77c22b38c223ef1047083e374875a`, TNT crack
`362672e5e25f1ece5410750eb6192e7b`.

**3. id Tech 4 is the OPPOSITE of id Tech 3 about the command line.** Every
idTech3 title in this library needed a latched `seta r_mode` DELETED from its
staged `autoexec.cfg` because the cfg beat the command line. DOOM 3 calls
`StartupVariable` a *second* time after exec'ing `DoomConfig.cfg` — id's own
comment is "re-override anything from the config files with command line args" —
so the command line wins and the title needs no `fleetres.cfg`. Also `r_customWidth`/
`r_customHeight` are **camel-case in id Tech 4** and idTech3's lower-case spelling
is a different, silently-ignored cvar name.

**4. SafeDisc 2.80.010 (C&C Generals) is NOT satisfiable by DAEMON Tools 3.47**,
the fleet's only mounter — and the image is not what is short. All four
emulations ON (verified by post-condition: four tray checkmarks **and** a changed
`d347bus\Cfg\khjeh` blob — those four entries are TOGGLES, only "All options ON"
is a SET), mounting the owner's own `.mds`, still gives "Cannot locate the
CD-ROM". Disc 2, a fresh post-enable mount, and a `daemon.exe` restart all fail
identically. `Generals1.mds` carries a real weak-sector table (6 ranges, LBA
304,300–308,320) and the `.mdf` is a **2448-byte-sector** dump — 2352 data + 96
**subchannel**, exactly what SafeDisc needs (`784,121,328 / 2448 = 320,311`
exactly; **2352 does not divide it**, and the ISO PVD is at `16*2448+16`, so a
`dd` at 32768 reads zeros and makes the image look empty). Only disc 1 carries
the table, so disc 2 was never a candidate. Corroboration: another agent's
**BF1942 — also SafeDisc — was failing identically on the same box at the same
time**. Two titles, one mounter, one failure. Unblocking it needs SafeDisc-3-era
emulation with SPTD drive-hiding (DT 4.x / Alcohol), i.e. a third-party download,
a kernel driver and a reboot per box — the `.171` failure mode — so it is the
user's call, not an agent's.

**5. Two automation limits, both cheap to hit.** The **DOOM 3 menu is
relative-mouse**: an absolute `UICLICK` on NEW GAME does nothing, so drive it from
the command line (`+map`, `+connect`, `+spawnServer`) instead. And **GDI cannot
capture exclusive fullscreen on the Windows 7 box** — `SCREENSHOT` returned solid
black on `.246` while returning real frames on every XP box; run the Win7 end
windowed when a screenshot is the evidence.

**6. Ghost dialogs from a killed process still appear in `WINLIST` and still
block clicks.** Three stale "Cannot locate the CD-ROM" windows survived
`taskkill` of their owners on `.133` and covered the Zero Hour installer's key
fields. `ALT+SPACE` on any window forces the repaint that clears them. Until then
every click in that region lands on a dead window — and a key typed blind into
fields you cannot read proves nothing either way, which is why the ZH key is
recorded as shape-matched (5×4, 20 chars) but **not** validated.

---

## The id Tech / Quake-engine LAN lane: four new servers, two CD walls, one empty directory (2026-08-31)

Two-box LAN verification of the Quake-family and Sith-engine titles on `.123` +
`.240`, and four dedicated servers stood up on the dev host. Eight findings.

**1. "Quake 1 already has a server" was true and useless — NetQuake and
QuakeWorld are different protocols.** The staged `Quake1` tree ships
`GLQUAKE.EXE` / `WINQUAKE.EXE`, which are **NetQuake** clients and cannot join
`quakeworld-server` on 27502 at all; mvdsv cannot serve them either. Fixed by
standing up `quake1-server` on **26000** (DarkPlaces with
`sv_protocolname QUAKE`) over the library's own `ID1/PAK0.PAK`+`PAK1.PAK`.
Verified: both boxes in `e1m1`, server reporting 2 clients / 0 bots.

**2. A NetQuake or Hexen II server answers NEITHER `getstatus` NOR `status`.**
It speaks the Quake **control protocol** on the game port —
`[0x80|len:u32BE][0x02]["QUAKE"\0][3]` → `[0x83][addr\0][hostname\0][level\0][cur][max][proto]`
— and drops the other two **in silence**, so the wrong packet reports a live
host as dead. Worse, **a Hexen II host replies only to the game string
`HEXENII`**; send `QUAKE` and it is indistinguishable from an unplugged
machine. Tool: `retro-agent/scripts/game-servers/nqquery.py <ip> <port>
[QUAKE|HEXENII]`; probes wired into `gameservers.py`, `healthcheck.py` and
`gameindex/masters.py`.

**3. `SCREENSHOT` cannot capture GLQuake in exclusive fullscreen — it returns
a STALE frame, not a black one.** On `.123` the capture kept showing the
startup console long after the game was in `e1m1` and the server had logged
"player entered the game". A black frame reads as "capture failed"; a stale
frame reads as "the game is stuck", which is a much more expensive wrong
answer. Relaunch with `-window` for any screenshot evidence. (The same engine
family windowed captures perfectly.)

**4. SoF2's player lines carry THREE numbers, so the ping-0 bot rule reads the
wrong field.** `0 5 0 "B240"`, not `<score> <ping> "<name>"`. SoF2 multiplayer
ships no bots at all, so `probe_sof2` returns a hard zero rather than parsing —
calling a real person on `.123` a bot would hide the exact result the server
exists to produce.

**5. `sin.exe +set dedicated 1` with NO `+map` never opens its socket.** The
staged `ds_deathmatch.bat` had exactly that. sin.exe starts, sits in the
process list looking perfectly healthy, and `netstat` shows nothing: SiN binds
UDP **22450** (+22449) only once a level loads. Fixed in the library. This is
the project's signature failure shape — the thing reported success and was
believed.

**6. TWO of these titles are CD-locked in MULTIPLAYER ONLY, and neither says so
until you try it.**
   * **Jedi Academy**: `jamp.exe` (already v1.0.1.0 — the 1.01 patch does NOT
     remove it) runs the classic id Tech 3 `Sys_ScanForCD`. Its three strings
     sit adjacent in the binary: `"gamedata"`, `"jamp.exe"`, `"JEDIACAD"` — a
     DRIVE_CDROM whose volume label is `JEDIACAD`. A `subst` folder is
     DRIVE_FIXED and a mapped share is DRIVE_REMOTE, so neither is a way round.
   * **Soldier of Fortune 1**: single player is fine without a disc (the
     `won_set_key` line handles the key), but starting a deathmatch put up
     *"WON Error! Please insert the SOF CD and try again."* on the HOST, while
     the JOINER just sat on "Loading" forever. **Always screenshot the host
     before diagnosing the client** — the joiner looked like the broken one and
     nothing on it said otherwise. The retail disc's ISO9660 label is literally
     `SOF`. **[Superseded: single player was never fine without a disc - no
     level loads at all until `FFC11.DLL` is staged and the retail image is
     mounted (fixed in the library 2026-11-12; see "SOLDIER OF FORTUNE 1: THE
     DISC IS NOT THE GATE" and its note).]**

   Both are fixable with a labelled disc image + the fleet's mount launcher,
   and neither was landed, because on 2026-08-31 **exactly one fleet box
   (`.240`) had a virtual disc mounter installed** — so the two-machine proof
   this fleet requires could not be produced, and a staged fix nobody can test
   is a guess.

**7. OpenJK's prebuilt Windows binaries CANNOT RUN ON THIS FLEET.** They are
the obvious answer to the Jedi Academy CD check (OpenJK has none) and they are
dead on arrival: `openjk.x86.exe` and every DLL beside it are PE
**SubsystemVersion 6.0** and import `MSVCP140` / `VCRUNTIME140` /
`api-ms-win-crt-*` / `AcquireSRWLockExclusive` / `WakeAllConditionVariable`.
XP's loader refuses that before a single instruction runs. A **mingw**
cross-build would produce a 4.0-subsystem binary and is the only version of
that idea worth trying; the Linux `openjkded` built here with
`-DUseInternalZlib=OFF` (the bundled zlib is K&R-era and will not compile under
gcc 15) works fine and is what `jka-server` runs.

**8. Jedi Knight DF2 / Mysteries of the Sith are blocked by an EMPTY
DIRECTORY, and the error names nothing about it.** Host Game accepts every
setting and then answers **"No Valid Characters"**. Both games need a pilot
(`player\<name>\<name>.plr`) *and* a multiplayer character
(`.mpc`) before they can host or join, and the retail tree ships `player\`
empty. Both files are plain text and **the name comes from the FILENAME**, so a
ready-made pair now ships in the library as `player\fleet\fleet.plr` +
`fleet.mpc` for each title. With it staged, a fresh box goes straight to a
Players list instead of a name-entry box. Verified by copying `.123`'s pair to
`.240` and joining. (Neither game has a dedicated server on any platform;
DirectPlay TCP/IP, peer-hosted, and the joiner finds the host by leaving
"Locate Session" **blank**. Two ESTABLISHED TCP:2300 links between the boxes is
the objective proof.)

**Bonus trap:** DF2 runs an 8-bit palettised DirectDraw surface and the agent's
GDI `SCREENSHOT` loses the palette — menus come back as legible text on black,
the 3D view as almost nothing. Do **not** read that as a rendering fault; its
sequel MotS is 16-bit and screenshots perfectly, which is how we confirmed
DF2's one-line network-provider list was a palette artefact and not a missing
DirectPlay service provider.

## The Unreal Gold / Deus Ex LAN lane: what joins what, and the 227k trap (2026-08-31)

Two-box LAN verification of the Unreal-engine and RTS titles on `.143` + `.246`.
Five findings, each of which cost real time.

**1. A 226 client CANNOT join an OldUnreal 227k server, and the version handshake
says it can.** The 227k Linux dedicated server (`ucc-bin-amd64`, built from
`OldUnreal-UnrealPatch227k-Linux.tar.bz2` over the staged Unreal Gold data in
`~/unreal-server`) runs fine on the dev host and advertises `\mingamever\224` in
its GameSpy reply — which reads as "any client from 224 up is welcome". It is
not. `mingamever` is only the version-NUMBER floor; the package generation check
still applies, and the retail 226 client aborts with

```
DevNet: PendingLevel received: CHALLENGE VER=226 RVER=227 ...
DevNet: PendingLevel received: USES ... PKG="UnrealI" FLAGS=0 SIZE=23850693 GEN=6
Warning: Failed to load 'UnrealI': Package 'UnrealI' version mismatch
NetComeGo: Close TcpipConnection0
```

`FLAGS=0` means the package is not downloadable either, so there is no recovery.
**This is the opposite of the UT99 result** (a retail 436 client DOES join our
469e server) — do not generalise one to the other. Upgrading the staged tree to
227k would fix it and is NOT worth it: `objdump` over the 227k Windows build
counts ~15,500 SSE2 instructions in `Engine.dll` alone, so it would take Unreal
Gold away from `.124`, `.133` and `.143`, which is a worse outcome than having no
host-side server. **Unreal Gold's dedicated server therefore runs on a fleet box**
(`Host Unreal Gold LAN.bat`, added to the staged tree, verified), not on .132.

**2. UE1 ignores a server address on the COMMAND LINE.** `Unreal.exe
192.168.1.143:7777` logs `Browse: 192.168.1.143:7777/Index.unr` — the engine
appends `[URL] Map` — the browse fails, and the client drops to the intro map
**with no error line anywhere**. The console `open <ip>:<port>` builds the URL
correctly (`LoadMap: <ip>:7777/DmDeck16`) and joins. Same for Deus Ex.

**3. Deus Ex has no console key and its menu is relative-mouse — bind a KEY to the
console command instead.** `DefUser.ini` ships `Tilde=` (empty), and absolute
`UICLICK`s move the menu cursor by deltas, so they land unpredictably. The route
that works in one shot is a User.ini binding whose value IS the console command:
`F5=open 192.168.1.143:7790`, then `UIKEY F5`. No menu, no console, no typing.
(Deus Ex's main menu also does not appear until the window gets a click — the
rotating logo looks like a hang and is not one.)

**4. WinCDEmu can sit in `Status=Error` with no drive letter, and `batchmnt`
reports success anyway.** On `.246` seven disc-mounting titles were dead:
`batchmnt.exe <iso>` printed "The operation completed successfully" (or "is
already mounted!"), `batchmnt /list` was EMPTY, and no drive appeared —
`wmic cdrom get Drive,Name,Status` was the only thing that told the truth
(`Name=WinCDEmu drive, Status=Error, Drive=` blank). **A reboot fixed it**; the
driver had been installed without one. The staged launcher's `MOUNT FAILED`
banner was correct throughout — this is that banner doing its job.
Also note `.246` is 32-bit Win7, so `batchmnt64.exe` refuses to run there, and
`cmd /c "A" "B"` with two quoted paths mangles the command line: use
`cmd /c ""A" "B""`.

**5. `.143` reboots when Unreal Gold initialises its display, but the UCC
dedicated server is safe.** `Unreal.exe` on `.143` gets as far as
`Init: D3D Device: szDescription=NVIDIA GeForce 6800` and the box hard-resets
(uptime 88 s afterwards) — twice, with GlideDrv and with D3DDrv forced. Running
the *server* (`UCC.exe server`) never touches a renderer and is completely
stable, which is what made the two-box proof possible at all. Related: driving
that box's UE1 client into **windowed SoftDrv left the display stuck at
800x600x4bpp @1Hz**, where `DISPLAYCFG set` answers "mode not supported by
display driver" for every mode and StarCraft dies with a DirectDraw error. Only
a reboot clears it. Do not put `.143` into UE1 windowed mode.

---

## 1,842 bytes shipped to the fleet with no source — and were recovered from the binary (2026-08-31)

**The `DOSGAME.EXE` the fleet ran had not been buildable from the repo since
2026-08-26, and nothing said so for five days.** `git HEAD` rebuilt byte-exactly
to 111,170 B; the share carried 113,012 B. The extra bytes were a real feature —
a self-extracting-archive test in the launcher choice, plus a registry-repair
rule — built, published, and never committed. `git log --all -S` with no path
filter, `git grep` over every reachable commit, and a filesystem sweep of every
`dosgame.c` on the host all came back empty. A `make` plus a `copy` would have
deleted it permanently and silently.

**A lost binary is not lost work.** The reconstruction was recovered from the
artifact and is now proven equivalent, not merely plausible:

1. Build the **exact ancestor commit** (the last one before the publish date).
   That gives a control whose only difference from the shipped binary is the
   lost work — without it you are diffing a moving target.
2. `wcl -fm=` for the **segment map**, which turns a file offset into "our
   code" / "library code" / "a string constant". The string-constant diff
   alone named a *second*, silent change nobody had noticed (`".OLD"` — the
   oversized log is now renamed, not deleted).
3. **Find code by the constants it loads.** A format string's DGROUP offset
   shows up in the code as a 2-byte immediate (`mov ax, 0x627`), so searching
   for that immediate locates every call site of every log message in *both*
   binaries — which is what maps unknown addresses onto known source lines.
4. Disassemble 16-bit with capstone; the map file names the library routines,
   so `call 0x59c6` reads as `strrchr`, and `test byte [tbl+c], 0xe0` is
   `isalnum` (`_LOWER|_UPPER|_DIGIT`, from `watcom/h/ctype.h`).
5. **Reconstruct → rebuild → diff → iterate.** The first attempt already hit
   the exact size (113,012 B) with 18,206 bytes differing; the differences
   pointed straight at a missing `sz >= 0` guard and a 520- not 516-byte
   buffer. Final: **57 differing bytes, every one a stack-frame displacement**
   — normalise `[bp ± X]` out of both disassemblies and there are **0
   instruction differences across all 9,885 instructions**, with the data
   segment byte-identical. That is proof; "it looks right" is not.

**The reusable lesson is the check, not the archaeology.** `check-published.py`
now runs `--strict` inside `run_dos_tests.sh`, so the repo and the share can
never silently diverge again in *either* direction. The same shape has bitten
this project from the other side (the share's `NETUP.BAT` was stale against
git, and a share rebuild once deleted the whole `Utility\Retro Automation\`
tree). **Compare before you publish, and publish only from a build you can
reproduce.**

Details: `retro-agent/scripts/dosgames/README.md` ("how the lost feature was
recovered").

---

## Half-Life fell back to 400x300 because we asked a 1999 engine for 16:9 (2026-08-30)

**Every widescreen box was running Half-Life at 400x300 — and it looked like a
success.** The launcher said `-full`, the game really was fullscreen, the
desktop mode really did change, no error appeared anywhere, and `install.reg`
had already seeded a sane 1024x768. The five staged launchers passed
`-w %FR_W% -h %FR_H%`, which on a 1080p panel is `-w 1920 -h 1080`.

**The WON GoldSrc engine (1.1.0.8, `hw build 1792`) has a FIXED 4:3 MODE TABLE
and no widescreen mode at all. Handed one, it does not degrade to the nearest
sensible mode — it falls to the BOTTOM of its table, 400x300, and takes the
whole desktop with it.**

MEASURED on `.240` (1920x1080 panel), same launcher, one token changed,
`DISPLAYCFG get` read after `+map crossfire`:

| switch | resulting desktop | window |
|---|---|---|
| `-w 1920 -h 1080` | **400x300** | 400x300 |
| `-w 1280 -h 960` | 1280x960 | 1280x960 |
| `-w 1280 -h 1024` | **1280x960** — silently remapped to 4:3 | 1280x960 |

Fixed by switching all five launchers to **`%FR_W43% / %FR_H43%`**, the pair
`FLEETRES.BAT` already publishes for exactly this case ("resolution for an
engine that is 4:3-only"). A 4:3 CRT box gets the same answer from both pairs,
so it costs those boxes nothing.

**Why it survived:** it was invisible on the CRT boxes and broken on every
widescreen one, and the failure mode was a *working game at a silly size*
rather than an error. `install.reg` seeding 1024x768 also made the tree look
correct on inspection — the registry is simply overridden by the switch.

**The general rule:** `FR_W/FR_H` is for an engine that can do widescreen.
Before using it, ask whether the engine has a mode TABLE. A pre-2000 engine
usually does, and handing it an entry that is not in that table is not a
graceful degrade.

---

## UT2004's browser queries a different PORT and PROTOCOL than our health probe (2026-08-30)

**The fleet's UT2004 favourite showed the right name and `Ping N/A` for ever,
while the host-side probe answered on that same server in 49 ms.** Server up,
client unable to query it — and nothing on either side reported an error.

A UT2004 server opens **two** query listeners and they are not interchangeable:

| listener | port | protocol | who speaks it |
|---|---|---|---|
| `IpServer.UdpServerQuery` | **game port + 1** (7778) | Epic's **binary** query | the **in-game server browser**, and only this |
| `OldQueryPortNumber` | game port + 10 (7787) | legacy GameSpy `\status\` **text** | third-party tools — *including ours* |

`scripts/gameindex/sync.py` carries `query_port=7787` because that is where
**our** GameSpy probe gets an answer, and the favourites writer reused that
value verbatim. So the client sent its binary query to the GameSpy listener,
which never replies.

MEASURED on `.240` with three favourites differing only in `QueryPort`, and a
UDP sink bound to the third:

```
QueryPort=7778   -> name resolved to "NSC Retro Fleet Arena", DM-Rankin,
                    0/12 players, ping 54
QueryPort=7787   -> N/A
QueryPort=29000  -> N/A, and the sink logged the client's actual query as
                    b"\x80\x00\x00\x00\x00"  -- the binary UdpServerQuery,
                    NOT \status\
```

So the client honours `QueryPort` verbatim and speaks only the binary protocol.
Fixed by deriving it as **game port + 1 per server** (`_ut2k4_query_port()`) —
hard-coding 7778 would fix the fleet server and break every other one a master
hands us.

**UT99 is deliberately untouched**: its browser speaks the same GameSpy protocol
our probe does, so there the probed port IS the right one — and it happens to be
port + 1 as well. **That coincidence is the whole reason this stayed invisible**:
one server where the two meanings of "query port" agree, one where they do not,
and a single field carrying both.

---

## The current agent could not LOAD on Windows 98 — seven NT-only static imports (2026-08-30)

**`.243` (`N5R5L9`, Win98SE, Pentium P54C) was stranded on agent 1.30.0 while
the fleet ran 1.78.0, and 1.78.0 would not start there at all — it wrote NO log
file, so `main()` was never reached.** `agent/src/main.c` names that exact
symptom at its `log_init()` call: no `main() entered` line means the failure was
at **EXE LOAD**, before a single instruction of ours ran.

Diffing the PE **import tables** of the 1.30.0 that runs on that box against the
1.78.0 that does not produced seven new names, every one NT-only:

| import | source site | why 9x cannot resolve it |
|---|---|---|
| `OpenSCManagerA` `OpenServiceA` `ControlService` `QueryServiceStatus` `CloseServiceHandle` `ChangeServiceConfigA` | `retrowall.c` (stopping the Themes service) | **Windows 9x has no Service Control Manager** — its `advapi32.dll` exports none of that family |
| `CM_Get_DevNode_Status` | `gamesync.c` (driver reclaim / missing-driver scan) | `setupapi.dll` on NT, **`cfgmgr32.dll` on 9x** |

**A static import the loader cannot resolve kills the WHOLE PROCESS at load
time.** No lazy binding, no error dialog, nothing on the box to point at it —
identical, from the outside, to a machine that simply never boots its agent.

Fixed in agent **1.78.1**: all seven resolve at runtime through the new
`agent/src/ntdyn.c` (`GetProcAddress`), degrading gracefully — on 9x
`ntdyn_scm_available()` is false and retrowall logs *"no Service Control Manager
on this Windows - leaving the Themes service alone"*. `video.c`'s own duplicate
`CM_Get_DevNode_Status` loader was folded into the same module; `service.c`'s
larger table (NT service-mode entry points) was always dynamic and was never
part of this bug. Import count 240 → 233, and the diff is **exactly** those
seven — nothing else moved. The pseudo-reloc list is still empty
(`LIST == LIST_END`), so the two dead CMOV helpers stay unreachable on a genuine
Pentium.

**Three things worth carrying forward:**

- **A source grep would not have caught it, and did not.** `OpenSCManagerA(...)`
  is perfectly ordinary C, and both offending files sat right beside modules
  that already resolved the same names dynamically (`service.c`, `video.c`).
  ONE direct call anywhere recreates the import. So the guard is a **PE
  import-table assertion on the BUILT binary** —
  `tests/python/test_agent_win9x_imports.py`, confirmed to fail on the
  origin/master build (all seven found) and pass on the fix.
- **Do not widen the ban list by resemblance.** The four `SetupDi*`,
  `AdjustTokenPrivileges`, `OpenProcessToken` and `LookupPrivilegeValueA` are
  imported by 1.30.0 **as well**, and that binary runs fine on this box. The
  test asserts they are STILL imported, so a later "cleanup" cannot quietly
  delete working functionality in the name of 9x safety.
- **This became a safety mechanism the moment 9x auto-update started working.**
  `spawn_helper()` passing `lpThreadId = NULL` is accepted by NT and **rejected
  by Win95/98 with error 87**, so on 9x the `autoupdate`, `retrowall`,
  `watchdog`, `dosstage` and `sharelog` threads silently never started — which
  is the only reason `.243` never pulled the unloadable binary and bricked
  itself. With that fixed, a 9x box now auto-updates like any other, and a
  future NT-only import would take it dark with **no supervision at all** (the
  `RetroAgent` Run key fires only at logon; recovery needs someone at the
  keyboard).

**Independent confirmation that `.243` has no remote route while its agent is
down:** `nmblookup -A` returns `N5R5L9<00>`, `<03>` and `WORKGROUP<00>` and
**no `<20>`** — the File Server Service name. File and printer sharing is not
enabled, so SMB/impacket cannot reach its filesystem even though 139 is open.
No agent + no `<20>` = keyboard.

---

## The fleet's DOSGAME.EXE is not this repo's build, and its source is LOST (2026-08-30)

> **RESOLVED 2026-08-31 — the source was recovered from the binary, the
> reconstruction is proven equivalent, and the share now carries a build
> this repo makes. See the top entry of this file for the method. Kept
> because how it HAPPENED is still the useful half.**

Publishing a rebuilt `DOSGAME.EXE` was stopped one command short by a size
mismatch, and the mismatch was this:

    git HEAD, rebuilt         111,170 B   (byte-exact reproduction)
    share, dated 2026-08-26   113,012 B

The extra **1,842 bytes are real work that exists in no commit, on no branch, in
no worktree and in no file on this host** — four log strings the repository has
never produced:

    pick:   %s is a self-extracting archive, not the game
    pick:   %s -> %s (self-extracting archive; needs setup run)
    pick:   %s -> %s (skip-listed, but it is the only thing that runs here)
    registry: DROP %s - launcher "%s" is a self-extracting archive, not the
              game; re-deriving

i.e. a launcher-choice refinement plus a registry-repair rule, built, published
to the fleet, and never committed. Searched exhaustively before concluding it:
`git log --all -S` over the whole history **with no path filter** (a path filter
would miss a rename), `git grep` across every reachable commit, and a filesystem
sweep of every `dosgame.c` on the host.

**So `make` + `copy` over the share deletes it permanently.** The 2026-08-30
`DOSGAME.TXT` support was therefore committed and deliberately **not published**
— publishing is a trade (a staged-library fix for a shareware-install fix) and a
person has to make it.

The README already warned that *the share can be stale relative to the repo,
silently* (the CRLF batch files). **It drifts in BOTH directions**, and the
other direction is the dangerous one: stale costs you a fix, divergent costs you
the source. `retro-agent/scripts/dosgames/check-published.py` now says which,
prints it from the DOS suite, and reports rather than failing — a check that
broke every session's `run_all.sh` today, over a known unresolved fact, would
just train everyone to ignore it.

## The Pentium 1 was refused every DOS game by a floor that described DOSBox, not the game (2026-08-30)

**Four staged titles — Descent 1, Descent 2, Carmageddon 1, Redneck Rampage —
each stated `min_cpu_mhz` 350-400 at the TITLE level of `requires.json`, with a
note that said so in as many words: *"the floor is the emulator's host cost"*.**
It is: DOSBox needs roughly a gigahertz to emulate a 486. But the title-level
floor is what decides whether the tree is **copied at all**, so the fleet's only
genuine Pentium 1 (`.243`, Compaq Deskpro 2000, Win98 SE) received none of them
— while **the DOS binaries those emulators are running are native to that
machine and above spec for it**. Descent 1's own `DESCENT.FAQ`, staged in its
tree, puts the requirement at *"486 or Pentium processor, 8 MB RAM"*.

The explanation was sitting in the file the whole time. **A cost a WRAPPER pays
must be stated on the shortcut that pays it**, never on the title. Moved into
`shortcuts` (the schema already supported it — it is the BF1942 disc-mount
case); the gate simulation for that box went from `1 run / 5 marginal / 31 no`
to `3 run`, with all five Descent 1 icons correctly suppressed and each saying
why.

**A title-level `requires_capabilities` has the same shape and was ALSO wrong.**
Shortcut rules inherit the title level, so Descent 2's title-level
`disc_mount` suppressed **both** its shortcuts — including the DXX-Rebirth one
whose own launcher header reads *"NO DISC, NO MOUNTER"*. On `.123` and `.246`,
neither of which has a mounter, **Descent II has had no desktop icon at all**
and nothing said why. (`"requires_capabilities": []` on that shortcut clears it;
an absent list would not — presence decides, not value.)

## DXX-Rebirth's CMOV floor is in a DLL its launcher never mentions (2026-08-30)

`d1x-rebirth.exe` and `d2x-rebirth.exe` carry **0 CMOV**, so counting
instructions in "the game" finds nothing and the title reads as safe for a
Pentium 1. The floor is in the **load-time imports**: `d1x-rebirth.exe`'s import
table names `SDL.dll` (**286 CMOV**) and `SDL_mixer.dll` (**117**), which map at
process start; `libmikmod-2.dll` (**544**) sits behind SDL_mixer. Neither
`SDL_mixer.dll` nor `libmikmod-2.dll` contains a single `cpuid`, so there is no
dispatch and the i686 baseline is unconditional.

This corrects an earlier note in `retro-agent/scripts/gamegate/SCHEMA.md` which
said a Pentium 1 "faults there when music initialises, not at startup" — the
import table says the exposure begins at load.

**The same binaries give the OPPOSITE answer for MMX**, and that is the point of
the discriminators: `SDL.dll` has 73 MMX-register references, **14 `cpuid`
sites**, and exports `SDL_HasMMX`/`SDL_HasSSE`/`SDL_Has3DNow`. That is a runtime
dispatch, so declaring `mmx` would refuse the title on machines that run it
perfectly. **Look past the executable named in `launch.txt` to what it imports.**

## The DOS menu could not find the DOS build in a staged tree (2026-08-30)

`DOSGAME.EXE` already scans `C:\GAMES`, which is exactly where `GAMESYNC`
deploys a staged title — so the games were in front of it all along. What it
could not do is pick the launcher, because a staged tree is built for **Windows**
and carries a DOSBox, several `Play <Game>.bat` wrappers and Win32 binaries
beside the DOS ones. Measured in DOSBox against the real file lists:

| directory | the guess picks | what that is in real DOS |
|---|---|---|
| `C:\GAMES\QUAKE1` | `GLQUAKE.EXE` | a Win32 PE |
| `C:\GAMES\DESCENT1` | `DESCENT1.BAT` | a cmd.exe batch, opening with `cd /d` |

Not a bug in the heuristic — no ranking of 8.3 names can tell which of two real
executables is the DOS one. The tree now says it, in `DOSGAME.TXT`
(`<8.3 launcher><TAB><title>`). **The file's own name had to be 8.3**: a
`dosnative.txt` reaches real DOS as `DOSNAT~1.TXT`, a mangled alias that depends
on what else is in the directory.

## Every staged `Play *.bat` is cmd.exe-dialect, and the Pentium 1 is COMMAND.COM (2026-08-30, UNVERIFIED ON HARDWARE)

Every launcher in the staged library opens with `call "%~dp0FLEETRES.BAT"` and
`cd /d "%~dp0"`, and several end `start "" GAME.EXE`. **`%~dp0`, `cd /d` and
`start "<title>"` are all NT/cmd.exe extensions**; Win9x `COMMAND.COM` has none
of them. That includes `Play Quake - Software.bat` — the single Windows shortcut
the capability gate approves for `.243`. If true on hardware, every staged
Windows shortcut on a Win9x box is a desktop icon that does nothing.

Flagged rather than fixed: it is a library-wide change and it needs one `EXEC`
on that box to settle. **Test it before believing a Windows shortcut works on a
Win9x machine.**

## `.243`'s RAM was 31 MB in the docs and 127 MB in the machine (2026-08-30)

A whole gate simulation was built on the documented 31 MB and several of its
refusals were RAM-driven and simply wrong. The SIMMs had been changed and
nothing recorded it — the same shape as `.124`'s Voodoo 3 and `.133`'s Voodoo5
6000. On this box the binding constraint is **617 MB of free disk**, which is
what `disk_mb` in `requires.json` exists for, and which no amount of CPU
reasoning would have found.

## A retail 436 UT99 client DOES join our 469e server — the claim that it cannot was never measured (2026-08-30)

**Three fleet boxes were recorded as having "no route to UT99 multiplayer", and
a task was raised to stand up a second, 436-compatible dedicated server. None of
it was necessary.** `.124`, `.133` and `.143` cannot run any 469e client — that
part is real and stands (SSE2, see the entry below) — but the retail **436**
tree the library already stages joins the fleet's **469e** server perfectly.

**Measured, two boxes in one match, both ends screenshotted:**

| | |
|---|---|
| `.143` | Athlon K7, `fpu,mmx,cmov,3dnow` — **no SSE at all** |
| `.133` | dual Pentium III, `fpu,mmx,cmov,sse` — **SSE1, no SSE2** |

Server log for each, on the live `ut99-server` (`:7797`):

    Open MyLevel ... 192.168.1.143:1301
    Level server received: HELLO REVISION=0 MINVER=400 VER=436
    Level server received: JOIN
    Join succeeded: pigga

and the scoreboard on `.143` then listed both humans (`pigga` ping 18,
`Player2` ping 19) beside four bots at ping 0, while `.133` rendered live play.

**The client's own browser states the rule.** `.143`'s 436 LAN Servers tab shows
`NSC Retro Fleet Arena (UT99)` at ping 19 with a rules panel reading
**`Game Version 469` / `Min. Compatible Version 432`**. UT99's join is a
**VERSION handshake with a floor** — not a package-hash or ServerPackages check.
469e's `GetMinNetVersion()` returns 432 and our server's ini already carried
`MinClientVersion=432`; 436 clears it.

**Why the wrong claim survived.** Every source agreed with every other because
they were all copies of one unmeasured inference — FINDINGS.md, both
`requires.json` notes, and the task brief. Three cheap checks each refuted it and
none had been run: OldUnreal's own `ReleaseNotes.md`, shipped **in the server
directory**, says in five separate places that "Version 469x is completely
network compatible with all previous public releases of UT (down to 432)"; the
live ini says `MinClientVersion=432`; and the staged
`Join fleet UT99 server - 436.bat` **already carried a hardware verification
from the previous day** saying it joined first time. The correct claim was
sitting inside the library while the docs said the opposite.

**The lesson is the one this repo keeps paying for, inverted.** The usual failure
is a tool reporting success that nobody checks. This is the mirror image: a
*failure* nobody checked, which is worse, because it is self-confirming — nothing
ever tries the thing again, so no evidence ever arrives to contradict it, and the
remedy proposed (build a second server) would have added a duplicate entry to
every box's browser and a second config to keep in step, permanently.

**Do not re-derive; do not build a second UT99 server.** Pinned by
`retro-agent/tests/python/test_ut99_436_compat.py`, which also forbids the false
sentence returning to either `requires.json`.

### Two real defects found on the way, both still live

- **GAMESYNC reverts the favourites agent's UT99 work.** `.143`'s 436 favourites
  were back to the three internet servers the library ships, while `.124` still
  had the agent's seventeen — the staged `UnrealTournament.ini` is re-copied over
  whatever was written. Same shape as the `.171` case already logged. **Fixed for
  this title by pinning the fleet server into the STAGED favourites** (slot 0,
  query port **7798** — UT99 answers GameSpy on game port + 1), so it survives a
  sync. The general problem is the favourites agent's to own.
- **The earlier "UT99 browser proven on `.143`" row in this log has no screenshot
  behind it.** `/tmp/retro-screenshots/fav/143-ut99-browser.png` is the
  *Multiplayer menu*, not the browser, and no shot in that set shows a server
  list. The claim happened to be true — it is now genuinely screenshotted — but
  it was filed ahead of its evidence.

**UWindow menu mechanics, and an honest limit.** Windowed is necessary but not
sufficient. One `UICLICK` on a menu-bar item only **arms** it — UWindow sets its
selection from the mouse *move*, so the click is consumed — and a second opens
the dropdown; the game window must also have focus first, or `ESCAPE` never
raises the menu bar at all. Coordinates must be **measured off a screenshot**,
not offset from a previous session: the window lands in a different place each
launch, and `WINLIST`'s rect is the frame, not the viewport.

**Even with all of that right, the Server Browser opened exactly ONCE in about
ten attempts across `.124`, `.133` and `.143`.** The menu navigates reliably and
the dropdown item visibly activates (the menu closes), and then no browser
window appears. Two things are worth knowing before spending an afternoon on it:
`Find Internet Games` **never** produced a window on any box — it wants the
master-server list first, and those masters are dead — whereas `Open Location`
is what created the browser on the one occasion it worked. **Do not treat "the
browser did not open" as evidence about the server or the favourites file.** The
file content is checkable directly (`DOWNLOAD` the ini and read
`[UBrowser.UBrowserFavoritesFact]`), and that is the check to rely on.

---

## The staged-library validator is SHARE-BOUND, and 24 of them will deadlock each other (2026-08-30)

`scripts/validate-staged-library.py` walks every title's whole tree over CIFS.
With several fleet agents each running it — **24 concurrent copies** were live
at one point today, all in uninterruptible IO wait (`D` state) — a single run
got no timeslice for **over 25 minutes** and produced no output at all. It does
not fail, it does not print, it just never returns, which is indistinguishable
from a hang in the tool itself.

**The escape hatch is a second transport to the same server.** The share is also
reachable through gvfs, which is not contended by the processes hammering
`/mnt/retro-share`:

```bash
python3 scripts/validate-staged-library.py --quiet \
  --library "/run/user/1000/gvfs/smb-share:server=192.168.1.122,share=files,user=voidsstr/Files/Games-Library"
```

That returned `38 titles checked / DEPLOYABLE` in the time the CIFS run was
still queued. Mount it non-interactively with:

```bash
printf 'password\nWORKGROUP\n0\n' | gio mount "smb://voidsstr@192.168.1.122/files"
```

**AND THE HARNESS BLAMED THE LIBRARY FOR IT.** When one of those runs was
killed mid-walk, `subprocess.run(capture_output=True)` lost its buffers with it,
so `tests/test_staged_library.py` printed

```
== the staged library would deploy cleanly to a new box ==
  FAIL  the library would NOT deploy cleanly - see above
```

with **nothing above it** — while three independent validator runs either side
of it, across both transports, all said `38 titles checked / DEPLOYABLE`. The
library was never broken; the measurement was. "Could not be measured" and "it
failed" are different calls to action, and only the second is a fault. The
wrapper now reports a signal death as `KILLED by signal N ... this is not a
library failure`, and a silent nonzero exit as `exited without reporting
anything`. Both still fail the suite — an unmeasured library is not a pass —
they just no longer point at the wrong thing.

Same trick applies to any share-bound sweep, and it is the only way to write to
the library from the dev host at all: **`/mnt/retro-share` is mounted `ro` in
`/etc/fstab`**, and `mount.cifs` is setuid but refuses a mountpoint that is not
in fstab. gvfs is the writable path.

## A box can LOSE its EDID across a reboot, and the fallback took the fault back (2026-08-30)

`.133` was measured in the morning as `pnp=VSC384D`, preferred timing
1280x1024@85, **physical size 37x28 cm** — a **4:3 tube** driven at 5:4 — and
`FLEETRES` correctly answered **1280x960**. After a reboot the same box reported
**no EDID at all**, and the CRT branch fell through to "target = the persisted
desktop mode", handing it **1280x1024 straight back**.

So the squashed picture returned **without anyone editing anything**. That is
worth more than the fix: a per-box measurement is not a one-time fact, and a
fallback that trusts the current state will cheerfully re-create the exact
fault the measurement existed to remove.

The fallback now assumes a **4:3 tube** when there is no EDID — safe for two
structural reasons rather than luck: a **5:4 CRT essentially does not exist**
(1280x1024 on a 4:3 tube is the classic mistake, not a panel shape), and a
**widescreen LCD cannot reach that branch**, because the LCD test itself needs
EDID, so "no EDID" already means `lcd == 0`.

Verified after the change: `.133` → 1280x960 (4:3); `.143` and `.124`, also
EDID-less and already 4:3, unchanged at 1024x768; `.246`'s LCD path untouched.
`FR_EDID` now reports 1/0 so a **measured** panel and an **inferred** one stop
looking identical.

**Three of the eight boxes now present no EDID** (`.124`, `.133`, `.143`).
Plugging those monitors into a port that carries DDC would turn three
inferences back into measurements.

## A staged block that is COPIED goes stale in every title at once (2026-08-30)

Halo was staged with the FLEETRES block **hand-pasted** into its launcher — the
pre-`FLEETRES.BAT` form — so the title shipped `FLEETRES.EXE` with no
`FLEETRES.BAT`, every `%FR_*%` fell through to the 1024x768 fallbacks, and
`validate-staged-library.py` failed the whole library.

**The doc was half the defect.** `README-FLEETRES.md` carried a section headed
*"The standard launcher block — paste this into every `Play <Game>.bat`"*
containing precisely the block that was copied, left over from before
`FLEETRES.BAT` existed. Whoever staged Halo **followed the documentation
correctly and got a broken title.** That section now says the opposite.

Its `-vidmode %FR_W%,%FR_H%,60` was the same defect one field to the right:
**60 Hz is a staged constant too**, and wrong on every CRT box — measured the
same day, `.143` runs **100 Hz**, `.133` **85 Hz**, `.124` **75 Hz**. `FR_HZ`
now carries the persisted mode's refresh, clamped to 50–240 so a driver
reporting 0 Hz is not handed to the game.

## "The disc image is right there" is not the same as "the disc check passes" (Generals, 2026-08-30)

C&C Generals was investigated end to end for staging and is **blocked on
SafeDisc 2**, and the way that conclusion was reached is the reusable part.

**Mounting the image changed nothing**: disc 1 on Daemon Tools 3.47 produced the
*identical* "Cannot locate the CD-ROM" modal as mounting nothing at all.

**PARSE the `.mds`, do not judge it by size.** The first reading here was "these
`.mds` files are 1198/1038/486 bytes, far too small for protection data, so this
is a plain data rip" — and **that was wrong**, which is exactly the phantom-fact
failure CLAUDE.md warns about. Parsed properly (header block pointer at 0x54),
`Generals1.mds` carries a real protection table: the block at `0x46e` holds six
sector ranges around LBA 304,300–308,300 — the SafeDisc weak-sector region. Disc
1 is a protection-*aware* backup. The other three `.mds` files have that pointer
at zero and carry nothing. So the honest statement is "the mount failed with
Daemon Tools' emulation at its default", not "the image contains nothing to
emulate".

**Rule out `secdrv` before blaming the image, and say which you ruled out.**
`sc query secdrv` = RUNNING / AUTO_START with `system32\DRIVERS\secdrv.sys`
present. Microsoft disabled that driver in KB3086255 on later builds, so "the
protection driver is off" is a real and *different* fault from "the image is
data-only", and they present identically as a CD-ROM dialog.

**The vendor's own inner exe is not an escape hatch.** `generals.lcf` literally
says `RUN = . game.dat`, and `game.dat` has no SafeDisc sections at all — which
looks like an unprotected binary. Run it and it **exits 0, instantly, with no
window** (exactly what CLAUDE.md already records for Red Alert 2's `game.exe`).
Diffing retail `game.dat` against the scene crack's copy shows why: they differ
at **exactly three bytes** — offsets 18767, 1630763, 1775875, each `0x75` (JNZ)
→ `0xEB` (JMP). Three integrity branches forced. So "launch the inner exe" and
"apply the crack" are the same act, and a three-byte `cmp -l` settles in seconds
what an afternoon of launching cannot.

**A three-byte diff is also the cheapest provenance test there is.** The install
payload audits clean (25 PE binaries, 0 FAIL, all SubsystemVersion 4.0, stamps
1999-2003) *and* still carries a working SafeDisc wrapper — a repacker would not
leave the protection in and put the crack in a side folder. That is stronger
evidence the CABs are untouched retail than any section-layout argument, and it
needs no known-genuine control binary.

**Two mechanical traps in the same job, both silent:**
- **A `.mdf` is 2448-byte sectors** (2352 raw + 96 subchannel) when Daemon Tools
  wrote it. The ISO PVD is at `16*2448+16 = 39184`, **not** 32768 and not
  `16*2352+16`, so a `dd` at the usual offset reads zeros and the image looks
  empty. Search for `CD001` instead of assuming. (`scripts/fleet/mdf2iso.py` in
  retro-agent now does this.)
- **`msiexec /i` on an InstallScript-MSI fails 1603** with `ISStartUp Failure.
  OpenEvent, Error = 0x6` — its custom actions need the named event that
  `setup.exe` creates. Run `setup.exe`. And mount **both** discs on separate
  virtual devices, copy every cab into ONE folder, and run setup from there: the
  MSI then never asks for a disc swap.
- **XP `xcopy` to a mapped SMB drive can copy nothing and still exit 0.** Twice,
  with `/E /I /Y` and with `/Q` removed. A generated `mkdir` + `copy /Y` batch
  worked. **Verify the post-condition** — the file count and byte total on both
  sides — never the exit code: the first `copy` run also silently dropped a
  whole subdirectory when the connection dropped mid-run, and reported nothing.

---

## A gate that reports a number can still be lying twice over (icons, 2026-08-30)

The desktop icon-rebuild gate (arrange only when the desktop actually changed)
failed **silently twice**, in two different ways, and BOTH were caught by
reading a count off real hardware within minutes. Neither was visible from the
source - the code was read carefully both times and looked right.

**Failure 1: our own sweep made the question unanswerable.** `gs_run()` begins
with `gs_sweep_desktop()`, which moves EVERY `.lnk` off the desktop before any
shortcut is written. So the test "was this `.lnk` already there just before I
wrote it?" is **always false**. Every shortcut counted as new, the gate was true
on every box on every sync, and it suppressed nothing while reporting itself as
working. Measured on .171: `shortcuts_changed=79` on a box that already had 81
icons and had changed none of them.

**Failure 2: the fix threw away its own evidence.** The repair was to sample the
icon SET before the sweep and compare at the end. Correct - except
`gs_desk_reset()` clears the snapshot as well as the counters and was sitting
ELEVEN LINES BELOW `gs_desk_snapshot()`. The set was sampled and immediately
discarded, nothing ever matched, and every rewritten shortcut counted as
*added*: `shortcuts_changed=81`, the same wrong answer by a new route. The tests
pinned `snapshot < sweep` and `settle < gate` but never `reset < snapshot`.

**THE LESSON IS ABOUT ORDER, NOT ABOUT SHORTCUTS.** A before/after comparison
has a setup step, a sample step, a mutate step and a resolve step, and *every
adjacent pair is an invariant*. Pin all of them, not the one that happened to
break first.

**And a self-inflicted one worth naming: I read an unpopulated field as a
result.** `shortcuts_changed` was written only by the end-of-run settle, so
polling it mid-sync returned `0` for the entire run and then `81` at the finish.
The mid-run zeros were reported as early evidence the fix was working. They were
not a measurement of anything. **A counter that is only computed at the end must
either not be published during the run, or must publish its running total** -
now it publishes as it accrues. Reading a not-yet-computed value as a result is
the same error as trusting a status word instead of the machine.

**A STEADY-STATE MEASUREMENT NEEDS A STEADY STATE.** The gate's whole purpose is
to suppress a sync in which nothing changed, and for a full afternoon it could
not be observed doing so - every run reported `files_written=1` and stayed
open. The suspicion was the unstampable-mtime defect (a file that re-copies
forever). It was not: **four other agents were editing the staged library
throughout**, so a different file legitimately changed on every pass. The moment
the library was quiet the same box read:

    nothing changed - icons left alone (0 file(s) written, 0 new/removed shortcut(s))
    done: 37/38 title(s) copied, ... 0 file(s) written, 0 new/removed shortcut(s)

The measurement was sound; the *environment* was not. **You cannot measure "did
anything change?" while something is changing** - and a small non-zero count
that never reaches zero looks exactly like a permanent defect. Before concluding
a no-op path is broken, establish that a no-op was actually available.

Full progression on one box, one library:

| agent | `files_written` | `shortcuts_changed` | gate |
|---|---|---|---|
| 1.75.0 | 126 | 79 | suppressed nothing |
| 1.76.0 | 1 | 79 | suppressed nothing |
| 1.77.0, busy library | 1 | **0** | still open, via files |
| **1.77.0, quiet library** | **0** | **0** | **suppresses - correct** |

**Why this argues FOR the instrumentation.** The counts were added reluctantly,
as a check on a fix already believed to work. They found two real defects in the
thing they were checking, on the first box they reached. A gate that suppresses
work must report what it saw, or "it never fires" and "it fires every time" are
indistinguishable - and both of those were true here at different times.

---

## A one-title `gamegate publish` REPLACES a box's whole verdict file, and the truncated file parses perfectly (2026-08-30)

Staging Halo, I published its gate verdict with

    gamegate.py --refresh publish --title Halo <all eight IPs>

and that **overwrote seven boxes' complete 38-title verdict files with a
one-row file each**.  Nobody noticed for half an hour because every truncated
file was *well formed*: same `# gamegate v1` header, same columns, same
profile hash — it simply had 1 row where it should have had 38.

**The rule: a per-title stager must not write the shared verdict file at all.**
If a newly staged title needs a verdict published, trigger a **full** publish
for those boxes. `--title` is for *inspecting* one decision, not for shipping
one.

**The part that actually costs something.** Every verdict in those files was
`[rule]`-derived, so each box recomputes locally and nothing broke that day.
But the point of publishing a file at all is to carry the verdicts **a Pentium
III cannot compute** — the marginal-band adjudications the LLM was called in
to make.  A truncated file silently drops exactly those.

**And a second, worse write, from the same command.** The run also carried
`--no-llm --refresh`, which inserted nine `marginal [rule]` rows over
`(profile, title, shortcut)` keys that already had an LLM adjudication.  Rule
and LLM verdicts do **not** overwrite each other — `cache.put()` stores a rule
verdict under `model=''` and an LLM one under the model name — but
`cache.get()` deliberately prefers the `model=''` row, and `decide_title()`
only escalates to the model **on a cache miss**.  So a later, perfectly normal
republish would have hit the rule row, returned `marginal`, and never
re-escalated: the adjudication still in the database but unreachable, and the
published file saying `[rule]` where a model had been consulted.  `marginal` is
fail-open, so the box would still receive the title and nothing would look
wrong.

## I nearly reported a data-loss incident that never happened (2026-08-30)

Repairing the above, I counted `decided_by='llm'` rows: **28**.  Minutes later,
after my `DELETE`, I counted again: **19**.  Nine LLM verdicts apparently
destroyed by my own repair.

They were not.  The gate agent was **republishing all eight boxes concurrently**,
with the model enabled, and its `--refresh` was deleting and rewriting rows the
whole time I was measuring.  My two counts came from two different moments of
somebody else's write.  A diff against the backup I had taken thirty seconds
earlier showed the truth: **one** row gone (the one I meant to delete) and
**eight** new `[llm]` rows appearing at 13:41:28–31 as the model re-adjudicated
`.171`.  Nothing was lost.

Two things saved it, and both are cheap:

- **`cp -a` the SQLite file before touching it.**  The backup is what turned a
  scary count into a two-line diff.
- **Diff states, do not compare counts.**  A count is a scalar taken at an
  instant; on shared state under concurrent writers it carries no information
  about what changed.

This is CLAUDE.md's *"check whether your MEASUREMENT is the broken thing"* rule
in its most expensive form — I was one message away from reporting a fabricated
incident against another agent's work, which is exactly the "phantom bug report
is worse than no report" failure that section warns about.  **Before editing
shared state another agent may be writing: back it up, and say so.**

---

## A rejected CD key that was never actually tested: Halo, mgspid.dll and the wrong PIDGen (2026-08-30)

Halo PC would not start ("Your product key is invalid", both Continue buttons
greyed out).  Halo's own **mgspid.dll** was driven to enter the key the owner
supplied and Microsoft's code answered **"Invalid CD Key!"**, which read as a
wrong key — and a second key was requested from the user on that basis.  **The
verdict was worthless.  No Halo key can pass that path on an XP box.**

- **mgspid.dll validates nothing itself.** Its string table names the real
  validator: `5011 "PIDGen.dll"`, `5012 "PIDGenSimpA"`, alongside `5001 "69771"`
  (Halo's Microsoft Product Code), `5002 "Z08-00030"` (SKU) and
  `5015 "OEM-1208613"`.  It `LoadLibraryA`s that DLL **by bare name**.
- **Halo's PIDGen.dll ships on the retail CD, not in the installed tree.**  It
  is absent from the user's 145-entry zip, from the staged tree, and from the
  entire share (case-insensitive `find`: the only `PIDGEN.DLL` files anywhere
  are the two Windows XP install-media copies under `Files/OS/XPSP3-*/I386/`).
- **So the load falls through to `C:\WINDOWS\system32\PIDGen.dll`.**  Measured
  on .145 with a purpose-built probe run from a directory with no PIDGen.dll:

      LoadLibraryA resolved to: C:\WINDOWS\system32\PIDGen.dll
      PIDGenSimpA             : present
      BINK resource #1        : present (368 bytes)

  A **`BINK` resource is the per-product elliptic-curve PUBLIC KEY** a
  25-character key's signature is checked against.  Those two are Windows XP's —
  the DLL even carries a hardcoded Windows key string.  It has no idea what MPC
  69771 is.  The ABI matches (it exports `PIDGenSimpA` taking 9 dwords, `ret
  0x24`; mgspid pushes exactly 9), so the call runs cleanly and simply answers
  no.

**The general lesson, and it is the "Make Failure VISIBLE" lesson pointed the
other way: a NEGATIVE verdict from a tool needs the same proof of soundness as a
positive one.**  "Microsoft's own code rejected it" felt authoritative; it was
Microsoft's code judging the wrong product.  A wrongly-condemned key sends the
owner hunting for media they already have.  Before recording any credential,
key or licence as bad, establish that the validator you used is the one that
belongs to that product.

**Related, and it changes what "staged" means for this title:** `halo.exe` 1.10
itself performs **no cryptographic check at all**.  Its gate at `0x0057f3f0`
only requires `HKLM\Software\Microsoft\Microsoft Games\Halo\DigitalProductID`
to exist, be exactly **164 bytes**, carry `0xA4` at 0 and version **3.0** at
offset 4, and yield a non-empty `"%05d,%09d,0,% 19.19I64d"` identity string; the
caller at `0x00541807` raises the fatal error **only** when that string comes
back empty.  The ECC check lives in PIDGen.dll and runs once, in setup.  So the
blob is built from the owner's own key by
`retro-agent/scripts/halo/make_dpid.py` (base-24 at offset 52, Halo's own MPC /
SKU / OEM id), and **the game starting is therefore NOT evidence the key is
right** — only that the tree is staged correctly.  Say so rather than implying
a validation happened.

## Halo picks its overlay layout by VERTICAL RESOLUTION, and Bungie shipped no 1080 (2026-08-30)

At the fleet's native 1920x1080 Halo paints a grey `404 Error! ... 
content\1080log.ksml ... File Not Found!` panel across its own main menu.
Keystone (Halo's overlay UI) opens `content\<height>log.ksml` and
`content\<height>editbox.ksml`; the shipped set is 480, 576, 600, 720, 768,
864, 900, 960, 1024, 1200 — 1920x1080 was not a PC mode in 2003.  Four of the
eight fleet boxes are 1080p panels and the staged launcher picks the panel's
native mode, so this hit **half the fleet** and looked like a corrupt install.
Generated in the staged tree by `scripts/halo/make_ksml.py` (the 1200 pair
scaled 0.9 vertically and 1.2 horizontally, plus a matching
`gallery/editbox1080.png` — every shipped `editboxNNNN.png` is exactly as wide
as its ksml's `width` field).

## `rd /s /q` raced an in-flight GAMESYNC and left a title half-installed (2026-08-30)

Purging `C:\Games\Halo` on .240 while a fleet-wide GAMESYNC was already copying
that very title deleted everything not yet locked, reported
`The process cannot access the file because it is being used by another
process`, and the sync then finished and reported **`state=done, 38/38 titles,
0 file error(s)`** over a tree missing `halo.exe`, `binkw32.dll`, the three
`.bik` movies and 14 other files.  The desktop shortcut it built in that state
fell back to the wrong icon (`FLEETRES.EXE`) because `launch.txt`'s explicit
`halo.exe` was not on disk yet.  **Check `GAMESYNC` is idle before you purge**,
and re-verify the file count against the library afterwards — `state=done` and
`failed_files: 0` are both true of a tree that is missing a fifth of itself.

---

## Do NOT force a Win9x shutdown to work around a blocked REBOOT (2026-08-31)

**My mistake, recorded so nobody repeats it.** `.243`'s agent answered `REBOOT`
with `OK` and then **did not reboot** — uptime kept climbing past 900 s across
sixteen polls. Win9x's `ExitWindowsEx` can be refused by any app that declines
to close, and something on that box (most likely `retro_chat.exe`, which the
autoupdate had just relaunched) was doing exactly that. **`OK` here means "the
call returned", not "the machine is going down"** — the same
check-the-post-condition trap this project keeps paying for, in a new place.

I escalated to `rundll32 shell32.dll,SHExitWindowsEx 6` (`EWX_REBOOT|EWX_FORCE`).
The box went down within 20 s **and has not come back in 20+ minutes: no ARP
entry, no 139, nothing.** Win98 brings networking up only after the GUI loads,
so a machine invisible at layer 2 is stuck *before* that — and a FORCED shutdown
is unclean, which makes Win98 run **ScanDisk at next boot, where it can sit
waiting for a keypress**. That needs a person at the screen; there is no remote
path.

**What to do instead when a Win9x `REBOOT` returns OK and nothing happens:**
1. **Verify the post-condition** — poll `uptime_seconds` and confirm it RESETS.
   A climbing uptime after `OK` is a blocked shutdown, not a slow one.
2. **Find what is blocking it** rather than overriding it: close the GUI
   helpers first (`retro_chat.exe` is the usual suspect on this fleet, and the
   agent's own autoupdate relaunches it), then retry the graceful reboot.
3. **Treat `EWX_FORCE` as equivalent to pulling the plug** — it buys a reboot
   at the price of an unattended box that may not come back. On a machine you
   cannot walk to, that is a bad trade, and the graceful path failing is a
   reason to diagnose, not to escalate.

The PXE boot-hold was armed and re-armed throughout (`00:a0:24:b9:e9:fb`), so
the box is protected from reimaging whenever it is next power-cycled.


## The Win98 Pentium-1 (.243, N5R5L9): why it never auto-updated (2026-08-30)

The box finally came up as **192.168.1.243, hostname N5R5L9**, and it is NOT the
31 MB machine the docs describe: **127 MB RAM, Pentium family 5 model 2 stepping
12 — a P54C, so NO MMX** — 1220 MB disk with 617 MB free, Windows 98 4.10.2222.

**It was stranded on agent v1.30.0** (published: 1.78.0) and the log says why, on
every boot since:

```
[UPDATE] Cannot access share binary (network not ready or path invalid)
[DOSSTAGE] share not reachable (...) - is it mapped? no files staged
boot:   share not readable - skipping the update this boot
```

`net use` reported **"There are no entries in the list"** — no share mapped, so
auto-update, DOSSTAGE and GAMESYNC had all been silently no-ops for eight
versions. This is CLAUDE.md's *"NETMAP first — do not assume the box has the
share mapped"* in its most expensive form: nothing was broken loudly, the box
just quietly stopped receiving anything.

**The credential is the actual root cause.** `MAPSHARE.BAT` (in the Run key,
with sensible retries) runs:

```
net use E: \\192.168.1.122\files password /SAVEPW:NO /YES
```

which supplies a **password but no username**, so Win9x authenticates as the
console logon account. The NAS wants **`voidsstr`**. The agent's own `NETMAP`
succeeded immediately with `\\192.168.1.122\files Z: voidsstr password`,
because it goes through **mpr.dll / WNetAddConnection2, which takes an explicit
username** — the command-line `net use` on Win9x does not appear to. So the API
path works and the batch path cannot, and the batch is the one that runs at
logon. (Worth confirming on the box; `%USERNAME%` is unset on Win98, so the
batch cannot even log which identity it used.)

**AGENTRUN.BAT is the right design and was never the problem**: it updates the
binary at logon *before* the agent starts, because **Win9x cannot rename or
overwrite a RUNNING exe** — which is also why `RESTART` never helped here and
why auto-update "quietly did nothing for four versions". Its second source is a
hand-staged `C:\RETRO_AGENT\retro_agent_new.exe`, which is the safe way to
push a build to this machine.

**THE AGENT THEN DIED AND I DO NOT KNOW WHY — SAYING SO RATHER THAN GUESSING.**
It exited about a minute into a sequence of `EXEC copy` / `EXEC dir` commands
against the freshly mapped share; 9898 went to *connection refused*, 9897 held
for ~80 s and then went too, while **139 stayed open and ARP stayed reachable**,
so the machine is fine and only the agent process is gone. My first hypothesis
was the documented DOSSTAGE tile-payload kill — **and it was wrong**: the free-RAM
guard and the tiles opt-in landed in **v1.21.1**, older than the 1.30.0 that was
running, and the box had 85 MB free anyway. A phantom cause is worse than none.
The log will say; it is only readable once the agent is back.

**There is no remote path to recover it.** Nothing supervises the agent on
Win9x (the Run key fires at logon only), and the box shares nothing itself —
port 139 accepts TCP but refuses the NetBIOS session, so smbclient/impacket
cannot reach its filesystem either. It needs a physical power cycle, after
which `AGENTRUN.BAT` installs the staged 1.78.0 before starting it.


## FLEETRES.EXE could not run on the box it was written to help (2026-08-30)

`FLEETRES.EXE` carried **78 CMOV instructions**. CMOV is a Pentium **PRO**
instruction; a genuine Pentium (P54C/P55C) raises `STATUS_ILLEGAL_INSTRUCTION`
0xC000001D on the first one. That is an instant hard crash, not a slow frame
rate — and this binary is staged into **32 game trees** and `call`ed by the
**first line of every `Play <Game>.bat`**, so on the Pentium-1 Deskpro the
entire staged library would have failed at launch, every title, with an error
naming our own helper rather than the game.

Nothing on an XP box can show you this. Every other machine in the fleet is
i686 or later and executes CMOV happily, so it stayed invisible until the one
machine it breaks was about to be switched on.

- **`-march=i586` ALONE IS NOT ENOUGH, and that is the trap.** It takes the
  count from 78 to **53**, and someone measuring that improvement would ship a
  binary that still dies on the first `printf`. The remaining 53 live inside
  **mingw's own printf** (`__mingw_pformat`, `__pformat_*`, `__gdtoa`), which
  ships prebuilt for i686. `-D__USE_MINGW_ANSI_STDIO=0` routes printf/snprintf
  to the box's own `msvcrt.dll` and takes it to **2** — and halves the binary,
  59,392 → 30,208 bytes. The two survivors (`_mark_section_writable`,
  `__GetPEImageBase`) are libgcc pseudo-relocator helpers and are dead with no
  runtime pseudo-relocs.
- **The fix was already written down one directory away.** `agent/Makefile` has
  carried the entire recipe — including the note that it "surfaced on a Compaq
  Deskpro 2000 (Pentium 1)" — since the agent was made P5-safe. `FLEETRES.EXE`
  was written later and simply did not inherit it. The flags now live in
  `provisioning/fleetres/build.sh` with a self-check that **fails the build**
  above two CMOVs, rather than in a header comment nobody re-reads.
- Verified on hardware (.240, XP SP3): the P5-safe build's `-cmd` and `-info`
  output is **byte-for-byte identical**, 1,134 bytes of it. All 32 staged trees
  republished.

**The general rule: anything WE build that is staged onto a game tree needs the
agent's P5 flags**, because the fleet now contains a CPU older than the
compiler's default baseline. A sweep found the same defect in a third-party
DLL we ship — DXX-Rebirth's `libmikmod-2.dll`, 544 CMOVs — where a Pentium 1
would fault when music initialises rather than at startup.

## Instruction-set floors: counting is the start of the answer, never the end (2026-08-30)

Swept all 38 staged titles for the instruction sets they actually execute,
prompted by UT99 469e (SSE2 throughout, undeclared, killing three boxes ~30
times). **Almost every alarming number turned out to be a runtime dispatch, and
declaring floors from the raw counts would have refused a large part of the
library on machines that run it perfectly** — the opposite error, and an easier
one to make.

Three discriminators separate a real floor from a fast path:
- **`cpuid` count.** 0, or 1 at startup, means no dispatch. 3–19 sites means
  the engine chooses: GoldSrc's `hl.exe` has 5, id Tech 3's `jamp.exe` 7,
  `quake3.exe` 3, MaxPayne 19.
- **Dispatch symbols.** Unreal Engine 1 exports **`GIsMMX` / `GIsKatmai` /
  `GIs3DNow`** from `Core.dll`, and its software renderer branches on them — so
  `SoftDrv.dll`'s 29,598 MMX references are optional, not required.
- **Address adjacency.** StarCraft's SSE2 double math begins 0x4e bytes after
  the two `cpuid` instructions that select it.

**And the disassembler lies.** `objdump` walks a PE's `.text` linearly, so
padding, tables and packed regions mint instructions that are not there:
`WINQUAKE.EXE` "has" five CMOVs that are really `add BYTE PTR [edi],al`
zero-padding, and `MaxPayne.exe` (SafeDisc, so most of its image is data)
reports 785 including `cmove esp,[ecx]`, which no compiler emits. **A small
count is usually noise — read the lines.** Real MMX looks like coherent
register use inside a loop (`movd mm0,[esi]` … `punpcklwd mm4,mm2` … `pmulhw`).

Exactly **one** new floor survived: **Aliens versus Predator requires MMX** —
1126 MMX-register references in `emms`-bounded blocks, and precisely one
`cpuid` in the whole binary, matching Rebellion's published "Pentium 200 **MMX**"
minimum. Tool: `retro-agent/scripts/gamegate/isascan.py`; method written up in
`scripts/gamegate/SCHEMA.md`.


## The capability gate had a feature level it could never reach: `none` (2026-08-30)

Preparing the Pentium-1 Compaq Deskpro (Win98, ~31 MB) for staged games broke
three things in the gate that eight Windows XP boxes could not possibly have
exposed. All three had the same shape: **the gate answered confidently, and the
answer was wrong in the permissive direction.**

- **`GG_GPU_NONE` was defined from day one and assigned to NOTHING.** Every S3,
  Matrox, Trident, Cirrus and Tseng device id fell through a single vendor-wide
  catch-all row at `GG_GPU_FIXED`, so an **S3 Trio64 — a chip with no 3D
  pipeline at all, for which no Direct3D driver was ever written — claimed a
  fixed-function rasteriser.** The level meaning "this box cannot do 3D" existed
  and was unreachable. The only reason 3D-only titles were not waved straight
  onto such a box is that `min_vram_mb` happened to catch some of them, which is
  luck rather than a gate. Fixed by putting explicit 2D-only id ranges *ahead*
  of each vendor's catch-all (`gg_gpu_level_from_pci` returns the first match).
- **`none` is one level below `fixed`, so it landed in the MARGINAL band and the
  title was copied.** The band exists because a title of that era usually ships
  a lower-detail path for a weaker rasteriser — but there is no lower-detail
  path from "has a rasteriser" to "has none", so this one is binary. Aliens
  versus Predator is the title it protects: its own notes say "Direct3D only,
  there is no software renderer".
- **`gpu_feature_level` was being written in two different senses.** Nine staged
  titles declared `fixed` while their own notes said a software renderer
  shipped. Harmless while every box was `fixed` or better (a gap of zero), and a
  hard `no` the instant a `none` box appeared. The field means *"will not launch
  below this"*, never *"runs better above this"* — so it now comes off any title
  whose tree really contains the software renderer, **with the proving file
  named in the notes**: `sw.dll` (GoldSrc), `System\SoftDrv.dll` (Unreal
  Engine 1), `soft.ren` (LithTech). Hexen II ships both builds and says it
  per-shortcut instead, so a 2D box gets the game and loses only the OpenGL icon.

**Blast radius was measured, not assumed**: re-deciding all 37 titles against
the eight real fleet profiles produced a byte-identical result before and after,
because every one of those boxes is `fixed` or better.

**The wider lesson, and it is not about GPUs:** three staged titles carried
`requires.json` files declaring **no floors at all**, on the explicit reasoning
that there was *"no meaningful floor on this fleet"* — true when written, false
the moment the fleet gained a machine a decade older than the rest.
`HiddenAndDangerous` (2003, 272 MB, Direct3D-only) was being approved for a
Pentium 166 with 31 MB of RAM. **A requirement written as a statement about the
current fleet expires silently when the fleet changes**, and nothing anywhere
flags it; a requirement written as a statement about the TITLE does not. The
replacements are quoted from the games' own files — Turok 2's `ReadMeEnglish.txt`
says "With a 3Dfx Voodoo or equivalent, P200. 3Dfx Voodoo 2 or equivalent,
P166", and Hexen II's own launchers pass `-heapsize 32768`, i.e. the engine asks
for 32 MB of heap on a machine that has 31 MB in total.

**What was NOT a defect, checked first:** the DOSBox-wrapped titles
(Carmageddon 1, Descent 1/2, Redneck Rampage) already gate on the **emulator's**
host cost — 350-400 MHz — not the 1994 game's, and each says so in its notes.
The P1 refuses all four for the right reason.


## Secrets: the vault is a system of record, and `$(az ...)` fails into an empty variable (2026-08-30)

Swept the whole project for keys and credentials and moved the real ones into
Azure Key Vault **`nsc-secrets-kv`** under `fleet-gamekey-*`. Three things worth
not re-learning:

- **`KEY=$(az keyvault secret show ... --query value -o tsv)` is a trap.** When
  `az` is not logged in, the error goes to stderr, the non-zero exit is
  swallowed by the assignment, and `KEY` is **empty** — so an empty product key
  reaches `winnt.sif`, or an empty CD key reaches an `install.reg`, and it
  surfaces hours later on a box at a dialog nobody is watching. Same "the tool
  reported success" shape as everything else here. Use
  `scripts/fleet/keyvault.py get`, which raises instead. It separates **four**
  states — not logged in / no such secret / access denied / unreachable — because
  each has a different fix.
- **Key Vault's `--content-type` is capped at 255 chars** and rejects a longer
  one with `Property  has invalid value`, naming *no* property. Cost one failed
  `az keyvault secret set` before it was obvious.
- **The vault is the SYSTEM OF RECORD, never a runtime dependency.** A staged
  `install.reg` keeps the literal key: a Windows `.reg` has no indirection, and
  a retro box must never need the WAN to start a game. The right shape is
  `make-xp-source.sh`, which pulls the key **on the Linux host at build time**.
- **Three categories of key-shaped value, not two.** Per-copy secret (vault it),
  deliberately-public fleet convention (document why — `retro-agent-secret`,
  `password`, `retroadmin`), and **per-installation machine-local state**
  (`HKLM\SOFTWARE\Westwood\<game>\Serial` on RA2/Yuri/Tiberian Sun) which must
  be *different* per box and would break LAN play if centralised.

Git history was swept for key-shaped literals and is **clean**;
`tests/python/test_no_committed_secrets.py` (in `retro-agent`) now keeps it that
way, including a catch-all that greps the tree for the live vault values.

---

## Publish the `.ver` sidecar LAST, and the dev host has TWO mounts of the share (2026-08-30)

Two publish-path facts, both of which cost time today and neither of which is
guessable from the docs as they stood.

**1. `.ver` goes last — this is an ordering invariant, not a preference.**
Auto-update compares the agent's compiled `AGENT_VERSION` against the share's
`retro_agent.exe.ver` and pulls on **inequality**. So publish
*versioned archive → latest pointer → `.ver` sidecar*: while the sidecar still
names the OLD version, every box compares equal and correctly declines to pull,
and there is no instant at which a box can fetch a binary whose version
disagrees with the sidecar. Writing `.ver` first opens exactly that window, and
because the comparison is inequality rather than "remote is newer", a box that
pulls in that window can end up on a binary nobody intended.

**2. "The share is read-only from the dev host" is HALF TRUE, and the false half
is the expensive one.** There are two mounts of the same SMB share:

| path | how | access |
|---|---|---|
| `/mnt/retro-share` | CIFS from `/etc/fstab` with an explicit `ro` flag | read-only; `cp` fails with *Read-only file system* |
| `/run/user/1000/gvfs/smb-share:server=192.168.1.122,share=files,user=voidsstr` | gvfs, the desktop "mapped network drive" | **read-write**, verified write → read back → delete |

So a host-side `cp` does work — via gvfs, not `/mnt`. The gvfs mount is
**per-login-session** and vanishes in a headless or freshly-rebooted context, so
the publish-through-a-fleet-box route stays the reliable fallback rather than
being obsolete. `/etc/cifs-retro-share.creds` is root-only and sudo needs an
interactive password here, so `smbclient -A` is not a route at all.

**And when using the fleet-box route, `NETMAP` first.** `.171` answered
`net use` with "There are no entries in the list" and had no `Z:` at all; the
docs imply the mapping is already there. The `Z:` drive is a convention, not a
guarantee.

**Verify the post-condition from the host, not from "1 file(s) copied".**
`md5sum` the local build against both published copies, `cat` the `.ver`, and
`strings <published exe> | grep -x <version>` so the binary itself confirms the
version you believe you shipped.

---

## The machines now write their own documentation (2026-08-30)

The hand-maintained "Known Machines" table was wrong about most of the fleet,
and **twice a box's graphics card was swapped without the docs noticing** —
`.124`'s Voodoo 3 came out on 2026-08-11 and the stale claim survived for
weeks, and `.133`'s Voodoo5 6000 is physically gone while three documents still
named the box by it. A *measured* replacement table written the same morning
was already drifting by the afternoon.

**Agent 1.74.0 makes every box publish its own hardware record on every
startup** — `agent/src/hwpublish.c` writes its HWPROFILE JSON to
`\\192.168.1.122\files\Utility\Retro Automation\fleet-inventory\<host>.json`,
and `scripts/fleet/inventory.py` renders those into `docs/fleet-inventory.md`.
`HWPUBLISH` does it on demand and replies with the path and byte count, so a
publish is verified rather than inferred from a log line.

Findings worth keeping from building it:

- **Generating a document and keeping the hand-written one solves nothing** — it
  creates a second thing to go stale. The generated file had to become the
  single source of truth for every measured field, with CLAUDE.md reduced to
  the prose a probe cannot discover. Half the work was deletion.
- **`CopyFile` PROPAGATES THE SOURCE FILE'S TIMESTAMP, and that silently broke
  the staleness test.** The publisher first wrote a local temp file and
  `CopyFileA`'d it to the share, so every record arrived stamped with the RETRO
  BOX's clock — which is precisely the clock the host-side renderer judges age
  by mtime in order *not* to trust. Measured on `.124` (clock two hours fast),
  two files written to the same share directory seconds apart:
  `echo >` gave mtime **12:55:58** (the file server) and `copy` gave
  **14:56:31** (the box). The tell was that seven of eight records had an mtime
  byte-identical to their own `reported_at`. Fixed in agent **1.77.1** by
  writing straight to the share in one `CreateFile`+`WriteFile`, so the server
  stamps it. Nothing looked wrong: every record was present, correct and
  recent, and it would only ever have surfaced as one box being called stale
  forever while publishing on every boot.
  **It generalises to ANY "copy through a box" route**, not just this
  publisher: the gamegate agent confirmed its verdict files took the same
  offset by going UPLOAD-to-box-temp then `EXEC copy /Y` to `Z:`, landing on
  the share reading 13:18 for files the host wrote at 11:18 - the same two
  hours `.124` is fast. Harmless there only because nothing reads those
  mtimes, which they checked rather than assumed. **The cheap fix when a host
  is in the loop is `UPLOAD` straight to the share path** (`UPLOAD Z:\...`):
  the agent's own file write is already CreateFile+WriteFile, so the server
  stamps it and no agent change is needed. That does NOT apply to the
  inventory publisher, which writes on the box, at startup, with no host in
  the loop - there the direct CreateFile is the fix.
- **Write to the FINAL name, not a temp name renamed into place.** A reader
  catching a partial file renders as `unreadable` — honest, and self-healing on
  the next publish. Delete-then-rename would briefly show no file at all and
  render as `never seen`, i.e. "this box has never reported". Of the two
  possible lies, pick the less misleading one.
- **Two clocks, and only one of them is trustworthy.** Staleness must be judged
  by when the record landed on the dev host, never by the timestamp inside it:
  a retro box's RTC is frequently years out, and a record published thirty
  seconds ago would otherwise read "last seen 2003". Both are shown and the
  disagreement is reported as clock skew.
- **"never seen" needs a roster to be sayable at all.** Without one, a box that
  has never published is indistinguishable from a box that does not exist, and
  the document silently shrinks by one instead of saying one is missing.
- **A VOODOO 2 IS INVISIBLE TO EVERY DISPLAY-CLASS SCAN** (its INF is
  `Class=MEDIA`) and a Voodoo behind a 2D card is invisible to
  `EnumDisplayDevices`' active-adapter answer. `hwextra.c` therefore reports
  `accelerators[]` straight from `Enum\PCI` on the **vendor** id `121A` — the
  one source a driver class cannot fool, and the same read that proved `.133`'s
  V5 6000 physically absent rather than merely undriven. Instances are counted,
  not device keys: two identical cards share one key.
- **A MAC formatted at offset `k*3` truncates to `"00"`.** The first octet is
  two characters and every later one is three, so the offset is `k*3-1`; at
  `k*3` the NUL from the previous octet lands in the gap. Short, plausible,
  and unflagged by any reader — found and fixed before shipping, and now
  asserted against the buggy form in `tests/native/test_hwpublish.c`.
- **The dev host has TWO mounts of the same share and they differ.** The fstab
  CIFS mount at `/mnt/retro-share` is explicitly `ro`; the gvfs mount under
  `/run/user/1000/gvfs/smb-share:server=192.168.1.122,share=files,user=voidsstr`
  is **read-write**. "The share is read-only from the host" was asserted and
  believed during this work and is only half true — worth knowing before
  designing around it. The gvfs mount is per-login-session, though: it can be
  absent headless and was seen to disappear and return, so nothing may *depend*
  on it. The generated document therefore lives in the repo, where it is always
  present, and is only additionally copied to the share when that mount is
  there.
- **A NEAR MISS WORTH MORE THAN THE BUGS: the gate's cache key is a FILENAME.**
  The gamegate host publishes each box's verdicts to
  `<library>\_gamegate\<profile_hash>.txt` — `gg_profile_hash()` names the
  file. Refactoring `hwprofile.c` for the inventory (splitting the handler,
  adding `reported_at`, appending three arrays) could have moved that hash and
  made **all eight boxes lose their verdict file simultaneously** — and nothing
  would have errored: every box still deploys games, and only the LLM
  adjudications in the marginal band, the ones a Pentium III cannot derive,
  quietly fall back to the rule the model was called in to overrule. The change
  was hash-neutral, but it was *reasoned* to be rather than checked, and the
  check that established it was another agent's, after the push.
  **`tests/native/test_profile_hash_pin.c` closes it**: the eight hashes the
  fleet's own agents published on 2026-08-30, pinned as literals.
  `test_gamegate.c` asserts only the RELATIVE properties (same box stable,
  different boxes differ) — **demonstrated**, by folding `free_mb` into the hash
  in a scratch copy: the existing 15-test suite stayed **fully green** while the
  pin failed on all eight and named the consequence. A uniform drift is exactly
  the shape that passes relative tests.
- **A graphics card reported as "A".** `.246`'s display class key stores
  `DriverDesc` as a **REG_BINARY holding UTF-16LE**, not a REG_SZ.
  `RegQueryValueExA` converts REG_SZ for you and hands REG_BINARY back RAW, so
  an ANSI reader's C string ends at the first NUL — after one character. Short,
  printable, plausible, flagged by nothing. Fixed in agent **1.74.1**
  (`hwpub_utf16le_narrow()`), in BOTH readers — `hwextra.c`'s and
  `hwprofile.c`'s `reg_str()`. Anything neither string nor UTF-16 now yields
  nothing rather than a byte soup that reads as a short name.
- **Every field in the document is a SNAPSHOT and must be labelled as one.**
  The fleet moved through 1.74 → 1.77 while this was being built, and each
  restart made the boxes republish themselves unprompted (the mechanism works),
  but a committed render still carried the version true at generation time. A
  reader has to be able to tell "what `.143` SAID at 12:47" from "what `.143`
  IS" — so the agent version sits beside the measurement time in the summary
  and every machine's section leads with "As this box reported itself at HH:MM".
- **The first generated inventory corrected the hand-written one immediately**,
  on facts nobody would have re-checked: `.145`/`.246` have **3316/3317 MB**,
  not the "2047 MB" that was `GlobalMemoryStatus` saturating and being copied
  into docs as a measurement; `.171` has **TWO** Voodoo 2s sharing one
  `Enum\PCI` device key with two instance subkeys (count keys and you see one);
  `.240` has 10 GB free, not 17.
- **The box publishing its own record is still right**, but for the durable
  reasons rather than the write-permission one: a box knows its own hardware, a
  host-side collector on an on-demand fleet would mostly collect nothing, one
  file per host means eight agents never contend, and it works while the host
  is asleep.

---

## The favourites agent, proven in the games' own browsers (2026-08-30)

Four engines, two boxes, screenshots of each — the standard the user set for
"multiplayer works". `retro-gameindex` writes each title's own favourites file
and every one of them was **read back by the game**, not merely written:

| box | title | where | what was on screen |
|---|---|---|---|
| .133 | CS 1.6 | Favorites **and** Lan tabs | both fleet servers, 0/16, 13-24 ms |
| .143 | CS 1.6 | Favorites **and** Lan tabs | both fleet servers, 0/16, 21-30 ms |
| .133 | Quake III | Local **and** Favorites | `NSC RETRO FLEET AREN q3dm7 4/16`, 16 of 16 favourites |
| .143 | UT99 | Favorites **and** LAN Servers | `NSC Retro Fleet Arena (UT99)` among 17, ping 12 on LAN |
| .143 | Quake II | JOIN SERVER address book | `NSC Retro Fleet Arena (Q2) q2dm1 0/12` in row 1, 7x `<no server>` |

**Quake III's `4/16` is four BOTS** (`bot_minplayers 4`), not four people. The
server list gives you no way to tell; only the host-side probe does.

Shapes now pinned by `tests/python/test_gameindex_favorites.py` because each is
invisible when wrong: **Q2's address book is `adr0..adr8` and Q3's is
`server1..server16`** — one engine generation apart, off by one, and a
mis-numbered writer still logs "wrote 1 servers" while the game shows an empty
first row.

## UT2004's favourite is present and correct and still pings N/A (2026-08-30)

On **.143** the Server Browser's Favorites tab lists `NSC Retro Fleet Arena`
from the line the agent wrote into `UT2004.ini` —

    Favorites=(ServerID=0,IP="192.168.1.132",Port=7777,QueryPort=7787,
               ServerName="NSC Retro Fleet Arena")

— and reports `Query Complete! Received: 1 Servers`. So the client parsed the
entry and accepted it. But **Ping reads `N/A` and Map and Players stay blank**,
before and after a REFRESH.

That is not a favourites fault: the name on screen is the one we wrote, so the
file reached the client and was read. It is the client's **query** to
`192.168.1.132:7787` that does not resolve — while the host-side probe
(`scripts/game-servers/gameservers.py`, which uses that same port 7787) gets an
answer in 49 ms with map `Rankin`. Server up, favourite correct, client sees
nothing. Whoever owns the UT2004 server config should look at what it answers
to a client query as opposed to our probe; client here is retail **3369** and
the browser's own News tab is advertising the OldUnreal **3374** patch.

Screenshot: /tmp/retro-screenshots/fav/143-ut2k4-ref.png

## "Unchanged" must mean the BOX is unchanged, not that our intent is (2026-08-30)

`push_favorites` skipped a title when the DB's `applied_hash` matched the hash
of what it had just rendered — which compares our own intent against itself.
Anything that rewrites the file behind us is then invisible: GAMESYNC re-copied
the staged `UnrealTournament.ini` over ours on **.171** and took the favourites
back to the three the library ships. The next pass rendered the same output
from the same staged base, matched its own recorded hash, logged `unchanged`,
and would have done so forever. *Reverted* and *never written* look identical
from the DB's side — the house failure mode exactly.

`read_existing` already hands the pass the current bytes, so comparing against
those is free. **Verified on hardware, not just in the suite:** the CS 1.6
`serverbrowser.vdf` on **.143** was hand-reverted to an empty `favorites` block
and the next pass logged `wrote 2 servers` for that path and `unchanged` for
the untouched one, and the file on the box was then re-read and confirmed to
carry both servers again.

## A relative-mouse menu is not automatable, and WINDOWED is the escape hatch (2026-08-30)

Known for id Tech 3; it is **also true of UT99's UWindow**. In exclusive
fullscreen UT99 takes the mouse through DirectInput, so `UICLICK`'s absolute
`SetCursorPos` moves nothing: a click at (600,400) moved the in-game cursor
from (0,8) to (56,26). The UWindow menu bar also **ignores the keyboard
entirely** — ESC opens it, and after that arrows and ENTER do nothing at all,
so the usual "fall back to the keyboard" answer does not exist here.

Running the same build **windowed** fixed it completely: absolute clicks landed
on the menu bar, the dropdown, the browser's tab strip. Two habits that made it
work:

- **Click twice.** In UWindow the first click after a cursor jump only arms the
  control (it registers as hover); the second activates. Every tab and menu
  item needed the pair.
- **Screenshot between every click.** The agent auto-updated four times during
  the session (1.70.0 -> 1.72.1) and each restart raised its console window and
  stole focus, silently eating the next click.

## UT99 469e will not start on .143 or .133 — and the 436 tree does (2026-08-30)

`C:\Games\UnrealTournament` is the staged OldUnreal **469e** tree (Engine.dll
carries the `OldUnreal`/`469` markers, and every DLL matches the library
byte-for-byte, so this is not a half-applied GAMESYNC). It **exits at startup
before writing a single line of its own log**:

- **.143** (Athlon 1000, no SSE): `0xC000001E`
- **.133** (dual PIII 701, SSE1 only): `0xC000001D` STATUS_ILLEGAL_INSTRUCTION

~30 attempts across both boxes, `start ""` and direct, fullscreen and windowed,
with and without `Running.ini`. It succeeded **exactly once** on .143 and ran
happily for five minutes, which is the only reason this is filed as "crashes at
startup" rather than "cannot run".

`C:\Games\UnrealTournament436` on .143 starts every time, and that is where the
browser proof above came from. **That client is 436 and our server is 469** —
the browser's own Version column says so — so per the standing rule these two
boxes currently have no client that can actually join the fleet's UT99 server.
The favourites reach them; the game cannot use them.

**Diagnostic worth reusing:** `EXECW <n> cmd /v:on /c cd /d "<dir>" && game.exe
& echo RC=!ERRORLEVEL!`. Plain `%ERRORLEVEL%` expands at parse time and always
reports the outer shell's 0 — which is exactly the "the tool said success"
failure this repo keeps meeting. `/v:on` plus `!ERRORLEVEL!` is what turns a
silent crash into an NT status code.

## NEVER `taskkill /f /im cmd.exe` through the agent (2026-08-30)

The agent runs every `EXEC` through `cmd.exe`, so that command kills its own
host shell mid-command and resets the connection. Harmless here, but it looks
exactly like an agent crash, and the reflex to "clean up stray cmd windows" is
a common one.

---

## `r_mode -1` is NOT universal across the id Tech 3 family (2026-08-30)

`r_mode -1` plus `r_customwidth` / `r_customheight` is *the* id Tech 3 idiom for
an arbitrary resolution, and applying it as a rule is wrong. Probed on **.145**
(1920x1080 panel) with one identical `fleetres.cfg` — `seta r_mode "-1"`,
`r_customwidth 1920`, `r_customheight 1080`, `r_fullscreen 1` — launched into
each binary in turn and read back from `WINLIST`:

| binary | window rect | verdict |
|---|---|---|
| `quake3.exe` (retail 1.32c) | **1920x1080** | branch present |
| `jasp.exe` (Jedi Academy SP) | **1920x1080** | branch present |
| `jamp.exe` (Jedi Academy MP) | **1920x1080** | branch present |
| `sof2mp.exe` | **640x480** | **no `-1` branch** |

**Every one of these binaries contains the string `r_customwidth`**, so the
symbol table is not evidence either. SoF2's fork registers the cvar and never
implements the branch; it does not error, it renders at the engine default.
Silent, and indistinguishable from "the config did not apply".

The replacement is a plain mode index — and it must come from the **id Tech 3**
table, not id Tech 2's. They diverge exactly where it hurts:

| index | id Tech 2 | id Tech 3 |
|---|---|---|
| 7 | 1152x864 (4:3) | 1152x864 (4:3) |
| **8** | **1280x960 (4:3)** | **1280x1024 (5:4)** |
| 9 | 1600x1200 | 1600x1200 |

So handing `FR_Q2MODE` to a Quake III-family engine asks a 16:9 panel for a
5:4 image — the squashed picture this whole mechanism exists to remove.
`FLEETRES` now emits a separate **`FR_Q3MODE`**, which skips index 8 (5:4) and
index 11 (856x480). On the four 1080p boxes it answers **7 = 1152x864**, the
largest correctly-proportioned mode SoF2 can reach; **SoF2 cannot do 1080p at
all**, and that is a real engine limit rather than a configuration failure.


## Two engines in one family give two different answers — measure each (2026-08-30)

`GLQUAKE.EXE` and Hexen II's `glh2.exe` are the same lineage, look alike, and
were treated alike. On **.145** (GeForce 8400GS, 1920x1080 panel), from the
same desktop mode, minutes apart:

| | 1920x1080 | 1600x1200 | 1280x960 |
|---|---|---|---|
| `GLQUAKE.EXE` | `Quake Error: "Specified video mode not available"` | same error | **fullscreen, renders** |
| `glh2.exe` | **fullscreen, renders** (window class `HexenII`, 0,0–1920x1080) | — | — |

So GLQuake's cap is real and its ceiling is **1280x960**, not the 1024x768 that
had been guessed; and Hexen II has no cap at all. Inheriting one engine's
limits from a relative cost every 1080p box a worse picture in one direction
and would have shipped a broken launcher in the other.

Corollary, with Tiberian Sun below: **a resolution cap is a claim about
hardware and must arrive with the measurement that produced it.** The library
now has exactly one cap (Quake 1) and a test that fails if a second appears.

## The render device is per-box for the same reason the resolution is (2026-08-30)

`Games-Library/UnrealGold/System/` and `Games-Library/Carmageddon2/` each ship
a game-local nGlide `glide2x.dll` (1,310,720 B). **Game-local wins at load
time**, so on the only two boxes that still have Glide silicon that wrapper
shadows the real `system32\glide2x.dll` and the game gets neither the card nor
a working wrapper — `grSstOpen` fails and UE1 falls back to the software
rasterizer at 100% CPU. On **.171** that presented for a whole session as
"UnrealGold crashes". It never crashed.

Deleting the wrapper is the wrong fix: it is the only Glide path the other six
boxes have. `FLEETRES.EXE` now reports `FR_GLIDE` by walking
`HKLM\SYSTEM\CurrentControlSet\Enum\PCI` for `VEN_121A` **case-insensitively**
— a Voodoo 2's INF is `Class=MEDIA`, so `EnumDisplayDevices` and `VIDEODIAG`
both report it absent and the PCI enum is the only place it appears. Measured:
`.171 = VEN_121A&DEV_0002`, `.143 = VEN_121A&DEV_0009&SUBSYS_0002121A`, `.145`
none. The launcher moves the wrapper aside when it is 1 and **back** when it
is 0; a one-way rename would strand it the moment a card came out.

**Silicon present and "render through it" are different questions.** `.143`
has a Voodoo5 5500 fitted but its monitor is on a GeForce 6800, so Glide would
draw to a port nobody is looking at. Rendering on the 3dfx card is an explicit
per-box opt-in, `HKLM\Software\RetroAgent\GlideRender` (REG_DWORD 1), set on
`.171` alone.


**VERIFIED END TO END ON .171 (2026-08-30).** With `FR_GLIDE=1` and
`GlideRender=1`, `Play Unreal Gold.bat` moved the wrapper aside (only
`glide2x.dll.nglide` left in `System\`), wrote `GameRenderDevice=`,
`WindowedRenderDevice=` and `RenderDevice=GlideDrv.GlideRenderDevice` plus
`FullscreenViewportX/Y=800/600`, and `System\Unreal.log` then reads:

```
Log:  Bound to GlideDrv.dll
Init: Found Glide: 2.56.00.0459
Init: Glide info: Type=0, fbRam=4 fbiRev=260 nTexelfx=2 Sli=0
Init: grSstOpen Res=0 Ref=8 Buffers=3
Init: Glide tmu 0: tmuRev=4 tmuRam=4 Space=4194296
Init: Glide tmu 1: tmuRev=4 tmuRam=4 Space=4194296
```

That is the **real 3dfx Glide 2.56**, not nGlide, and `fbRam=4 nTexelfx=2` is
the 12 MB Voodoo 2 (4 MB framebuffer + 2x4 MB TMU). **`grSstOpen` SUCCEEDS**
where through the wrapper it had failed `(2, 3)` every time. The `Critical
Error: Assertion failed: RenDev ... EndFullscreen <- WM_KILLFOCUS` that follows
is UE1's well-known focus-loss assert, provoked by the agent's own commands
stealing focus AFTER a successful init - not a Glide fault.

**A Glide fullscreen surface on a pass-through card cannot be screenshotted.**
The Voodoo 2 renders to its own framebuffer and feeds the monitor through the
pass-through cable, so `SCREENSHOT` will never show it whatever happens. The
engine's own log is the evidence, and it is better evidence than a frame.


## `%%` outside a FOR loop is a silent no-op that reads correctly (2026-08-30)

The first cut of that render-device block emitted `if "%%FR_GLIDE%%"=="1" (`.
In a batch file `%%` is an escape **only inside a for loop**; anywhere else
cmd.exe reduces it to the literal text `%FR_GLIDE%`, which is never equal to
`"1"`, so the entire block does nothing and looks perfectly right in review.
Same shape as every other defect this fleet has paid for: the tool reported
success.

The check that catches it has to be precise or it is worse than nothing — a
FOR variable is one character and is never closed with a second `%%`, while an
environment variable is `%%NAME%%`. Matching only the latter (and skipping any
line with a `for`) is the difference between one true hit and **fifteen false
ones across the library's mount launchers**.


## A game's own mode list is NOT evidence of the engine's ceiling (Tiberian Sun, 2026-08-30)

Tiberian Sun's **Options -> Display -> Resolution Modes offers exactly three
entries: 640x400, 640x480, 800x600.** Read as a capability statement that says
"this engine cannot do more than 800x600", and it is wrong: the same build, on
the same fleet, **renders at a full 1920x1080** on .123 (screenshot
`/tmp/retro-screenshots/ts-123-06-ingame.png` — full-resolution sidebar,
proportionally small against a large map viewport).

The CnCNet patch replaces the game's hardcoded 640/480 constants with reads of
`[Video] ScreenWidth` / `ScreenHeight` from `SUN.INI`, **bypassing the
enumerated mode list entirely**. The menu still lists what the unpatched code
knew about. So the two facts are not in conflict, and the menu is simply not
the authority.

Generalised, because this will be re-derived wrongly by whoever next audits a
resolution: **a menu, a mode list, or a settings dropdown is UI, not the
engine's capability.** Ask the thing that actually sets the mode — the ini the
patch reads, the mode table in the binary's own strings, or an empirical launch
— before concluding a title is capped. The reverse trap exists too and was hit
the same day: **Soldier of Fortune II registers `r_customwidth`,
`r_customheight` and `r_customaspect` as cvars, so `r_mode -1` looks supported,
and it is not** — the renderer has no mode -1 branch, so it falls back to
640x480 while `fleetres.cfg` correctly said 1920. Measured twice. A cvar
existing is not a feature existing.

Corollary for TS specifically: its FLEETRES `-cap 1024 768` is a ceiling the
engine does not have. Only two launchers in the library pass a cap — `Quake1`
and `TiberianSun`.

---

## A documented engine idiom can be ABSENT in a specific fork, and fail silently (SoF2, 2026-08-30)

**`r_mode -1` + `r_customwidth`/`r_customheight` is THE documented way to ask an
id Tech 3 engine for an arbitrary resolution. Soldier of Fortune II does not
implement it.** The cvars are all registered — `r_customwidth`,
`r_customheight`, `r_customaspect` and `r_customPixelAspect` are right there in
`sof2mp.exe`'s string table — so the idiom looks supported by every test short
of running it. The renderer simply has no mode -1 branch, so mode -1 is invalid
and it **falls back to 640x480 while the config correctly says 1920**. No error,
no warning, nothing in any log. The fleet launcher had been asking for -1 and
getting 640x480 on a 1920x1080 panel.

What makes the diagnosis credible is the A/B through the *identical* launcher
path on .123, changing only the mode value:

    r_mode -1 + r_customwidth 1920 / r_customheight 1080  -> 640x480   (fallback)
    r_mode 7                                              -> 1152x864  (works)
    r_mode 8                                              -> 1280x1024 (works)

The mode-table path works perfectly; only the -1 branch is missing. That
isolates it to the engine rather than to the config, the launcher, the latch
ordering, or the panel.

**The general lesson: a cvar existing is not a feature existing, and "this is
how the engine family does it" is not evidence about a particular build.** A
fork can register a variable and never wire it up. Verify an engine idiom on
the actual binary before staging a whole fleet on it — especially when the
failure mode is a silent fallback rather than an error, which is the normal
shape for renderer init.

**Does SoF2 reach 1920x1080 at all? NO — and that is an engine limit, not a
staging gap.** Its mode table, from its own strings, is 0-11: 320x240, 400x300,
512x384, 640x480, 800x600, 960x720, 1024x768, 1152x864, **1280x1024**,
1600x1200, 2048x1536, and 856x480 (the only widescreen entry). There is no
1920x1080. Measured on .123's 1920x1080 DELL P2312H, with the desktop set to
1920x1080 first each time:

    r_mode 8  (1280x1024)  -> 1280x1024      the largest that WORKS
    r_mode 9  (1600x1200)  -> 640x480x16     refused, 1200 > 1080
    r_mode 10 (2048x1536)  -> 640x480x16     refused
    r_mode 11 (856x480)    -> 640x480x16     refused

So **mode 8 is genuinely the ceiling on a 1080p panel**, and `FR_Q2MODE`
(which resolves to 8 there) is already picking the largest usable mode — no
change needed. Note the fallback drops to **16-bit** as well as 640x480, which
is a useful tell that the mode was refused rather than chosen.

Soldier of Fortune 1 is the same answer from the other engine: `SoF.exe`'s table
runs mode 3 = 640x480 up to mode 9 = 1600x1200, all 4:3, no 1080p entry, so
`gl_mode 8` = 1280x960 is its 1080p-panel maximum. **For both SoF titles,
"1920x1080" is correctly reported as NOT APPLICABLE rather than as a defect.**

---

## SoF2 multiplayer reads base/MP, so the fleet config never applied to it (2026-08-30)

`sof2mp.exe`'s game directory is **`base/MP`, not `base`**. The fleet's staged
`base\autoexec.cfg` — PunkBuster off, the screenshot binds, fullscreen, and the
`exec fleetres.cfg` that carries the per-box resolution — **had never applied to
multiplayer at all.** Every one of those settings was silently inert, and the
game started and played perfectly, which is exactly why it survived.

The proof was a single controlled swap, same file, same launch path, on .123:

    autoexec.cfg with `seta r_mode 8` in base\      -> no effect, stayed 640x480
    the SAME file in base\MP\                       -> came up 1280x1024

The engine also writes its own config to `base\MP\sof2mp.cfg`, which
independently confirms the live game directory. The clue was there all along and
nobody carried it across: the binary reads its CD key with
`CL_ReadCDKey("base/mp")` + `"%s/sof2key"`, which is why `base/mp/sof2key` was
already staged correctly while the config beside it was not.

Two useful details:
* `exec fleetres.cfg` **does** resolve from `base\` when called from
  `base\MP\autoexec.cfg` — fs_basegame stays in the search path (verified:
  `r_mode 7` written into `base\fleetres.cfg` came up 1152x864 with only
  `exec fleetres.cfg` in the MP file). So the launcher does not need to change
  where it writes that file.
* `base\MP\autoexec.cfg` **shadows** `base\autoexec.cfg` for MP (fs_game is
  searched before fs_basegame), so the MP copy must carry everything MP needs on
  its own. Single player (`SoF2.exe`) still reads `base\autoexec.cfg`. **Two
  binaries, two game directories — edit both.**

SoF2's real resolution ceiling, from its own mode table in the binary: modes
0-11, topping at 9 = 1600x1200 and 10 = 2048x1536, with **no 1920x1080 entry**
and the only widescreen mode 11 = 856x480. So **mode 8 (1280x1024) is the
largest that fits a 1080p panel**, and 1920x1080 is genuinely not attainable —
an engine limit, not a staging gap. Soldier of Fortune 1 is the same story from
the other engine: its table (from `SoF.exe`'s strings) runs 640x480 to
1600x1200, all 4:3, so `gl_mode 8` = 1280x960 is its 1080p-panel maximum.

---

## An unreferenced binary can be Vista-only and nothing will ever say so (2026-08-30)

`UnrealTournament\System\magick.exe` was a **39 MB ImageMagick 7 binary** left
in the staged tree by whoever generated the title's icons. No launcher, no
`.ini`, no repo script named it (checked case-insensitively), and it was **PE
`MajorSubsystemVersion` 6.0** — Vista and later, which **XP's loader refuses
before a single instruction runs**, with no dialog and nothing in any log.

So it was 39 MB of unloadable dead weight shipped to every box, and the only
reason it was ever harmless is that nothing tried to start it. Had a launcher
named it, the symptom would have been "the game does nothing when you
double-click it" — the maximally silent failure, because `start ""` throws the
exit code away too.

Now caught by a `pe-subsystem` check in
`retro-agent/scripts/validate-staged-library.py` (hand-rolled PE parse, no
dependencies, verified byte-for-byte against `objdump -p`). It was the **only**
such binary in 731 across the whole 40 GB library.

Removed from the library, plus a `del` in `Play Unreal Tournament.bat` — because
**GAMESYNC never deletes**, so a file the library stops shipping stays on every
box forever unless a launcher removes it.

---

## A WM_COMMAND TOGGLE fired blindly reports success and does the opposite (desktop icons, 2026-08-30)

The fleet was moved to Windows' own **Auto Arrange** for desktop icons (agent
v1.73.0), reversing the custom "icon bay" placement. Three findings from doing
it, in descending order of how much they would have cost:

**1. The shell's toggle silently fails, on a quarter of the fleet.**
`FCIDM_SHVIEW_AUTOARRANGE` is a WM_COMMAND **toggle**, not a set. The obvious
implementation — post it, log "auto-arrange enabled" — was measured **doing
nothing at all on both `.171` and `.143`**: the post returns, the style bit
stays clear, and the log line claims success. That is this project's recurring
"reported success and was believed" shape, and it is invisible to a unit test
because the message is a cross-process side effect. The fix is to read
`LVS_AUTOARRANGE` back after posting and fall back to
`SetWindowLongA(lv, GWL_STYLE, style | LVS_AUTOARRANGE)` — which is a SET, so
unlike the toggle it cannot flip the setting the wrong way. **The fallback is
load-bearing, not belt-and-braces.**

Corollary, and the general form worth remembering: **a toggle may only be fired
when you have first read the state and know it moves the bit the way you want.**
The previous generation of this same code learned this in the opposite
direction — it fired the toggle blindly to turn auto-arrange OFF and thereby
turned it ON on every box that already had it off, leaving icons in rows across
the top of the screen.

**2. The persisted view state is NOT uniform across the fleet, so read-modify-write.**
Auto Arrange persists in `HKCU\Software\Microsoft\Windows\Shell\Bags\1\Desktop`
→ `FFlags`, a FOLDERFLAGS word: **bit 0 = `FWF_AUTOARRANGE`**, bit 2 =
`FWF_SNAPTOGRID` ("align to grid"). Measured before the change: **`.143` = 0x220,
`.171` = 0x224** — the same fleet, the same image, different words, because
align-to-grid differed. Stamping a constant `0x221` would have been correct on
`.143` by luck and would have silently cleared align-to-grid on `.171`. Only bit
0 may move. (`.246` on Win7 had no `Desktop` subkey under `Bags\1` at all, so
the write has to create the key.)

**3a. A REBOOT proves the registry is only a backstop.** Measured on .133 across
a real power cycle: `FFlags` came back `0x221` with bit 0 intact, and the live
listview style was **still OFF** — XP's shell did not honour the persisted bag —
so the agent set it again at startup. So of the two mechanisms, **the
every-agent-startup re-apply is the load-bearing one** and the registry write is
the backstop, not the other way round. Anyone who "simplifies" this by dropping
the startup pass and keeping only the registry write will ship a fleet that
comes back from every reboot with auto-arrange off.

**3. Persistence survived an Explorer restart even though the toggle had failed.**
The worry was that Explorer keeps its own in-memory `FOLDERSETTINGS` and
rewrites the bag from it at logoff — which would clobber a registry write made
behind its back, exactly the case when the WM_COMMAND never took. Tested by
killing and restarting `explorer.exe` on `.171`: `FFlags` stayed `0x225` and the
live style kept the bit. Not assumed — measured.

**A GATE THAT DECIDES SILENTLY IS A GATE THAT CANNOT BE TRUSTED (v1.75.0).**
The same change stopped rebuilding the icon layout at the end of every GAMESYNC
and only does it when the desktop actually changed - a file really written, or
a .lnk created/removed. But `gs_desk_changed()` decided that in silence, and if
it is ever wrong in the "always true" direction the every-boot rebuild returns
with nothing saying so. The realistic cause is ONE file that re-copies on every
pass: a destination whose mtime never stamps (SetFileTime failing on an oddly
attributed file, or coarser destination time granularity) fails the size+mtime
resume test forever. From outside, that is indistinguishable from a box that
genuinely had work to do. So the counts now appear in the `done:` line and as
`files_written`/`shortcuts_changed` in GAMESYNC STATUS. **A steady-state box
must report `0 file(s) written`; the same small non-zero count on consecutive
no-change syncs is the defect announcing itself.** General form: when you add a
condition that suppresses work, report what the condition saw - otherwise
"it never fires" and "it fires every time" look identical.

**What this cost the icon bay:** with Auto Arrange on the shell packs icons into
its own grid from the top-left and **ignores `LVM_SETITEMPOSITION` outright**, so
the wallpaper's drawn bay cells are dead. The two mechanisms are mutually
exclusive and cannot both run — that is the "two arrangers fighting over one
desktop" bug this repo has already been through twice. Exactly one runs, chosen
by `HKLM\Software\RetroAgent\IconAutoArrange` (absent/1 = auto, 0 = bay).
`scripts/retro-wallpaper/arrange_icons.exe` must never be staged again: it
clears `LVS_AUTOARRANGE` by design, so a single run turns the fleet default off.

**Siting matters as much as the code.** The apply call had to go **above**
`retrowall_apply_startup()`'s two early returns. Both of those returns are the
NORMAL path on a fleet box (a fleet wallpaper was applied; no rotation staged),
so a call placed after them runs on almost no machine, logs nothing, and looks
installed. The theme and screensaver were already caught by that same trap once.

Tests: `retro-agent/tests/native/test_icon_autoarrange.c`,
`retro-agent/tests/python/test_icon_autoarrange_source.py` (both mutation-checked
— the invariants really fail when the guard or the siting is removed).

---

## Prove a patch REPLACES a file before you trust what it produced (Halo, 2026-08-30)

Halo PC could not be staged from the share's "Original PC Release" zip: its
`halo.exe` carried PE `TimeDateStamp` `0x21544c66`, whose raw little-endian
bytes are `fLT!` — the FAiRLiGHT watermark — decoding to 1987, impossible for a
2003 binary. That is the ONLY tampered file in the tree; a sweep of all 34 PE
binaries found every other stamp sane and every `SubsystemVersion` 4.0.

Bungie's own signed `halopc-patch-1.0.10.exe` fixes it — but only if the patch
**replaces** `halo.exe` rather than delta-patching it, because a byte delta
applied to a cracked source yields a cracked output. RTPatch does both, and the
"successfully updated" dialog cannot tell you which. So the control experiment:

    run 1  patch the tree as shipped                       -> halo.exe md5 b7aa8f68…
    run 2  zero 256 KB of the source halo.exe's .text,
           re-run the identical patch                      -> halo.exe md5 b7aa8f68…

Byte-identical output from two different inputs proves the file is shipped
whole and nothing from the crack survives. Same for `Strings.dll`,
`Keystone.dll`, `binkw32.dll`, `haloupdate.exe`. **A patch reporting success is
not evidence about what it produced** — vary the input and compare the output.

Three more things that cost time here:

- **A printable-ASCII TimeDateStamp is NOT tamper evidence on its own.** In the
  same tree `haloupdate.exe` (`L"Y?`), `ogg.dll` (`pQP?`) and `vorbis.dll`
  (`8TP?`) all have all-printable stamps and correct 2003 dates — and so does
  the genuine Bungie 1.0.10 build (`RhrS`). Four bytes are printable about a
  quarter of the time. Only *printable AND an impossible date* is a finding.
  This is the same phantom-finding trap as the earlier "clean section layout"
  claim that a genuine Microsoft control binary then reproduced exactly.
  Encoded now in `retro-agent/scripts/fleet/pe-audit.py` + `test_pe_audit.py`.

- **The patch's own resources tell you what it wants.** It refused with "You
  have Halo Version 01.00.00.0564 installed" until the registry `Version` was
  the *short* form. Its `FROM` RCDATA resource is literally
  `1;1.01;1.02;1.03;1.031;1.04;1.051;1.06;1.07;1.08;1.09`. Reading the
  installer's resources beat guessing the format.

- **There is no Windows Vista check in Halo 1.** Measured, not assumed: every
  binary in the tree and every binary the patch installs is
  `SubsystemVersion 4.0`, so XP's loader has no objection, and official patch
  1.08 already removed the CD-in-drive requirement. The Vista gate belongs to
  Halo 2 Vista, a different product. No community bypass was needed.

**What actually blocks Halo 1 is a product key.** Genuine 1.10 stops at
"Your product key is invalid" with *both* Continue buttons greyed out — it is
not a multiplayer-only check and there is no degraded mode. `halo.exe` reads
the binary value `DigitalProductID` under
`HKLM\SOFTWARE\Microsoft\Microsoft Games\Halo`; that is a PID blob derived
from the 25-character key by `mgspid.dll` (one export, `GetPid`, cdecl), so a
key cannot simply be typed into the registry. The share holds no Halo 1 key
(full case-insensitive sweep), and a key from the internet is the same class of
thing as the crack. Tree is built and ready at
`Files/tmp/halo-build/Halo Combat Evolved/`, one rename from `Games-Library/`.

**Follow-up: the key that was later supplied is rejected by Microsoft's own
validator, and the harness that says so is itself unproven.** `halo.exe` reads
`DigitalProductID`, which is a *derived* value — writing the plain 25-character
key there as `REG_SZ` does not satisfy it. `mgspid.dll` (shipped in the tree,
one export `GetPid`) carries Microsoft's real "Please Enter your Product Key"
dialog; driven both by hand and headlessly it answered **"Invalid CD Key!"** and
wrote nothing. But `GetPid`'s signature is undocumented and was inferred from
disassembly — its first arg is stored as a bare dword and might be a *product
code* rather than the window handle passed — so the rejection may be the harness,
not the key. **That distinction was not resolved, and the key must not be
recorded as bad on this evidence.** Two watch-outs found on the way: Halo's
startup checks are ordered, so with the wrong working directory it fails earlier
on `Cannot find 'C:\config.txt'` and that is *not* evidence the key passed; and
a screenshot taken while another agent had Red Alert 2 fullscreen on the same box
was very nearly reported as "Halo is running" — check `WINLIST` for the window
that owns the screen before attributing a frame to your title.

**Case-insensitivity bites on the SHARE too, not just in greps.** Copying the
patched `Strings.dll`/`Keystone.dll` up and then deleting the old
`strings.dll`/`keystone.dll` deleted *the files just copied* — same file, and
`del` reported nothing wrong. Verify the post-condition after a case-differing
copy+delete pair.

Also worth recording: the dev host's `/mnt/retro-share` is mounted **read-only**
(`cifs … ro`). Every write to the staged library has to go through a fleet box's
`Z:` drive. A `cp` that fails with "Read-only file system" is that, not a
permissions problem to debug.

---

## Far Cry's System.cfg needs QUOTED values, and ignores everything else in
## silence (2026-08-30)

The staged Far Cry template was written in the obvious dialect:

    r_Fullscreen = 1
    r_Width = 1024
    sys_firstlaunch = 0

**None of it took effect.** Far Cry writes its own config with every value in
double quotes - its configurator emits `sys_firstlaunch = "1"`,
`e_decals = "1"` - and a bare value is not parsed at all. There is no warning,
no log line, no error: the settings simply do not exist. The only visible
consequence on .246 was that the first launch stopped dead on a modal
**"Auto detection will adjust settings for optimal performance!"** dialog,
which is precisely the "no wizard, no operator" promise that the word *staged*
is supposed to mean. `r_Fullscreen` and the resolution were being ignored at
the same time and nothing said so.

Requoted, the engine's own `log.txt` proves each one landed:

    Lua cvar: (r_Fullscreen,1)
    Lua cvar: (r_Width,1920)
    Lua cvar: (r_Height,1080)
    Setting sys_firstlaunch to 0
    Best-match display mode: 1920x1080x32

Two general points worth keeping:

* **Ask the engine what dialect it writes, do not infer one.** The answer was
  sitting in `FarCryConfigurator.exe`'s own string table the whole time
  (`strings -a` shows a hundred `key = "value"` pairs). One `strings` call was
  cheaper than the launch that failed. The tree's `r_Driver = "Direct3D9"` was
  already quoted and should have been the tell.
* **A config a game silently ignores is the worst kind of staged defect**,
  because every check short of running it passes: the file is present, it is
  syntactically plausible, the validator likes it, and GAMESYNC copies it with
  `failed_files: 0`. Only the game disagrees, and only by doing something
  slightly wrong two minutes later.

Mechanically, FLEETRES already had the answer: `-setline` turns a **backtick
into a double quote**, exactly because cmd.exe eats real ones. So the staged
recipe writes ``r_Width = `%FR_W%` ``. Guarded by
`test_farcry_writes_quoted_values` in `tests/python/test_fleetres_staging.py`.

Related, and true of any fullscreen D3D title: **the agent's `SCREENSHOT` cannot
capture an exclusive-fullscreen CryEngine surface** - it returns the stale
desktop composite, which here meant a Far Cry *splash* bitmap that sat on screen
looking like a hang for eight minutes while the game was in fact at its main
menu. `WINLIST` is the cheap truth (a `CryENGINE` class window at 0,0-1920x1080),
and relaunching windowed is how you actually see the menu.

---

## An auto-update restart silently zeroes a GAMESYNC in flight (2026-08-30)

Deploying Far Cry (3.6 GB) to **.246** was killed twice in twenty minutes, and
both times the status said nothing was wrong. The agent auto-updated 1.70.0 ->
1.71.1 -> 1.72.0 while the copy was running - six agents were publishing builds
that morning - and an auto-update **restarts the agent**, which takes the
GAMESYNC thread with it.

What makes it expensive is the reporting, not the restart:

    {"state":"idle","percent":0,"titles_done":0,"titles_total":0,
     "mb_done":0,"failed_files":0, ... }

A sync aborted 93% of the way through a 40 GB pass is **byte-for-byte identical
to one that was never started**. `failed_files` stays 0, because nothing failed
- the process just stopped existing. Reading `state` after the fact tells you
"idle", and the natural reading of that is "my START never took".

Three things follow, and the third is the general one:

* **Verify the tree, not the status.** The post-condition for a title is its own
  file count and byte total on the box matching the library:
  `dir /s /a-d C:\Games\<Title> | find "File(s)"` against
  `find . -type f | wc -l` + `du -sb --apparent-size` on the share. That caught
  the real state each time - the second abort had in fact reached 1613/3536
  files, which no field of the JSON revealed.
* **GAMESYNC resumes cheaply, so just re-issue it.** The size+mtime skip means a
  restarted pass re-walks the library in ~90 s and continues. A loop that polls
  the post-condition and re-STARTs whenever the state is not `copying`/`sizing`
  finishes the job unattended; ad-hoc watching does not, because the aborts are
  minutes apart and look like success.
* **A restart-shaped hole in a long operation needs its own signal.** `state`
  encodes the *thread's* view and the thread is gone, so nothing in the status
  can distinguish "never ran" from "was killed". Either the marker has to record
  an in-progress generation, or the caller has to own the post-condition. Until
  the former exists, the latter is not optional.

Beware the corollary while the fleet is busy: **a refused TCP 9898 during this
window is the agent restarting, not a dead box.** Retry before concluding
anything.

---

## A cached "marginal" was a DEAD END, and a rule verdict shadowed the model (2026-08-30)

Two bugs in the gamegate verdict cache, both of which **silently destroyed the
model's reasoning on every routine re-publish** — the one part of a verdict file
a Pentium III cannot recompute for itself.

1. **`decide_title()` returned on a cache hit BEFORE the escalation gate.** So a
   `marginal` recorded while ollama was down — or under `--no-llm` — was served
   back forever and the model was never consulted. That is not a corner case: it
   is what *every* run records whenever ollama is unreachable, and the fail-open
   path is supposed to be routine.
2. **`--refresh-llm` could not reach those rows**, because they are typed
   `rule`, and that flag drops `llm` rows by design. The only recovery was
   `--refresh`, which discards every verdict for the box.

Fixing (1) exposed a third: **`cache.get()` prefers the empty-model row**
(deliberately, so swapping models never throws away arithmetic), which meant a
leftover rule row **permanently shadowed** the `llm` row written beside it. The
verdict was re-asked on every run and the answer never used — unbounded model
calls reported as `cached … llm calls: 0`. `put()` now deletes the superseded
rule row when it stores an adjudication.

**The general shape is worth more than the specific bug: a cache entry that
means "not decided" must not be stored as though it were a decision.** Either
do not cache it, or make it re-escalate when the thing that can decide it comes
back. Ours now self-heals — the record is kept while ollama is down, and the
next run that *can* adjudicate upgrades it, with no flag to remember.

Verified on `.171`: seeded 5 rule-marginals with ollama pointed at a dead port,
then a normal run re-escalated all five (`llm calls: 8`) and a third run settled
at `llm calls: 0` with the model's reasoning intact.

## The permissive default is what made a corrupted verdict file survivable (2026-08-30)

A per-title publisher overwrote the complete 38-row verdict file with a
**one-row** file on **seven of eight** boxes. Nothing reported it for hours,
because the survivor was immaculate — right header, right columns, one valid
verdict — and **every box carried on gating correctly from its own local
rules**. Nine ollama adjudications were lost.

Two design decisions turned a data-loss incident into an annotation-loss one,
and both were made for stated reasons long before this happened:

* **The agent carries the deterministic rules as well as the host.** Written for
  "a freshly PXE-imaged box syncs before any host tool has seen it". It also
  means a corrupted, truncated or absent published file costs *reasoning*, never
  *correctness*.
* **`gs_gate_allows_title()` returns `v != GG_V_NO`,** so `marginal` ALLOWS the
  title. No box was ever denied a game it could run, at any point.

**The lesson is not "we got away with it".** It is that the failure was
invisible *precisely because* the fallback was silent and correct, so the
detection has to be added deliberately: the file now declares `# titles=N`, and
the agent logs how many verdicts it loaded and warns when that is fewer than the
library holds. Neither refuses the sync — the gate is unharmed — but the
shrinkage is now sayable instead of silent. A well-formed survivor of a clobber
is the hardest kind of corruption to see.

---

## EDID's "preferred" mode is a CRT's MAXIMUM, not its target (2026-08-30)

The capability gate needs to know what resolution a title will actually run at,
because 1920x1080 is ~2.4x the pixels of 1024x768 and that is the difference
between a 2004 title being comfortable on a given card and not. There are three
candidate sources on a fleet box and **each wrong one fails differently**:

| source | why it is wrong |
|---|---|
| **live mode** (`EnumDisplaySettings ENUM_CURRENT_SETTINGS`) | a game that exits without restoring leaves it behind. **.123 and .240 were both sitting at 640x480** from a DOSBox leftover while driving 1080p panels. A tool that trusts it calls them 640x480 machines - and one that WRITES that conclusion pins them there for good. |
| **EDID native** (first detailed timing) | correct for an LCD, **wrong for a CRT**, where the preferred timing is the tube's maximum. **.171's Gateway VX1120 reports 1920x1440** while the fleet runs it at 1280x1024. |
| **persisted mode** (`ENUM_REGISTRY_SETTINGS`) | right: what the machine is configured to present, and a game's temporary `ChangeDisplaySettings` does not alter it. |

**The CRT case was not theoretical - it was measured costing games.** Feeding
1920x1440 to the ollama adjudicator flipped **BF1942, MaxPayne,
SoldierOfFortune2 and UT2004 from `marginal` to `no` on .171**, i.e. the box
would have silently stopped receiving four titles it runs perfectly well,
because of a resolution nothing on it uses. Switching the target to the
persisted mode put all four back. Agent 1.72.1 prefers the persisted mode and
falls back to EDID; `HWPROFILE` reports `panel_source` plus both figures so a
wrong answer can be diagnosed rather than guessed at.

Two further notes for anyone touching this: **the EDID `digital` bit describes
the CONNECTION, not the panel** - .123/.145/.240 are DELL LCDs on VGA and all
report analogue, so it cannot be used to mean "is an LCD". And
`EnumDisplayDevices` is **not stable between runs** on .171, which enumerates
both a real Gateway and a `Default_Monitor` carrying no EDID; a single-shot
probe reads the panel correctly on some runs and falls back on others, which is
worse than failing outright because it looks like the panel changed. Walk every
adapter and every monitor (`agent/shared/edid.h`, ported from
`provisioning/fleetres/fleetres.c`).

## Publish to the share ONLY from a commit already on origin/master (2026-08-30)

Four agent versions (**v1.71.0, v1.71.1, v1.72.0, v1.72.1**) were built and
published to the share from a worktree whose commits were **in no branch**, and
one of them compiled in a **source file that was untracked entirely**
(`agent/shared/edid.h`). All eight boxes ran that binary. The share is the
fleet's auto-update source and is **the one artefact `git revert` cannot roll
back**, so for several hours the fleet was executing code that could not be
rebuilt from a fresh clone.

Two distinct hazards, both real:
1. **Another agent with a build off `origin/master` would have published
   `v1.73.0` over it**, and every box would have pulled a binary with the
   capability gate silently absent - auto-update pulls on version *inequality*,
   so 1.72.x is simply stepped over with nothing pointing at the regression.
2. **Local-only tags are one careless command from gone.** None of the four had
   been pushed; a `git tag -d` during unrelated testing destroyed `v1.72.1`
   outright, and it identified the binary the whole fleet was running.

The repair that works: land the commits, `git tag -f` each published version at
its post-rebase SHA, and **`git push origin --tags`**. Then prove the artefact
matches - download the share's binary and diff it against a clean rebuild. Ours
differed in **exactly 5 bytes, at offsets 136-137 and 216-218**: the PE
`TimeDateStamp` and checksum. That is what "reproducible" looks like for a mingw
PE; do not expect a byte-identical hash and do not accept more than those.

---

## A parsed-but-never-consulted field is a silent no-op (gamegate, 2026-08-30)

`requires.json` declared `disk_mb` from the first version of the capability
gate. Both the C header and `rules.py` **parsed it into the requirements
struct** — and neither ever compared it against anything. A library author
could write `"disk_mb": 3700` with full confidence and get nothing: no refusal,
no warning, no log line. The mirror test stayed green the whole time, because
the two implementations ignored it *identically*.

That is the exact failure shape CLAUDE.md's "Make Failure VISIBLE" section is
about, and it is worth naming the general form: **a field that is parsed but
never read is indistinguishable, from the outside, from a field that works.**
Round-tripping a value into a struct is not evidence that anything consumes it.
When adding a schema field, the test that matters is not "does it parse" but
"does a decision change when it changes".

Found by asking the gate for a verdict at 500 MB free against a 3700 MB
requirement and getting `run`. Now a hard floor with **no margin band** — a
clock 10% under yields a slower game, a disk 10% under yields a partial copy —
checked *after* the cpu/ram/vram floors so a box that genuinely cannot run the
title is told that, rather than sent to free up space it would then waste.
`free_mb` is deliberately **not** in `gg_profile_hash()`: free space changes on
every write, so hashing it would mint a new profile and miss every cached
verdict on essentially every run — the same as having no cache.
(agent 1.71.1; `tests/native/test_gamegate.c`, mirror harness now carries
`free_mb` so the two copies cannot drift on it.)

## HWPROFILE: SYSINFO cannot answer "can this box run this game" (2026-08-30)

Measured on all 8 fleet boxes. `SYSINFO` reports **no CPU clock** (a 500 MHz and
an 1100 MHz Pentium III are both "family 6"), **no CPU vendor** (family 6 model
2 is an AMD K7 Athlon — .143 really is one, with **no SSE**, so an SSE title is
`#UD` on the first vectorised instruction, not a slow frame rate), **no
instruction set**, **no GPU at all**, and its RAM saturates at 2047 MB.

`HWPROFILE` (agent 1.71.0+) adds CPUID, the real clock, `GlobalMemoryStatusEx`,
the **active** display adapter, OS level, DirectX and a reboot-stable
`profile_hash`. It reads the adapter via `EnumDisplayDevices` for the one
`ATTACHED_TO_DESKTOP` and follows its own `DeviceKey`, because `VIDEODIAG`
enumerates every `Class\{4D36E968-...}\NNNN` subkey and on a box that has ever
had a card swapped `adapters[0]` can be a **stale key for hardware no longer
fitted** — which has already caused one wrong report that a box had no video
driver.

Also worth keeping: the deterministic rules decided 7 of 8 boxes with **zero**
model calls. Only .171 (Intel 865G, no hardware T&L) and .124 (UT2004 at 845 MHz
against a 1000 MHz floor) reached the LLM at all — 9 calls for the whole fleet
across 37 titles. A gate that phones a model to conclude a Pentium III cannot
run Doom 3 is a bad gate.

---

## After a host reboot, `enabled` and `active` answer different questions (2026-08-30)

The dev host rebooted mid-session and everything came back — but establishing
that took a dozen ad-hoc commands across **three managers** (`systemctl --user`,
system units, docker), each with its own status vocabulary. Now one command:
`scripts/fleet/host-duties.py`.

Two findings it encodes, both of which are silent until it is too late:

* **Linger is the single point of failure for seven duties.** Without
  `loginctl enable-linger voidsstr`, **no `systemctl --user` unit starts until
  somebody logs in** — and every unit still reads `enabled`, so nothing looks
  wrong. The host would come up with the chat daemon, the brain, the favourites
  agent and all nine game servers dead. (Verified `Linger=yes` here.)
* **A service running but not `enabled` is invisible until the reboot that
  loses it.** `is-active` says `active`; it simply never comes back. That is the
  one host fault that cannot be eyeballed, so the check looks for it explicitly.

Also re-learned: **`active` is a promise, not evidence.** A unit can be active
while what it supervises is wedged, so the check probes the post-condition —
the game servers' own *per-engine* query replies (a single `getstatus` sweep
reports false outages), `state.json`'s freshness, ollama's API, the brain's
heartbeat. 12/12 servers answered after this reboot.

And the rule that keeps having to be re-applied: **three states, never two.**
`absent` (never installed here — `claude-csbot`, `rtcw-server`, `mohaa-server`),
`unknown` (could not ask) and `down` are different calls to action and only the
last is a fault. Rendering the first as an outage puts a permanent red light on
the board and trains everyone to ignore it.

## A refused TCP connect is contention, not a dead box (2026-08-30)

With six agents driving the fleet at once, a box's listen backlog fills and XP
answers RST. `box-owner.py` called `.124` UNREACHABLE three times while the box
was perfectly healthy — ten hours of uptime, agent 1.71.0, answering instantly
on the next attempt.

The retry loop already existed; the bug was treating a refusal and a timeout
alike. **`ConnectionRefusedError` returns INSTANTLY and consumes none of the
time budget**, so two back-to-back attempts both landed inside the same few
milliseconds and hit the same full backlog. *A retry with no pause is not a
retry.* A refusal now earns several attempts with a rising sleep; a timeout,
having already spent its wait, keeps the rising timeout it had.

This is the second time this tool has produced this same false negative, and
both times the damage was the same shape: **reporting a healthy machine as dead
sends someone to diagnose a box that is fine.**

---

## UT99 469e requires SSE2 — three fleet boxes cannot run ANY 469 client (2026-08-30)

The staged OldUnreal **469e** tree crashes at startup on `.143` (`0xC000001E`) and
`.133` (`0xC000001D` ILLEGAL_INSTRUCTION), before writing a line of its own log —
seen ~30 times, succeeding exactly once, with every DLL matching the library
byte-for-byte, so it was **not** a half-applied `GAMESYNC`. It reads like
corruption and is not.

**Cause, measured by disassembly with a same-product control:**

| binary | SSE2-class | SSE1-class |
|---|---|---|
| 469e `Core.dll` | **1083** | 2482 |
| 469e `UnrealTournament.exe` | **292** | 46 |
| retail 436 `Core.dll` (control) | **0** | **0** |

The hits are real compiler output, not misdisassembled data — `cvttsd2si eax,
QWORD PTR [ebp-0x8]` (`f2 0f 2c ...`) and `movdqa xmm1,xmm0` (`66 0f 6f ...`) in
ordinary ebp-relative prologue code, i.e. the default float-to-int conversion
under `/arch:SSE2`, **not** a CPUID-dispatched fast path. So on a CPU without
SSE2 the process dies on the first vectorised instruction with #UD.

**The control is what makes this conclusive** — this project has already learned
that PE forensics without a same-product control are worthless. 436 and 469e are
the same product, and 436 scores a clean zero.

The fleet's own `HWPROFILE` had the answer all along: `.124` and `.133` report
`fpu,mmx,cmov,sse` (**no sse2**) and `.143` reports `fpu,mmx,cmov,3dnow` (**no
SSE at all**). `.171`, `.123`, `.145`, `.240`, `.246` all have SSE2.

**The gate knew the CPU but had never been told the requirement.** `GG_CPU_SSE2`
existed in `gamegate.h` and `CPU_SSE2` in `rules.py`, and `requires.json` accepts
`"cpu_features": ["sse2"]` and enforces it as a hard NO — but UnrealTournament's
`requires.json` declared only `min_cpu_mhz: 233` / `min_ram_mb: 64`, so the gate
cheerfully approved a title that cannot execute a single frame on three of eight
boxes. Worse, the GPU floor had been *deliberately removed* to let it onto the
Pentium-1, which has no SSE2 either. Fixed by declaring the requirement.

**This is the `disk_mb` lesson again in a different shape**: a capability the
profiler collects but no title ever *requires* is indistinguishable from one that
does not work. Sweep `requires.json` for other titles whose real floor is an
instruction set rather than a clock speed.

**The fleet-level consequence:** `.124`, `.133` and `.143` cannot run a 469e
client, and the incoming Pentium-1 boxes are a fourth and fifth.

> ### ⚠️ CORRECTED 2026-08-30 — the second half of this paragraph was WRONG
> It used to continue *"a 436 client cannot join it at all ... those three boxes
> therefore have no route to UT99 multiplayer until either a 436-compatible
> server is stood up"*. **That was an inference from version numbers that nobody
> had measured, and it is false.** The staged retail **436** tree joins our
> **469e** server: the join is a version handshake with a floor of 432, which
> 469e advertises and our ini already set. Verified two-box on hardware with
> screenshots of both ends — see the top entry, *"A retail 436 UT99 client DOES
> join our 469e server"*. **No second UT99 server exists, and none is needed.**

---

## The Voodoo5 6000 is out of .133 — the vintage V5 lane is down to ONE box (2026-08-30)

`.133` ("P3-DUAL") no longer has the Voodoo5 6000. It renders on an **NVIDIA
GeForce4 Ti 4600** (`10DE:0250`, ForceWare 6.14.10.9371) at 1280x1024x32@85.
Four independent reads agree the 3dfx card is *physically* absent, not merely
undriven:

* `VIDEODIAG` returns one adapter;
* `HKLM\SYSTEM\CurrentControlSet\Enum\PCI` has **no `VEN_121A` key at all** —
  the decisive one, because a present card enumerates there even with no driver;
* the Display class GUID has a single instance `\0000`;
* no `3dfx*` service, and no `glide*.dll` anywhere under `%SystemRoot%`.

**This is the second time a lane lost its hardware without the docs noticing** —
`.124`'s Voodoo 3 came out on 2026-08-11 (top entry) and the same stale claim
survived in CLAUDE.md for weeks. An intermediate draft of the new fleet table
*also* got this wrong, asserting the V5 6000 was still a second adapter in
`.133`; it was written from the old table rather than from a probe. **Probe
`Enum\PCI` before you claim a card is in a box.**

Real Glide silicon on this fleet is now exactly **two cards**: `.143`'s V5 5500
(`121A:0009` subsys `0002121A`) and `.171`'s Voodoo 2 (`121A:0002`). Note that on
`.143` the V5 is the *second* adapter — a **GeForce 6800** (`10DE:0041`) drives
the panel — so "the Voodoo5 box" no longer means "the box that renders on a
Voodoo5".

## A game-local nGlide in the STAGED LIBRARY hides the real card (2026-08-30)

Game-local wins at load time, so the 1,310,720-byte nGlide `glide2x.dll` staged
in `Games-Library/UnrealGold/System/` and `Games-Library/Carmageddon2/` shadows
the real 3dfx `glide2x.dll` in `system32` on **exactly the two boxes that still
have a Voodoo**. On `.171` this was diagnosed the expensive way (commit
`7823586`): UnrealGold was reported crashing, had never crashed, and had run the
whole session on the software rasterizer at 100% CPU because the wrapper's
`grSstOpen` failed `(2, 3)` every time — the game got neither the card nor a
working wrapper.

**That fix went onto the box, not into the library, so the next `GAMESYNC`
restores the wrapper.** Carmageddon2 ships the identical wrapper and is untested.
The staged `Unreal.ini` still carries `WindowedRenderDevice=SoftDrv...` and a
1024x768x32 mode no Voodoo 2 can scan out, so the library reproduces the fault on
demand. The fix belongs in the per-box launcher (the FLEETRES pattern), not in a
staged constant: deleting the wrapper outright is not obviously right, because it
is the only Glide path the six non-3dfx boxes have.

---

## A staged resolution is wrong somewhere BY CONSTRUCTION — one tree, eight monitors (2026-08-30)

The staged game library deploys ONE tree to EIGHT machines: four 1920x1080 16:9
LCDs (.123 .145 .240 .246) and four CRTs (.124 1024x768; **.133 and .171 are 4:3
TUBES being driven at 1280x1024**, i.e. 5:4 and visibly squashed; .143 returns no
EDID at all). Every title was pinned at 1024x768, Tiberian Sun at 640x480. There
is no constant that is right, so the fix has to be **runtime and inside the
staged tree** — `FLEETRES.EXE` + `FLEETRES.BAT` staged per title, called by the
title's `Play ....bat`, reading this box's panel before the game starts.
(`provisioning/fleetres/` and `scripts/fleet/stage-fleetres.py` in retro-agent.)

Four things that cost measurement time:

* **`wmic Win32_VideoController.CurrentHorizontalResolution` is wrong.** It
  reported 640x480 on .123 while the box was really at 1024x768. Use
  `EnumDisplaySettings`.
* **Never derive a target from the LIVE desktop mode.** A game that exits
  without restoring leaves the desktop at 640x480 — .123 and .240 were both
  found sitting there mid-survey — so a launcher trusting it pins every LATER
  game to 640x480 permanently. Read `ENUM_REGISTRY_SETTINGS` (the persisted
  mode) instead.
* **DOSBox `fullresolution=original` changes the WHOLE DESKTOP** to the DOS
  mode, confirmed by `DISPLAYCFG` on .145. On a 16:9 LCD that is a stretched
  640x480 upscale, and it is left behind after a crash. `desktop` + `aspect=true`
  pillarboxes correctly — but `original` is still right on a CRT, so this cannot
  be a staged constant in either direction.
* **id Tech 3's `r_mode`/`r_customwidth`/`r_customheight`/`r_fullscreen` are
  `CVAR_LATCH`** — read once, at renderer init. The staged `autoexec.cfg`'s
  `seta r_mode "6"` runs after `Com_StartupVariable` and before `R_Init`, so it
  **beats the command line** (measured on .123: `+set r_customwidth 1920` left
  the game at 1024x768). Deleting those setas is what makes `+set` work, and it
  is only safe once the launcher supplies the mode — both halves must ship
  together or the fleet gets a windowed Quake III. A per-user
  `%APPDATA%\Quake3\baseq3\autoexec.cfg` (retro-gameindex writes one) also
  **shadows the staged file entirely**, since ioquake3 searches `fs_homepath`
  before `fs_basepath` — which is exactly the case the command line does cover.
* `+vid_restart` also fixes the latch, and **exits ioquake3 outright on .246**
  (Win7 + Radeon HD5450), measured twice. Not usable fleet-wide.

**The generalisable rule:** when one artefact serves hardware that differs, the
fix belongs at *launch* time inside the artefact, not at *authoring* time. A
constant chosen for the machine you happen to be testing on is a defect for
every other machine, and it presents as "that game looks wrong on that box" days
later, with nothing pointing back at the library.

## Hash the binary you LAUNCH and you can certify a cracked game as clean — the crack was in a DLL the engine loads (2026-08-30)

Battlefield 1942, staging the fleet's own preserved copy. The obvious provenance
check — compare the main executable against the vendor's — **passes on the
cracked tree and on a clean one alike, because the exe is not where the
protection lives.**

The repack `Battlefield.1942.PC.Game(djDEVASTATE)` was cracked in **two** places:

| file | what was done to it | how visible? |
|---|---|---|
| `BF1942.exe` | **50 bytes** changed in 14 short runs; identical size (8,908,800) and identical PE timestamp. 24 of the edits are `jz`/`jnz` → `jmp` on the branches consuming the two disc-check functions, plus one string edit turning `bf1942.exe` into `bf1942.org`. | findable — a `.org` backup and a `BF1942.7z` holding the original sat right beside it |
| `Mods\bf1942\Mod.dll` | **replaced wholesale by a 4,096-byte stub** carrying `tHIS iS a wIN 32 pROGRAM! -=[ tE ]=-` and `iMMERSiONj`. It exports exactly the three symbols the engine looks up — `getArchiveId`, `getNrOfArchiveId`, `?getVersion@@YIHXZ` — and does nothing but `ExitProcess`. | **invisible to any exe-level check** |

**The second one is the whole game's protection.** EA's own `Mod.dll` is
SafeDisc 2 wrapped (sections `stxt774` + `stxt371`); `BF1942.exe` is not, and
carries no `stxt*` sections, no `BoG_ *90.0&!!  Yy>` magic, no `DrvMgt` import
and no "please insert" strings — **in the cracked copy and in the retail
original equally.** `BF1942.exe` `LoadLibraryA`s `mods/BF1942/Mod.dll` at
`0x0044D609` and `exit(0)`s if it fails, so the stub is unavoidable and
sufficient: with it in place the game runs with no disc, and every hash of the
launched binary says "clean".

### The rule

**Verify every binary the engine loads, not just the one you launch.** Walk the
whole tree, not the exe:

- Diff **every** PE against the vendor payload, not just `<Game>.exe`. A 4 KB
  DLL where the vendor ships 815 KB is the loudest possible signal and costs one
  `ls -la` to see.
- **A tiny PE next to a huge one is the tell.** `Mods\bf1942\Mod.dll` 4,096 B
  against `Mods\XPack1\Mod.dll` 815,823 B in the same tree — same name, same
  role, 200× apart.
- Check the **exports**, not the size alone: a stub must export exactly what the
  loader resolves, so an export list that is a perfect minimal match for the
  engine's `GetProcAddress` calls, in a file with no other code, is a stub.
- The complement of the same-size/same-timestamp rule in the entry above:
  **a crack can also be a total replacement**, and then size and timestamp look
  nothing like the original — which is why "sizes differ, so it must be a
  legitimate rebuild" is not safe either.

**Applied retroactively the same day** to the other disc-protected titles being
staged. Max Payne's `Max_Payne_Fixes.zip` failed on the first test rather than
this one — its `MaxPayne.exe` is the retail build with the SafeDisc wrapper
stripped (`stxt774`/`stxt371` gone, entry point moved from `0x4cc056` back to a
restored OEP at `0x36fb04`, 730 plaintext `MaxPayne_` symbols where retail has
**zero**) — but the tree it would have gone into was checked DLL-by-DLL as well,
and two of the pack's own DLLs turned out to be unloadable on XP for an
unrelated reason (`d3d8.dll` and `MaxPayne.WidescreenFix.asi` are PE
**subsystem 6.0**).

**How the clean tree was built, for the record:** the preserved game *data*,
overlaid with EA's own `bf1942-patch-1.6.19-full.exe` then
`bf1942-1.6-to-1.61b.exe`, so every executable in the result is EA's —
`BF1942.exe` 5,648,384 B, md5 `a56d63e83eb5e02b43e1928cb22cd15a`, PE timestamp
2004-10-19 19:02:28 UTC, all 29 PEs subsystem 4.0.

---

## A Voodoo 2 game can be "running" and never touch the card — Unreal fell to the software rasterizer on its own splash (2026-08-30)

`.171` (P4, one Voodoo 2). UnrealGold was reported as crashing. It never crashed.
It ran the whole time on the **software rasterizer**, at 100% CPU, having thrown
the Voodoo 2 away 3 seconds after startup. Two independent faults, either one
enough to hide the card:

**1. A game-local nGlide shadowed the real Glide.** `C:\Games\UnrealGold\System\glide2x.dll`
was the **1,310,720-byte nGlide wrapper**; the real 3dfx one is **226,304 bytes**
in `system32`. Game-local DLLs win, so Unreal loaded the wrapper — which reports
`Glide 2.60` (the real one reports `2.56.00.0459`) and translates to Direct3D on
the Intel 865G. **On this box the wrapper does not even work**: `Color buffers 3
failed` / `Resolution 7 failed` / `grSstOpen failed (2, 3)`, repeatedly. So the
game got neither the card nor the wrapper. Tell them apart **by size** — both are
called `glide2x.dll`. Carmageddon2 has the same wrapper (`glide2x`, `glide3x`,
`glide.dll`).

**2. Unreal dropped Glide on its first focus change.** Unreal's own splash dialog
(`#32770`) takes the foreground a few seconds *after* the viewport has already
gone fullscreen on Glide. The viewport gets `WM_KILLFOCUS` → `EndFullscreen`, and
Unreal switches to `WindowedRenderDevice`. **A Voodoo 2 is a 3D-only passthrough
card and cannot render windowed**, so the stock
`WindowedRenderDevice=SoftDrv.SoftwareRenderDevice` stranded the entire session on
software. Nothing external steals the focus — a foreground-window trace across a
full run showed only Unreal's own splash → viewport handoff, and killing every
tray app (igfxtray/hkcmd/igfxpers, DAEMON Tools, SoundMAX, the chat client)
changed nothing.

**Fix, verified:** `WindowedRenderDevice=GlideDrv.GlideRenderDevice` — Unreal then
*re-opens* Glide instead of falling back (`grSstOpen` twice, **zero** `Bound to
SoftDrv`, zero `Bound to D3DDrv` across a full session). Plus a mode the card can
scan out: **16bpp only**, and **640x480** — the stock ini asked for **1024x768x32**,
which no Voodoo 2 can do, and 800x600 is refused too once Unreal requests three
colour buffers (3.84 MB of a 4 MB FBI → `Resolution 8 failed`).

**Method traps, all of which cost time here:**
- **A GDI `SCREENSHOT` cannot see a Voodoo 2.** 3D goes out the passthrough cable,
  so the desktop framebuffer keeps whatever was last drawn. A screenshot showing a
  frozen splash is **not** evidence of a hang — and an *identical* screenshot 45 s
  later is not either. Discriminate with **CPU-time delta** (`wmic ... UserModeTime`)
  and the game's own log, never the picture.
- **Unreal buffers `Unreal.log` and flushes on exit.** Reading it live shows 0
  bytes. Close the game with `taskkill /IM` (WM_CLOSE, *not* `/F`) and then read it.
- **Unreal rewrites `Unreal.ini` on every clean exit**, so an ini edit made while it
  is running is discarded — and a "Glide" test run can silently be a D3D run. Verify
  the ini *after* the run, and confirm the renderer from the log, not the config.
- **`Help\Logo.bmp` is mandatory.** Removing the splash bitmap to dodge the focus
  steal makes Unreal die with a `Critical Error` dialog instead.
- **Prove Glide independently before blaming it.** A 60-line `LoadLibrary` probe
  (`grGlideInit` → `grSstQueryHardware` → `grSstSelect` → `grSstWinOpen` → swap →
  shutdown, logging each step with an immediate flush) settled in one run that the
  card and driver were perfect and the fault was in the game. Worth keeping.

## Crack or compat patch? SAME SIZE + SAME HEADERS + DIFFERENT HASH is a crack (2026-08-30)

Staging Halo 2 turned up a disc image carrying a literal `/CRACK/` directory,
and the useful lesson is that **"there is a crack in the container" is the start
of the analysis, not the end** — the folder held two things of completely
different character, and only one of them was disqualifying.

| artifact | what it actually is | verdict |
|---|---|---|
| `/CRACK/XP_PATCH/` — `DWMAPI.DLL`, `MF.DLL`, `MFPLAT.DLL`, `XTASKDLG.DLL`, `WOW.DLL`, `LOADER.EXE` | **stubs for Vista-only APIs** (Desktop Window Manager, Media Foundation, TaskDialog) plus a loader that fakes the OS version check | **compatibility shim — fine.** It changes which OS the binary will start on. |
| `/CRACK/STARTUP.EXE` | a **byte-patched copy of the retail `/STARTUP.EXE`** | **DRM circumvention — blocked.** |

**The test that separates them, and it is cheap:** compare the suspect against
the original it shadows.

- root `/STARTUP.EXE`  → sha256 `bef26459a69d3746ba5c853ee7af95f7ac9982cf6268c7767047381a61417a8d`
- `/CRACK/STARTUP.EXE` → sha256 `dfd4f05e304f472aaa801562386c0345daebf154bf3b58e432243d7e667578c1`

Both **1,705,336 bytes**, both PE timestamp `0x4636808b`, both version
`1.00.00.11081`, both the same four sections. **Same size + same headers +
different bytes = someone edited the binary in place.** A genuine rebuild moves
the timestamp and almost never lands on the identical byte count; a patcher
preserves both on purpose so the file drops in cleanly.

**File size alone answers this question WRONGLY** — that is the whole point.
A same-size file looks untouched to every size-based check we own (including
GAMESYNC's pre-1.62.0 skip test). Hash it against the file it replaces.

### The mirror-image case, and the control that saved me from a phantom finding
The same day, the share's Halo 1 tree showed the inverse — a file that had been
*un*-patched. `halo.exe` reported version `01.00.00.0564` (retail 1.00) with
**no SafeDisc sections**, while the tree still shipped SafeDisc's own
`drvmgt.dll` (it references `SECDRV.SYS`) and `chktrust.exe`.

**I initially called two more things evidence, and a control experiment proved
one of them wrong.** I claimed the `.text/.rdata/.data/.tls/.rsrc` layout looked
"clean/rebuilt", and that the import directory sitting at the tail of `.rdata`
(RVA `0x26d560`) was an import-reconstructor artifact. Then I pulled a
**known-genuine Microsoft Halo binary** — `halo.exe` out of the officially
Microsoft-signed `Halo_Trial.exe` — and it has the **identical section layout**
and its import directory in the **same place** (RVA `0x26c134`). Both "tells"
were just how Halo's linker lays out a binary.

> **The rule: PE forensics are meaningless without a same-product control.**
> Get a known-genuine binary from the same product and compare. Structure that
> looks damning in isolation is usually just the vendor's toolchain.

**What survived the control was decisive, and it is one field.** The genuine
trial binary's `TimeDateStamp` is `0x3f79fea2` = 2003-09-30, a real build date.
The suspect's is `0x21544c66` — and the *raw bytes of that field* are
`66 4c 54 21`, which is ASCII **`fLT!`**: FAiRLiGHT's scene-group watermark,
stamped into the PE header where the build date belongs.

```
SHARE retail halo.exe    TimeDateStamp=0x21544c66  raw=66 4c 54 21  ASCII='fLT!'
OFFICIAL trial halo.exe  TimeDateStamp=0x3f79fea2  raw=a2 fe 79 3f  (2003-09-30)
OFFICIAL haloupdate.exe  TimeDateStamp=0x537267ff  raw=ff 67 72 53  (2014-05-13)
```

**Read the TimeDateStamp as four ASCII bytes, not just as a date.** Crack groups
sign their work there. A "nonsense" date is a hint; a nonsense date that spells
a group's name is proof.

And the publisher's own tooling agreed: Microsoft's official 1.0.10 updater, run
against the complete, byte-verified retail tree on an otherwise idle box,
refused it with **"There is a problem with your game installation. You may need
to reinstall the game to fix it."** and wrote nothing (all five target files
hashed identical before and after). **An integrity check from the vendor is
worth more than any amount of my own PE reading** — and it was the cheapest test
of the lot.

Note the first run of that test was CONTAMINATED and I nearly drew the
conclusion from it: I gave the updater a directory with 9 files and no maps, on
a box where another agent was mid-test, and got the same dialog — which an
incomplete install explains just as well. The finding only counts because it was
re-run on a clean box against a complete tree.

### The way out is to UPGRADE provenance, not to launder it
Halo 1 had a clean answer because **the publisher itself removed the DRM**:
Microsoft/Bungie's official **1.0.10 patch (May 2014) removed SafeDisc**. So the
fix is to ship *Microsoft's own* DRM-free binary over the user's retail data —
`halopc-patch-1.0.10.exe`, md5 `adeed5e8d33172ec387cb11a89f1b294`, containing
`haloupdate.exe` v`01.00.10.0621` with `CompanyName = Microsoft Corporation`.
That is a legitimate binary with a defensible origin, not a crack.

**Before concluding a title is unstageable, check whether the publisher shipped
a de-DRM patch.** It is more common than it looks for 2000s-era titles whose
protection later broke on modern Windows, and it converts a blocked title into
a clean one. (Halo 2 had no such route: its activation servers are dead and the
only key source was a 284-line list of ~250 product keys bundled with the ISO,
so every path ran through circumvention and it stayed blocked.)

---

## A favourites list can be written, reported "wrote N servers", and be unjoinable (2026-08-30)

Extending the favourites agent (`scripts/gameindex/`) from the Quake family to
the whole staged library turned up four faults **that all log as success**. The
pass prints `wrote N servers` in every one of these cases:

| fault | why it is invisible |
|---|---|
| **All ten fleet servers share one IP.** `best_servers` deduped by host IP to stop a big internet host eating all 16 slots. `192.168.1.132` is one host, so a box got Quake III *or* OpenArena, CS 1.6 *or* the no-blood server — never both. | the write succeeds; the list is just short |
| **SoF2 and Jedi Academy keep data in `base`, not `baseq3`.** The Quake III writer targeted `baseq3\autoexec.cfg` for every q3-engine title, creating a directory the game never reads. | a file was written, at a path nothing loads |
| **The agent reports a game's dir as the one the EXE was in** — for every Unreal-engine title that is `System\`, so appending `System` gave `...\System\System\UnrealTournament.ini`. | only shows up as a path that cannot exist |
| **Unreal Gold and Deus Ex are the same ENGINE as UT99 and a different game.** They were about to be handed a list of UT99 servers. | 6 live servers written, none joinable |

**The general rule: an engine is not a game.** Where a title keeps its
favourites, and which of our servers it can actually join, are per-TITLE facts.
The fleet's Half-Life is the sharpest case — the staged tree is **WON protocol
46** and every fleet GoldSrc server answers **48**, so pointing it at them
would produce a favourites list of entirely dead entries while reporting a
clean write.

### Read the format out of the game, do not infer it from Quake
All three new writers came from the games' own files in `Games-Library`:
- `System\UBrowser.u` (UT99/Unreal Gold/Deus Ex) carries the format as a
  literal bytecode comment — `/* eg Favorites[0]=Host Name\10.0.0.1\7778\True */`
  — and `Query()` passes field 2 to `FoundServer` as the **query port**.
- `XInterface.u` declares `struct ServerFavorite {ServerID, IP, Port,
  QueryPort, ServerName}` on `class ExtendedConsole` → `Favorites=(...)` under
  `[XInterface.ExtendedConsole]` in `UT2004.ini`.
- The staged CS 1.6 tree's own **`revSrvBrowser.dll`** contains the `printf`
  template it writes into `config\ServerBrowser.vdf`, tab characters included.

### The query port is NOT game port + 1
The fleet disproves the convention with its own two servers: **UT99 is
7797/7798 (+1) but UT2004 is 7777/7787 (+10)**. Anything that derives the
query port reports our own live UT2004 server as down. Carry it.

### Ordering a generated config by a live metric rewrites the whole fleet forever
The favourites file was rendered in player-count order. Player counts change
constantly, so the content hash never matched, so **every box was rewritten
every five minutes** — the exact cost the "only if it changed" design exists to
avoid. Measured on `.171`: two passes ninety seconds apart rewrote Quake III
and both UT99 trees purely from reordering, with no server having come or gone.
**Select by the live metric; render in a stable order** (here: ours first, then
by address), and rank on *bucketed* counts so small fluctuations do not move
the cut. UT99, CS 1.6, Quake II and UT2004 then sit unchanged pass after pass.

### Two cheap guards worth copying anywhere we write into a game
- **Never write while the game is running.** Quake III rewrites `q3config.cfg`
  on exit and UT rewrites its `.ini` on exit, both from memory — a write
  landing mid-session is thrown away at best, and at worst reverts what the
  player just changed. One `PROCLIST` per box per pass is enough.
- **Update, never create** (except a file whose normal state is absent, like
  `autoexec.cfg`). A file's **absence is evidence**: a WON Half-Life at
  `C:\Sierra\Half-Life` has no `revSrvBrowser` and therefore no
  `config\serverbrowser.vdf`, and creating one writes a file nothing reads.

### `players > 0` is a defence against a MASTER's list, not a rule for your own

Requiring live players before listing a server is right for a master's output
— 900 Quake III addresses yield ~584 answers of which most are empty, and
favourites full of ghost towns is the complaint that started this. Applied to
an address **we curated**, the same rule means a known-good server drops out
the moment its last player quits and returns when somebody joins, so the file
churns and every box is rewritten *for a server that never went anywhere*.
Curated entries need only to be **alive**.

The general shape: **"did we choose this address" is the line**, and it decides
several rules at once — the gamename filter, the host-dedupe, and this one. For
what we curated we know exactly what is running; for a master's list we do not.

### Never put the slot cut where the list is

18 curated UT99 seeds plus our own server into **16** slots puts the boundary
exactly in the middle of the candidate list, so one server emptying reshuffles
the file. `UBrowserFavoritesFact` declares `Favorites[100]`, so there was never
a reason to sit at the boundary — 24 slots and the whole curated list fits.

Measured across five consecutive fleet passes, rewrites fell **66 → 16 → 13**,
and the last pass rewrote Quake III and nothing else. Quake III genuinely
changes (584 live servers competing for 16 slots); CS 1.6, Quake II, UT99 and
UT2004 now sit unchanged pass after pass.

### "Not attempted" and "nothing to do" must be different numbers

A box skipped because a game was running and a box that needed no change both
landed in `skipped`. So a pass that reached all eight boxes and wrote nothing
**because every one of them was mid-session** looked exactly like a pass with
nothing to do — and nobody would know to re-run. Only one of those two states
needs the next pass to come back for it. They are now separate buckets, and the
busy one is summarised at the end of the pass in its own line.

Related ordering trap: check "is it busy" **after** you know there is something
to write. Reporting BUSY for a title that had nothing to write anyway inflates
the retry list with work that will never happen, and the whole value of the
bucket is that it means *come back*.

Covered by `tests/python/test_gameindex_favorites.py` in the retro-agent repo,
including a coverage assertion that no staged title may fall through to the
generic "nobody has looked at this yet" reason.

---

## A staged game's icon can be the WRONG game's artwork, and every structural check passes (2026-08-30)

Three titles in `Games-Library` drew their desktop icon from the wrong file.
Found on `.143`/`.145` by reading the agent's own log lines — `GAMESYNC` prints
`<Title>: desktop shortcut -> <target> (icon: <path>)` for every shortcut it
creates, which is the only place the resolved icon is ever stated:

| title | `launch.txt` said | should be | what the desktop showed |
|---|---|---|---|
| CounterStrike16 | `hl.exe` | `Counter-Strike.exe` | the **Half-Life lambda** |
| SystemShock2 | `clokspl.exe` | `shock2.exe` | a generic stub icon |
| RedFaction | `UpdateLauncher.exe` | `RedFaction.exe` | a generic stub icon |

**Every one of these is silent by construction.** The shortcut exists, it
launches the right game, and it merely wears the wrong badge — so nothing logs
a warning, `state: done, failed_files: 0` is truthful, and a process list or a
`dir` cannot tell you. `hl.exe` is the nastiest of the three because it *is* the
engine Counter-Strike runs on, so the field reads as obviously correct to anyone
reasoning about the tree instead of looking at the screen.

**"Does the icon file have an icon?" is NOT the check.** That was the first
instinct and it is wrong: parsing the PE resource directory shows `clokspl.exe`
(the SafeDisc splash loader) and `UpdateLauncher.exe` (the patcher stub) each
carry exactly **one** `RT_GROUP_ICON`, same as `shock2.exe` and
`RedFaction.exe`. They have artwork; it is just generic artwork. Structurally
all five files are identical, so no resource-level test can separate them.
`validate-staged-library.py` already fails an icon path that does not *resolve*,
and that is as far as a structural check can get.

**So the only durable answer is to pin the verified value.** Whether artwork is
the *right* artwork is a content question — the fix is
`retro-agent/tests/python/test_launch_icon_targets.py`, which asserts both
directions per title (fixed icon present, old stub absent) and skips loudly
when the share is not mounted.

**Two adjacent traps, both cost time in this pass:**

- **Explorer caches shortcut icons by path, so a corrected icon does not appear
  until Explorer restarts.** Replacing `retro_chat.exe` with a build that has a
  real icon resource changed nothing on screen; the `.lnk` kept drawing the old
  generic window. Fix: `taskkill /f /im explorer.exe`, relaunch it, then
  `C:\retro-wall\arrange_icons.exe`.
- **After an Explorer restart, the FIRST frame is a lie.** Screenshotting
  immediately gave a desktop with **34 of 73** icons and `arrange_icons.exe`
  reported "moved 34 icons" and parked a half-empty bay — indistinguishable
  from the shortcuts having been deleted. Explorer was still enumerating the
  All Users desktop. Twenty seconds later: "moved 75", full bay. **Wait for the
  count to settle before arranging, and never judge a post-restart desktop from
  the first screenshot.**

Fixed in the library, redeployed via `GAMESYNC`, and confirmed with a zoomed
screenshot on `.145` (CS badge, Red Faction emblem, SHODAN face all render).
Pushed to `.123 .124 .133 .143 .145 .171 .240`. The four Carmageddon 1 entries
remain genuinely generic — that title ships no `.ico` and its exe carries no
icon resource, so it needs artwork, not a config fix.


## A second GPU's stale OpenGL ICD registration kills GL on the card that IS driving the monitor (2026-08-29)

`.145` failed **every** OpenGL context creation, whichever DLL performed it, on
a box whose NVIDIA driver was installed and working. It read as a broken driver
and it was a **registration** problem.

`HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\OpenGLDrivers` held two
subkeys, one per adapter:

    OpenGLDrivers\Intel     Dll = ig4icd32   (Intel HD Graphics - drives nothing)
    OpenGLDrivers\RIVATNT   Dll = nvoglnt    (GeForce 8400GS - has the monitor)

**Windows enumerates those subkeys alphabetically, so `Intel` is tried first** —
and Intel's ICD cannot create a context on an NVIDIA framebuffer. The NVIDIA ICD
was present, correct and never asked.

**Diagnosis order that works**, and note the first step is the one that
misleads:
1. `VIDEODIAG` lists both adapters, which invites "it is using the wrong GPU".
   It is not — `wmic path win32_videocontroller get name,currenthorizontalresolution,configmanagererrorcode`
   showed **only** the GeForce with a live resolution and `ConfigManagerErrorCode=0`.
   The display side was correct all along.
2. `reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\OpenGLDrivers" /s`
   is where the fault actually is.
3. Confirm with the game's own log rather than a frame:
   `GL_RENDERER` / `GL_VENDOR` name the card that really answered.

**Fix:** remove the subkey belonging to the adapter that is NOT driving the
monitor. Reversible — export it first; the values here were
`Dll="ig4icd32"`, `Version=2`, `DriverVersion=1`, `Flags=3`. After removal
`ioquake3` reported `GL_RENDERER: GeForce 8400GS/PCIe/SSE2`,
`GL_VENDOR: NVIDIA Corporation`, `GL_VERSION 3.3.0`.

**Check this on any box with two display adapters** — an onboard chip plus a
card is the common case on this fleet, and the symptom (every GL title dies at
context creation) looks nothing like a registry problem.

---

## A version number does not tell you whether a client can join — connect it and look (2026-08-29)

Audited whether every fleet box's game clients can actually reach the servers on
this host. **Every marker-based rule written first was wrong, and each one
condemned healthy machines.** The corrections only came from launching the real
client at the real server:

| rule as first written | what hardware said |
|---|---|
| GoldSrc client `PatchVersion` must equal the server's | **56 false mismatches.** 1.1.2.5 and 1.1.2.7 are both protocol 48; .145's stock client logged `Connection accepted by 192.168.1.132:27018` |
| Quake III needs the retail `pak0..pak8` set | **.145 has only pak0..pak6** and was on the server as `BOX145` while the audit called it broken |
| UT99 469 = has `VulkanDrv`/`XOpenGLDrv`/`SDLDrv` | those are the **Linux server's** renderers. No Windows client has them, so all 15 UT99 installs read as 436/451. The real marker is the `OldUnreal469c.u` stamp |
| an engine identifies a game | `q3` also covers Jedi Academy and SoF2 (paks in `base/`, not `baseq3`); `unreal` covers Unreal Gold. Auditing those against our Q3/UT99 servers condemned installs that were never going to connect to them anyway |

Final state: **40 ok, 1 mismatch, 0 unknown** across 8 boxes.

**Two traps that make a live test lie, both of which nearly produced a wrong
answer here:**

* **A player at the team-select screen is connected but NOT counted by A2S.**
  The CS client was fully joined and rendering the map while the server still
  reported `players=0` for 65 seconds. "The player count did not move" is
  therefore *not* evidence of a failed connect — read the client's own console
  (`-condebug`, and note GoldSrc writes `qconsole.log` to the **game root**, not
  the mod directory).
* **A blocked dialog is indistinguishable from a refusal, from the server side.**
  UT99 sat on its "Recovery Mode" dialog and never attempted the connection at
  all; the server saw exactly what a rejected client looks like — nothing. One
  screenshot separated "refused" from "never asked".

**The one real finding: The Specialists has no working client on the fleet.**
`.145`'s `C:\Sierra\Half-Life` is the only TS install and is a **WON-era tree** —
no `steam.inf` anywhere (that file postdates Steam) and `ts/liblist.gam` declares
`hlversion "1110"`. It runs `hl.exe -game ts -window` and stays up; add
`+connect` to our protocol-48 TS server and the process is gone within 25s,
never appearing in the player list.

Tooling: `retro-agent/scripts/gamepatch/audit.py`, which reports **ok /
mismatch / unknown** and refuses to collapse the last two — an unreadable
marker is not a failing client.

---

## Two files differing only in CASE are one file on the client (2026-08-29)

The live UT99 server carries both `Botpack.u` (40 MB, matches OldUnreal's
current manifest hash) and `BotPack.u` (39 MB, matches **no** entry in the
315-row manifest). On Linux they are two files and the server has the right one
open, so it is inert there.

On any Windows client they are **one file**, and which one survives a copy is
arbitrary — the wrong one is a version mismatch at connect time, on a box that
looks correctly provisioned. The audit now flags case collisions in a UT99
`System/` directory for this reason.

---

## A root service does not see a module installed in a USER site-packages (2026-08-29)

`psycopg2` on this host lives only in `/home/voidsstr/.local/lib/python3.14/`.
The dashboard collector runs as **root**, so the article counts it was written
to publish would have rendered blank forever after deploy — and a blank there is
indistinguishable from a site that published nothing all week, which is a much
more alarming thing and would have been believed.

Caught by checking `site.getusersitepackages()` before deploying rather than
after. The fix is `apt install python3-psycopg2`. **Not** fixed by appending the
user's site-packages to `sys.path`: that has a root service import code from a
user-writable directory, which is a privilege-escalation route in exchange for a
wall decoration.

---

## Before changing a staged tree for a failure, COUNT THE BOXES (2026-08-30)

Two near-misses on the same day, in opposite directions, and both would have made
things worse:

* **Unreal Gold.** A crash on `.143` (`Critical: Failed blt: DD_OK` /
  `UD3DRenderDevice::SetTexture`) was reported against the staged
  `GameRenderDevice=D3DDrv.D3DRenderDevice`, with a suggestion to switch the
  library to a modern UE1 render device. The **same staged tree with the same
  line works on `.123` and `.145`.** Three good, one bad. The corroborating fact
  is on that box, not in the tree: **Deus Ex — a different title and a different
  engine build — reports `No fullscreen display modes found (DD_OK)` →
  `3d hardware initialization failed` → `Bound to SoftDrv.dll` on `.143` too.**
  That box's DirectDraw *mode enumeration* is broken. The agent that filed it
  retracted it themselves.
* **SiN and System Shock 2 on `.145`.** Same shape, mirror image: two unrelated
  1999–2001 engines, one box, one signature.

**The rule: one box failing where others succeed is a BOX problem. The staged
tree is the control, not the variable.** Changing what every machine receives to
rescue one degrades the working majority *and* hides the real fault so nobody
ever fixes it.

**The corollary that makes it actionable:** a per-box display-driver fault
**follows the box across titles**, so the cheap confirmation is to check a second,
unrelated engine on the same machine before touching any library file. That is
what settled both of these, and it costs one launch.

## Quake II config traps: TWO command buffers, and comments that execute (2026-08-30)

Both found on SiN (a Quake II derivative), both general to the engine family, and
both produce symptoms that point at the wrong thing.

**1. `+set x y` is the EARLY buffer; `+x y` is the LATE buffer — and `autoexec.cfg`
runs between them.** So a `+set` on the command line is applied *before*
`autoexec.cfg`, and any `set` of the same cvar inside that file **silently
overrides it**. Forcing SiN's renderer needed BOTH forms:

    sin.exe +set vid_ref soft_real +set sw_mode 6 +vid_ref soft_real

With only `+set`, `autoexec.cfg`'s own `set vid_ref "gl"` won and the game loaded
the GL renderer anyway. With only the late `+vid_ref`, it crashed *sooner* —
because the FIRST renderer load happens before the late buffer runs, on whatever
the default already was. **Each half alone still failed, at a different point.**

**The transferable diagnosis: a command-line override that appears to be ignored
is usually a config file undoing it afterwards.** Grep the file the game execs
before doubting the flag — and note the trap is sharpest when you are already
*editing* that file, because you are configuring around the very thing beating
you.

**2. A quoted string may SPAN A NEWLINE, so a comment can become executable.**
SiN's console printed `Line has unmatched quote, discarded.` twice, then
`Unknown command "I"`, `"sixty"`, `"it"`. Cause: five `//` comment lines quoted a
phrase **across a line break** — opening quote on one line, closing quote on the
next. That puts the following line's `//` *inside* a string, so the comment
marker stops working and the prose after the closing quote is executed as
commands.

It was **harmless only by luck**: every functional line sat above the damage.
**Any `set` or `bind` added below a broken pair would have been silently
swallowed** — which presents as "my config change is not taking", the exact wrong
diagnosis. Check any Quake-family `.cfg` with:

    awk '{n=gsub(/\x22/,x); if (n%2) print NR, $0}' autoexec.cfg

(written with no double quotes of its own — the first version of that very line
was itself the only unmatched-quote line left in the file, which is how easy this
is to get wrong).

---

## A 2001 OpenGL game can be killed by a MODERN driver's extension string, not by a missing feature (2026-08-29)

SiN 1.11 runs fine on a **GeForce 6800** and access-violates on a
**GeForce 8400GS** whose ForceWare reports **OpenGL 3.3**. The newer card is not
missing anything; it is offering *more*.

The engine's own log is the whole diagnosis, and the tell is where the file
**ends**:

    .143 / GeForce 6800   GL_VERSION: 2.x  -> ~2.4 KB GL_EXTENSIONS -> continues
    .145 / GeForce 8400GS GL_VERSION: 3.3.0 -> <end of file>          -> c0000005

It dies while producing or handling `GL_EXTENSIONS`, which on a GL 3.3 driver is
far longer than a Quake II-derived engine of that era was written for. **A
fixed-size extension-string buffer is the strong hypothesis — nobody has
disassembled it, so it is not a finding.**

**Why this generalises beyond one title:** the fleet keeps acquiring newer cards
for old boxes, and *every* pre-2005 OpenGL title parses that string. Expect the
same shape — an engine that works on the older card and crashes on the newer one,
with the log stopping at `GL_VERSION`. It reads like a broken install or a bad
driver; it is neither.

**Diagnostic that costs nothing:** run the engine with its logfile on and look at
the LAST LINE. Where a log stops is often more informative than what it says,
and it distinguishes this instantly from "no GL at all" or "wrong renderer".

**Attribution discipline that mattered here.** The staged tree deliberately makes
`ref_soft.dll` a copy of `ref_gl.dll` (a fullscreen fix for cards lacking
`GL_EXT_shared_texture_palette`), so the obvious suspicion was that the
substitution caused the crash. An A/B with the genuine software renderer showed
it reaching `mode 6: 1024 768 FS` and completing server init — and then dying **at
exactly the same point** once the GL renderer loaded. So the substitution is not
the cause; it only changes *where* the crash lands. **Two changes in flight at
once, and only an A/B separates "my change broke it" from "my change moved it".**

Equally important, what was **not** claimed: that this is a 1.11 regression. That
title had never been run on that box under 1.0, so there is no baseline and none
can be taken once 1.0 is replaced. "The new version broke it" is the tempting
sentence and there was no evidence for it.

---

## A private side-by-side assembly turns a missing DLL into "cannot execute the specified program" (2026-08-29)

**`CreateProcess` gle=14001 `ERROR_SXS_CANT_GEN_ACTCTX` is reported by cmd as
"The system cannot execute the specified program." — which reads like a corrupt
or wrong-architecture binary, so the instinct is to go find a different exe.**
That instinct is wrong and it is expensive.

Found on Tiberian Sun. CnCNet's `GAME.EXE` carries an embedded `RT_MANIFEST`
declaring a dependency on a **private** side-by-side assembly named `BLOWFISH`:

    <dependency><dependentAssembly>
      <assemblyIdentity type="win32" name="BLOWFISH" version="1.0.0.0"/>
    </dependentAssembly></dependency>

The tree's own 1999 `BLOWFISH.DLL` has **no resource directory at all**, so no
assembly manifest, so activation-context generation fails and the process dies
**before a single instruction runs**. CnCNet ships the same DLL with an
`RT_MANIFEST` added (identity `BLOWFISH 1.0.0.0` + reg-free COM for CLSID
`{1440AD10-6AA8-11D1-B6F9-00A024DDAFD1}`). Swap the exe alone and nothing
happens; swap both and it runs.

**Two general lessons:**
* **When cmd hands you a sentence instead of a number, get the number.** A
  three-line `CreateProcess` probe returned 14001 and named the problem in one
  shot, after the sentence had sent the investigation off looking for a better
  binary. `start ""` is worse still — it is fire-and-forget and discards the
  exit code entirely.
* **Check for `RT_MANIFEST` when a modern-ish rebuild of an old game refuses to
  start.** Parsing the PE resource directory is cheap, and "the exe declares a
  dependency the tree cannot satisfy" is invisible from every other angle.

Related and distinct: an INI the patch expects and the tree does not ship can
produce a plain `0xC0000005`. The same CnCNet patch replaces the game's
hardcoded 640/480 constants with reads of `SUN.INI [Video] ScreenWidth/Height`.
Those globals live in `.bss`, so with **no `SUN.INI` they are zero**; the surface
allocator has an explicit "if width<=0 or height<=0, skip" guard, skips creating
the HiddenSurface, and the game then makes a virtual call through the NULL
pointer. **A patch can introduce a hard dependency on a config file that never
existed before** — and the crash looks like bad game data, not a missing INI.

## An era patch can remove a CD check outright — look on your own shelf before concluding it is uncrackable (2026-08-29)

SiN Gold reached its main menu on every fleet box and **could not start a game**:
`sin.exe +map bank` raised "You must have the Sin CD in the drive to play." A
whole elimination pass had already ruled out the volume label, a marker file, the
registry path, and **mounting the user's own disc image as a genuine
`DRIVE_CDROM`** (657 MB and a mounter dependency for no behaviour change).

The answer was the vendor's own **official 1.11 patch**, which simply removed the
check: the string is in the 1.0 binary and **in no form** in 1.11's. No crack was
involved, needed or wanted. And the patch was never on the internet for us — it
was **already on the user's own share**, inside a licensed disc-preservation
archive that an earlier note had flagged as "the next step" for an unrelated
reason.

**Three transferable points:**
* **A 1990s copy-protection check is a version-dependent behaviour, not a law of
  the title.** Before concluding a check cannot be satisfied, look for the last
  official patch. Era patches routinely relaxed them.
* **Search the user's own media before the internet.** Ours held it, and the
  web routes (ModDB, FilePlanet, archive.org) all refuse scripted fetches, so the
  patch had been written off as "needs a human with a browser".
* **Pick a discriminator string that only appears in the failure path.**
  `"No CD in player."` exists in *both* binaries — it is the audio-CD track
  player — and using it as the check would have reported the patch as not
  applied. `"CD in the drive"` is the one that discriminates.

## UT99: a 436 client DOES join a 469 server — the join is a version handshake with a floor of 432 (2026-08-29)

**"A retail 436 client cannot join a 469 server at all" is FALSE.** That single
sentence sat in three of our documents and was the stated reason three pre-SSE2
boxes (.124, .133, .143 — all `0xC000001D STATUS_ILLEGAL_INSTRUCTION` on 469e)
could have no UT99 at all. It made the only apparent options a second dedicated
server or a fleet-wide downgrade. Neither was needed.

Established three independent ways:
* the 469e engine's own `UEngine::GetMinNetVersion()` is literally
  `mov eax,0x1b0; ret` = **432**;
* the live server ini sets `MinClientVersion=432`, no ACE, `MD5Enable` absent;
* a live join, with the server log reading `HELLO ... VER=436` → `Accepted` →
  `Join succeeded`.

All eight shared `ServerPackages` also carry **byte-identical GUIDs** across the
436 and 469e trees, *including* the three whose contents changed — OldUnreal
preserved them deliberately.

**The lesson is about the shape of the error, not about UT99.** A blocking
premise that everyone repeats, that nobody has measured, and that determines the
whole solution space is the most expensive kind of wrong thing to have in a
document. **When a constraint is doing that much load-bearing work, measure it
before you design around it** — here it took one `objdump`, one `grep` of a
config, and one join.

Two smaller corrections that travelled with it, both the same failure of
checking: the affected-box list said ".133 and .143" when **.124 was affected
too**, and "no 436 CLIENT media has been found" when a complete pre-installed 436
GOTY tree was **on the same share the whole time**.

Also worth keeping, on why a runtime capability check does not save you: 436's
`Galaxy.dll` *does* contain real SSE1, but it is runtime-gated on `GIsKatmai`
imported from `Core.dll`. 469e's problem is that it puts SSE2 **in the EXE
itself** — measured: 69 `movdqa` / 25 `movapd` / 44 `movsd` in
`UnrealTournament.exe` and 6,304 `movdqa` in `Engine.dll`, against **zero** in
every 436 module — so it faults before any check can run.

---

## GAMESYNC skips a staged file whose size is unchanged (2026-08-29)

`gs_copy_file` treats a destination file of the **same size** as already up to
date — it compares neither content nor mtime. So **editing a staged file without
changing its length never reaches any box that already has the old one**, and
GAMESYNC still reports success.

Caught on `Descent1\DESCENT.CFG`: the box had 228 bytes with
`DigiDeviceID=0xFFFFFFFF` and the share had 228 bytes with `DigiDeviceID=0x0`.
The sync ran clean and the box kept the broken file.

This is a *second*, distinct trap alongside the known "GAMESYNC never deletes".
Same symptom — library changed, sync says done, box unchanged — different cause:

| trap | trigger | workaround |
|---|---|---|
| never deletes | file removed from the library | overwrite it with a pointer comment (also changes its size) |
| same-size skip | file **edited** to the same length | make the length change, or rename the file |

Config edits are exactly the dangerous case, because the useful ones are
same-length: `0`→`1`, a hex value edited in place, `yes`→`no`. (`ipx=false` →
`ipx=true` shrinks by one byte and is safe by luck, not design.) After any
small-file staged fix, confirm the **size on the box** matches the library
rather than trusting the sync's "done".

## A filename with PARENTHESES cannot be launched through the agent (2026-08-29)

    EXEC cmd /c start "" /D "..." "...\Host Descent (LAN).bat"
      -> 'C:\Games\Descent1\Host' is not recognized

**Mechanism (two layers of cmd, not one).** The agent already runs
`cmd.exe /c <command>`; our `cmd /c start` adds a **second** layer. cmd's
quote-stripping across those two layers loses the quotes, so the path splits at
the first space. **Plain spaces are fine** — `Launch Red Alert 2.bat` works —
it is specifically the parentheses. The 8.3 name works as a fallback
(`HOSTDE~1.BAT`, from `dir /x`).

**Why it survived review: a desktop `.lnk` is completely unaffected.** The file
launches perfectly for a person double-clicking it and fails only for
automation, which makes the affected launchers **unverifiable rather than
obviously broken** — the worst shape a defect can take on this fleet, because
every one of our verification passes is automated.

**This is the SECOND time this character has cost time here.** `onboard.cmd`
had the same class of failure on game NAMEs like `(BC Romania)` and
`(fleet build)`, where the `)` in an expanded variable closed a `( ... )` block
early and cmd aborted with `- was unexpected at this time`, leaving onboarding
silently unfinished — no theme, no `Onboarded` flag. That was fixed per-script.

**It is now a REQUIRED rule in the retro-agent CLAUDE.md instead:** any filename
this project GENERATES — a launcher `.bat`, a shortcut target, a `launch.txt`
path — must avoid `(` and `)`. Use a dash (`Host Redneck Rampage - LAN.bat`).
Display names in `launch.txt` may keep parentheses; that column is a label, not
a path. Nine staged launchers carried them.

**Corollary, same family:** `taskkill /f /im "Descent 3.exe"` needs its quotes —
**without them it silently kills nothing**, after which the previous game is
still on screen and the next screenshot is attributed to the wrong title. That
one cost a lost Tiberian Sun result.

---

## A shared CD serial lets only ONE machine on the fleet into a LAN game (2026-08-29)

Red Alert 2 / Yuri's Revenge refuse a second machine's LAN join with

    "There is already a player with your serial# in that game."

Westwood reads a **per-installation** serial from
`HKLM\SOFTWARE\Westwood\<Red Alert 2|Yuri's Revenge>\Serial` (string 34326
`Serial` sits immediately before 34327 `SOFTWARE\Westwood\Yuri's Revenge` in
`gamemd.exe`; ids `TXT_SERIAL_DUP` / `TXT_SERIALDUP`). The staged `install.reg`
wrote `InstallPath` and `Version` but **no Serial**, so every box read the same
absent value — and **only one machine on the entire fleet could ever be in an
RA2 LAN game.**

**The general lesson, which is bigger than RA2.** Our staged-games model copies
a tree *byte-identically* to every machine. That is exactly right for content
and exactly WRONG for anything that must be **unique per installation** — a
network serial, a machine GUID, a player id. Such a value cannot live in
`install.reg`, because install.reg is the thing being copied identically; it has
to be **generated on the box at first launch** and then left alone. The fix
therefore lives in the title's `Play/Launch .bat`:

    where reg.exe >nul 2>&1 && (
      reg query "HKLM\SOFTWARE\Westwood\%%~K" /v Serial >nul 2>&1 || (
        reg add "HKLM\SOFTWARE\Westwood\%%~K" /v Serial /t REG_SZ ^
            /d 1%%RANDOM%%%%RANDOM%%%%RANDOM%%00 /f >nul 2>&1
      )
    )

written **only if absent**, so it is stable across relaunches and across
redeploys. `reg.exe` does not exist on Win9x, hence the `where` gate.

**Worth auditing every other staged multiplayer title for the same shape** — any
game that identifies an installation rather than a player will have it.

**Proven on .123 + .240:** identical serial → join refused; distinct serials →
host on one box, join from the other, both in the same match at fullscreen
1024x768.

**Related trap in the same tree: `RedAlert2\wsock32.dll` is NOT IPXWrapper and
must not be replaced with it.** At 49,664 bytes (md5
`a195155a1a31995e1eb685854acac3dc`) it is a working IPX-over-UDP LAN shim of the
CnCNet pattern — it forwards nearly all `wsock32` ordinals to `ws2_32` but
implements `bind`/`getsockopt`/`htonl`/`htons`/`ntohl`/`ntohs`/`recvfrom`/
`sendto`/`setsockopt`/`socket` itself. `Carmageddon2` carries a *real*
IPXWrapper of a similar size, which is what makes the two easy to confuse.

**And do not trust A2S for liveness on our GoldSrc servers.** `A2S_INFO`
reported `players=0` on both `:27015` and `:27018` **while two real clients were
playing** — clients arrive through the `:27015` proxy, so hlds logs them as
`192.168.1.132` and the A2S count does not reflect them. Use the hlds log or
rcon `status`. (Separately: on the Quake family and CS, a player line with
**ping 0 is a bot** — the Q3 server runs `bot_minplayers 4`.)

---

## Windows 7's GameUXShim hangs old games FOREVER - process alive, zero CPU, no window (2026-08-29)

On **.246** (Win7 6.1.7600) several staged titles "launched" and then did
nothing at all. They were not crashing: Windows 7 attaches an AppCompat shim,
**GameUXShim** (`gameux.dll`, invoked as
`rundll32.exe ...,GameUXShim {86fbe0c5-...};<exe>;<pid>`), to old game
executables, and the game **blocks forever waiting on it**.

**Signature - learn this, it is unlike any other failure:**
- process ALIVE, **1 thread**, and **zero CPU accumulation** (it never runs)
- `WINLIST` empty - no window is ever created
- a `rundll32.exe` sibling process
- `tasklist /m` on the hung game lists only `ntdll`, `kernel32` and
  **`apphelp` / `AcGenral` / `AcXtrnal`** - **none of the game's own DLLs**,
  because it never reaches its entry code

Confirmed victims on .246: **Quake II and StarCraft**. It would present as a
different mystery for every title it touches.

**Fix - instant, no reboot, Win7+ only (does not apply to XP):**

    reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\AppCompat" \
        /v DisableEngine /t REG_DWORD /d 1 /f

The obvious objection is that this also disables `AppCompatFlags\Layers`, and
some titles carry a deliberate layer - StarCraft has
`~ WINXPSP3 DISABLEDWM 256COLOR`. That was **A/B tested rather than assumed**:
with the engine ON, StarCraft hangs entirely; with it OFF, StarCraft runs. So
disabling is strictly better here and there is no trade-off to weigh.

**Two more Win7-only items from the same box:**
- The firewall's **Domain profile** was still ON after the Standard profile was
  disabled - on Win7 use `netsh advfirewall set allprofiles state off`, not the
  XP `netsh firewall` syntax.
- **Suppress AutoPlay** (`NoDriveTypeAutoRun`=255 under HKCU+HKLM
  `Policies\Explorer`): mounting a game ISO throws a modal AutoPlay window over
  the running game. This matters now that disc-gated titles mount their own
  images at launch.

**Related, and a correction to an earlier conclusion in this log:** SiN Gold's
staged binaries are VS2015 / PE subsystem 6.0 builds, which XP's loader refuses
outright - but they **do not work on Win7 either**. On .246 `sin.exe` starts and
**exits immediately with RC=0**, no window, no process, and **no crash record in
the Application event log** - a clean voluntary exit, tested plain, with
`+set vid_ref soft +set vid_fullscreen 0`, and with the AppCompat engine both ON
and OFF, against intact data (`base\pak0.sin` 569 MB). So it is not a
wrong-target binary to be kept as a Win7 variant; it is simply broken, and the
title must be re-staged from the period ISO.

The bounding scan is worth copying: every `.exe`/`.dll` in all 29 staged titles
was checked for PE subsystem >= 6.0, and **SiNGold is the only game affected**
(the sole other hit, `UnrealTournament/System/magick.exe`, is an ImageMagick
helper on no launch path). A bounded class beats a fixed instance.

---

## On XP, an UNSIGNED driver can never win on merit — `DriverSigningPolicy=Ignore` suppresses the dialog, NOT the rank (2026-08-29)

Root-caused on **.124** (freshly PXE-imaged Pentium III 845 MHz, GeForce2 GTS
`PCI\VEN_10DE&DEV_0150`) after the user reported "the GeForce 2 GTS and Sound
Blaster 16 drivers are not installed". They were installed — with *Microsoft's*
in-box drivers, at 800x600 in 16-bit colour, reporting **status OK and problem
code 0**, while ForceWare 71.89 sat unused in `C:\D\G005` the whole time.

**This is a whole class of silent image failure, not one card.** Read from the
box's own `C:\WINDOWS\setupapi.log`, there are two independent layers and
fixing either alone changes nothing:

**1. The driver was never a candidate.** `winnt.sif` carries only the SHORT
early `OemPnPDriversPath` (LAN + chipset), because the full 493-directory list
is 3450 chars and broke the answer file. Everything else waits for `DevicePath`,
which `cmdlines.txt` writes at **T-12 — after GUI setup has already installed
the devices**. The log proves it: exactly **six** `Found ... in C:\D\` lines in
the whole install, and every one names an `L` (LAN) or `C` (chipset) directory.
Not one `G`, `H`, `I`, `M`, `N`, `S` or `T`. Graphics, sound, monitor and
mass-storage were copied to disk, indexed (`Modified INF cache "C:\D\G005\
INFCACHE.1"`), and never consulted. The comment in `inject-drivers.sh` saying
graphics and sound "can wait for DevicePath" was the bug.

**2. Even a VISIBLE unsigned INF loses.** XP adds **+0x8000** to the rank of an
untrusted driver node:

```
#I087 Driver node not trusted, rank changed from 0x00002000 to 0x0000a000.
```

so it can never beat a trusted in-box match — XP's own `nv4_disp.inf` scored
`0x00002001`. `DriverSigningPolicy=Ignore` only suppresses the *warning dialog*.
Every DriverPacks INF that was **edited or renamed** (`nv4_disp2.inf`,
`nv4_disp3.inf`, the `_go` mobile INFs) has lost its catalog and is untrusted by
construction. The counter-example in the same log proves the rule rather than
breaking it: the NIC *did* get a DriverPacks driver, because
`C:\D\L025\e100b325.inf` is DriverPacks' **unmodified** copy of Intel's INF
and still validates — it scored `0x00000001` with no penalty and won.

> **Rule:** a device Windows can serve *badly* by itself never sees our better
> driver, ends at problem code 0, and nothing anywhere flags it. The ONLY way to
> put an unsigned driver on XP over a working in-box one is an explicit **forced**
> install (`UpdateDriverForPlugAndPlayDevices` + `INSTALLFLAG_FORCE`), which does
> not consult the ranking at all. Making the driver *visible* to PnP is not enough.

**The second-order bug this caused.** `gs_reclaim_drivers()` deleted `C:\D` once
no device carried a problem code — reading "no problem code" as "setup is
finished with the drivers". On .124 that removed 2.4 GB of NVIDIA drivers from
the machine that needed them: `dir C:\D` returns *File Not Found* while
`DevicePath` still lists all 493 directories. **Neither the right driver nor the
payload to fix itself.**

**Fixed in agent 1.59.0.** The image now ships an explicit
`$OEM$\$1\D\PREFER.TXT` (`<hardware id>\t<INF>`, generated by `stage-oem.sh`
from `scripts/pxe/driver-prefs.txt`), the agent force-installs it at first logon
**before** reclaiming, and the reclaim refuses while any preference that applies
to *this* machine is unsatisfied. Preferences for hardware the box does not have
never block, or the list would refill the 6 GB Gateway the reclaim exists for.
Logic in `agent/shared/drvprefs.h`; tests `tests/native/test_driver_prefs.c` and
`tests/test_pxe_drivers.py`.

**Do not let a heuristic choose the INF.** Three directories in that image ship
an INF naming `DEV_0150`, and the first one a search finds is
`G003\nv4_go.inf` — **ForceWare 270.61 MOBILE, a 2011 driver for a 2000 card**.
`gs_find_inf_for()` would have picked it. Name the build (the preference file
matches on `DriverVer 7.1.8.9` = 71.89).

**Verified on hardware, not inferred:** `DRVUPDATE PCI\VEN_10DE&DEV_0150
C:\D\G005\nv4_disp.inf` on .124 → `OK installed ... (reboot required)`, and
`wmic path win32_videocontroller` then reports **6.14.10.7189** where it had read
6.14.10.5673.

**And the honest half: the Sound Blaster needed nothing.** The card is an ISA
**PnP** Creative **AWE64** (`ISAPNP\CTL00E4_DEV0000/0001/0002`, compatible ids
`*CTL0045` and `*CTL0022`), correctly driven by XP's own `wdma_ctl.inf` /
`CTLSB16.SYS`; all three functions installed cleanly. A grep of **every INF in
the whole staged driver payload** for `CTL00E4`/`CTL0045`/`CTL0022` returns
**zero hits** — DriverPacks Sound A/B is PCI/HDA-era and Creative never shipped
an XP driver for their ISA cards. There is no better driver to install, and
"our payload has nothing for it" is the right answer here, not a gap.

---

## A 1990s CD check wants a DISC IN A DRIVE - staging the disc's files into the game folder does not satisfy it (2026-08-29)

The single biggest blocker in the fleet-wide staged-games pass was not rendering,
drivers or patches: it was **CD-presence checks**. Deus Ex, Red Faction, Red
Alert 2, Soldier of Fortune and StarCraft all hit one.

The expensive way we learned the rule was StarCraft. `StarCraft.exe` opens
`\Install.exe` as a data archive and reads `rez\CDversion.txt` from it, and that
file exists in no other file on the disc - so the obvious fix is to stage the
CD's archives into the game folder. **That does not work**, and it cost 1.15 GB
per box to prove:

| box | optical drives | disc | result |
|---|---|---|---|
| .133 | present, ALL EMPTY | archive staged locally | `Data File Error` |
| .145 | four (D:-G:), ALL EMPTY | archive staged locally | `Data File Error` |
| .240 | one, **real disc MOUNTED** (Daemon Tools, vol `STARCRAFT`) | — | **both games run** |

An intermediate theory - "the check insists on a disc only when an optical drive
exists, and falls back to the local archive when none does" - was withdrawn once
.240 checked properly and found it *did* have a drive with a disc already mounted
in it from an earlier session. There is no per-box difference to explain. The
rule is one line:

> **The check wants a disc in a drive. Not a drive, and not a copy of the disc's
> data staged into the game folder.**

**Consequences for staging.** A title with a CD check cannot be made
self-contained by copying files; it needs its disc image staged alongside it and
**mounted at launch**. That is what makes a resilient mount script part of the
staged game rather than a convenience - and it must find whatever mounter the box
has: some fleet boxes have **WinCDEmu and no Daemon Tools**, so a launcher that
only knows Daemon Tools fails on them.

**Two refinements worth keeping:**
- On .240 **Brood War ran with only the STARCRAFT-labelled disc mounted**, so the
  check does not necessarily verify that the volume matches the game. A launcher
  that refuses to start unless *its own* disc is mounted is stricter than the
  game it launches - which is its own bug. Mount your own image, but fall back to
  running if another usable disc is present.
- A title with **no disc image on the share is genuinely blocked**, not merely
  unfinished. Red Faction is in that state: it stops on "Insert Red Faction
  CD #2" and no image exists to mount.

**Choosing the marker a mount script checks for: a missed mount fails loudly, a
WRONG MATCH fails silently.** `Play Descent 2.bat` used `MARKER=AUTORUN.INF` to
decide whether its disc was already mounted. **Every game CD has an
AUTORUN.INF**, so it matched a mounted *StarCraft* disc, skipped mounting its own
image, and launched Descent 2 against the wrong CD - while reporting success.
That is far worse than failing to mount, which is at least visible.

Picking a marker is not obvious, either. For StarCraft the two images share
almost everything:

    STARCRAFT.iso and BROODWAR.iso both contain:  AUTORUN.INF, INSTALL.EXE,
                                                  ISP, SETUP.EXE
    unique:                                       SC.ICO (StarCraft only)
                                                  BW.ICO (Brood War only)

so even `INSTALL.EXE` fails to separate the two games of the same title. The
recipe: **match on a file unique to that specific disc; when nothing unique
exists, match on the volume label alone** - never on a file every CD carries.

**Related failure signature, from the same pass (Red Alert 2).** `game.exe` and
`gamemd.exe` launched directly **exit with code 0 in under a second - no window,
no dialog, no crash log**. That silence is what makes a CD stage so easy to
misdiagnose; two separate theories (SafeDisc wrapping, a `-CD` switch) died on it
before the mechanism was found. The Westwood stubs `Ra2.exe`/`RA2MD.exe`
reference `GetDriveTypeA` and `GetVolumeInformationA` - **the stub IS the volume
discovery** - while `game.exe` has none. So the stub is *required*, not merely
sufficient, and no command-line switch substitutes for it.

---

## An SSE-less CPU cannot run our MesaFX ICD either — `-mfpmath=sse` is in our build flags (2026-08-29)

Found while root-causing why every OpenGL game crashed on **.143** (`1GHZ`,
GeForce 6800). The box's CPU is an **AMD Athlon "K75" Slot A, 1000 MHz**
(CPUID sig `0x00000622`, `AuthenticAMD`), and it has **no SSE at all**:
`MMX=1 FXSR=1 SSE=0 SSE2=0 3DNow=1`, `IsProcessorFeaturePresent(PF_XMMI)=0`.
SSE arrived with the Athlon XP; this chip predates it.

NVIDIA's ForceWare 93.71 ICD uses SSE unconditionally, so it faults instantly:
Dr Watson logs `Exception number: c000001d (illegal instruction)` in
`function: nvoglnt`, disassembling to `cvtsi2ss xmm0, dword ptr [nvoglnt+...]`.
Static comparison of the two ICDs on the share is unambiguous —
**93.71**: 27 `cvtsi2ss`, 68 `comiss`, 52 `ucomiss`, 1003 `movss`;
**71.89**: 0, 0, 0, 130. Crashers logged: ioquake3, quake3, GLQUAKE, quake2,
SoF.

**The part that matters for OUR lane.** The same Dr Watson history shows this box
crashing the same way back on 7/19–7/21 while it was running the **3dfx/Voodoo5
stack**, faulting in `glide3x` and `OPENGL32!glClientActiveTextureARB`. So this
is a property of the CPU, not of any one vendor's driver — and **our clean-room
MesaFX ICD is built with `-march=pentium3 -mtune=pentium3 -mfpmath=sse`** (the
documented flags in CLAUDE.md's Driver Stack Map). `-mfpmath=sse` makes gcc emit
SSE for **ordinary float math throughout the ICD**, not merely in a few
intrinsics — so on any pre-Athlon-XP CPU our own ICD will die exactly the way
NVIDIA's does.

**Consequence:** if a Voodoo card ever goes back into an SSE-less box, our driver
will appear "broken" for a reason that has nothing to do with the driver.
Measured on our *shipped artifacts* (disassembled, not inferred from flags):

| artifact | SSE instructions | of which `cvtsi2ss` |
|---|---|---|
| `opengl32_retail.dll` (our MesaFX ICD) | **54,388** | 2,783 |
| `glide3x_cvg.dll` (our Voodoo 2 Glide) | **2,840** | — |

`cvtsi2ss` is the exact opcode the Dr Watson trace names, so on an SSE-less part
both of our binaries fault **immediately**, not marginally.

**`-mfpmath=387` ALONE DOES NOT FIX IT.** `-march=pentium3` by itself declares
SSE available, so gcc keeps emitting it — auto-vectorisation is on at `-O2` in
gcc 12+, and inlined memcpy/float conversions use it too; `-mfpmath=387` only
redirects *scalar* FP math. Measured on float-heavy test code with our toolchain:

| flags | SSE instructions emitted |
|---|---|
| `-march=pentium3 -mfpmath=sse` | 11 |
| `-march=pentium3 -mfpmath=387` | 4 — **still faults** |
| `-march=i686 -mfpmath=387` | 0 |
| `-march=athlon -mfpmath=387` | 0 |

**You must lower `-march` as well.** For an SSE-less Athlon (K75) prefer
**`-march=athlon -mfpmath=387`** over i686: same zero SSE, but it keeps MMX and
3DNow!, which that CPU has. The flags live in `voodoo-cleanroom/build-stack.sh`
(`GLIDEOPT`, `GLIDEOPT_CVG`) and `build-mesafx-retail.sh` (`CPU=`); `-march` and
`-mtune` are now split in the ICD build, so a K75 lane is a two-variable change
rather than a fork.

Diagnose with a CPUID probe before blaming the ICD.

**Method worth reusing:** `Documents and Settings\All Users\Application Data\
Microsoft\Dr Watson\drwtsn32.log` retains a long crash history with the
faulting module and the disassembled instruction. Parsing the *whole* file dated
the fault to 19 July and disproved the initial "the 08/27 driver install broke
it" theory.

---

## `VIDEODIAG.adapters[0]` reports registry keys, not live devices — a stale "Standard VGA" key makes a healthy box look driverless (2026-08-29)

On **.246** (Win7, ADMIN-PC) `VIDEODIAG` reported the adapter as **"Standard VGA
Graphics Adapter"**, and this was written into the fleet task sheet as "NO VIDEO
DRIVER INSTALLED — 3D games cannot work". **It was wrong.** The box has a working
**AMD Radeon HD 5450** (`PCI\VEN_1002&DEV_68F9`, Catalyst 15.7.1 /
15.200.1062.1004, Status=OK) driving 1920x1080, with the full OpenGL runtime
(`atioglxx.dll`, 25.3 MB) installed.

Cause: `adapters[]` enumerates **display-class registry keys**, not bound
devices. Index `0000` was a leftover `display.inf` key (hardware id
`pci\cc_0300`) with no device attached; the real AMD adapter was at `0001`. The
**`display` block** in the same response was truthful all along
(`driver_desc: AMD Radeon HD 5450`, 1920x1080x32@60).

**Never conclude "no driver" from `adapters[0]`.** Corroborate with
`wmic path win32_videocontroller get name,pnpdeviceid,driverversion,status`
(live devices only) plus a desktop screenshot at a real resolution.

Two related blind spots, so absence is never evidence here:
- **`PCISCAN` returns `pci_display_devices: []` on Windows 7** — it walks the
  Win9x/XP `Enum\PCI` layout, which Win7 does not populate the same way.
- A **Voodoo 2 is `Class=MEDIA`**, so it never appears in any display
  enumeration at all (this is why .171's Voodoo 2 was repeatedly "missing").

Cost: a fabricated blocking task ("fix the video driver first, may need a
reboot") on a box that needed neither, plus the risk of a reboot request going
to the user for no reason.

---

## F5 on the XP desktop re-flows every icon into auto-arrange and destroys the icon bay (2026-08-29)

On `NSC-B20C188E96D` (**.123**) the Recycle Bin was hidden to meet the "only
staged-game icons plus Retro Agent and Retro Chat" desktop standard:

```
reg add "HKCU\...\Explorer\HideDesktopIcons\NewStartPanel"  /v {645FF040-5081-101B-9F08-00AA002F954E} /t REG_DWORD /d 1 /f
reg add "HKCU\...\Explorer\HideDesktopIcons\ClassicStartMenu" /v {645FF040-...} /t REG_DWORD /d 1 /f
```

The registry half is correct and the Recycle Bin does disappear. **The mistake was
refreshing the shell with a desktop click + `UIKEY F5`.** That refresh makes
explorer re-flow *every* icon into auto-arrange columns starting at x=0,y=0 — all
32 shortcuts marched up the left edge, on top of the wallpaper's "GAME LIBRARY"
header and outside the bay entirely. The `LVM_SETITEMPOSITION` placements that
`gamesync.c:gs_arrange_icons()` had just made were gone.

- **Refresh with `SHChangeNotify(SHCNE_ASSOCCHANGED, ...)`, never F5**, when you
  change a desktop-icon registry value. (This is exactly why the hide-Recycle-Bin
  helper written the same day calls SHChangeNotify and avoids both F5 and
  `taskkill explorer` — on XP explorer does not come back from a `taskkill /f`.)
- **If you have already pressed F5, the repair is `GAMESYNC RESET` + `GAMESYNC START`.**
  It re-runs `gs_arrange_icons()` at the end of the pass, and because
  `gs_copy_file()` treats an identical-sized destination as done, a fully-synced
  20 GB library re-verifies in ~20-35 s rather than re-copying. Cheap enough to
  use as the standard "put the icons back" lever.
- Related: the arrangement is **not** perfectly dense. Explorer will not stack two
  icons on one cell, so a slot or two ends up skipped and the tail icons shift.
  All icons still land inside the bay on bay cells; this is cosmetic, not drift
  between `icon_bay.json` and `gs_icon_bay()`.

## On Windows 7 the agent's XP-era Themes-disable strips Aero AND silently loses the retro wallpaper (2026-08-29)

`ADMIN-PC` (**.246**, Win7 Pro RTM 6.1.7600, Sandy Bridge, AMD HD 5450) had an
**empty** `HKCU\Control Panel\Desktop /v Wallpaper` even though `agent.log` said
the work had been done:

```
[09:15:44] retrowall: Themes service set to Disabled
[09:15:45] retrowall: wallpaper set to C:\retro-wall\retrowall_1920x1080.bmp (screen 1920x1080)
```

Both lines are true and the second one still ends up with nothing set. On XP the
Themes service only paints Luna, so stopping it is exactly right. **On Win7 that
service owns wallpaper application**, so `SystemParametersInfoA(SPI_SETDESKWALLPAPER)`
returns success into the void: the value does not persist, and Aero is stripped
as collateral. With `sc config Themes start= auto` + `sc start Themes` the very
same call sticks first time (`SPI_result=True`, value reads back).

Cause: `agent/src/retrowall.c:apply_hacker_theme()` calls `stop_and_disable_themes()`
**unconditionally — there is no OS-version gate**, and no registry off-switch.
So this is not a one-time mess to clean up: **every agent start re-disables Themes**,
and the wallpaper goes again on the next reboot. The durable fix is to gate that
call (and the `SetSystemVisualStyle(classic)` next to it) to pre-NT6 only.

Two traps while fixing it by hand:
- **Do not "just restart the agent" to re-apply the wallpaper** — that re-runs
  retrowall and re-disables Themes, undoing the fix you just made. Set it with a
  direct `SPI_SETDESKWALLPAPER` call instead.
- Win7 RTM ships **PowerShell 2.0**: `Get-ChildItem -File` does not exist there
  (`ParameterBindingException`), and the failure is easy to miss because the
  CLIXML error stream interleaves with good output and every size sums to 0.
  Use `| Where-Object {-not $_.PSIsContainer}`.

Related: the desktop icon bay is **left-hand** in the current wallpaper
(`_desktop/icon_bay.json`, 1920x1080 -> x=34,y=66, 8x12). "Icons bottom-right" is
the *old* `arrange_icons.exe` behaviour that `gamesync.c:gs_icon_bay()` deliberately
replaced — see its comment about the art and the icons sitting on top of each other.

---


## A driver INF with no binaries hangs DRVUPDATE on an invisible "Files Needed" dialog (2026-08-29)

`DRVUPDATE PCI\VEN_1002&DEV_9515` on **.123** (NSC-B20C188E96D, Radeon HD 3850 AGP)
returned nothing at all: the agent logged `DRVUPDATE ... -> C:\D\G001\CX137529.inf`
and then no `OK installed` and no `install failed`, ever. The command simply never
completed and the box sat with no display driver at 640x480 for hours.

Cause: `UpdateDriverForPlugAndPlayDevicesA` was called with an INF whose payload was
missing, so SetupAPI put a modal **"Files Needed - the file 'ati2mtag.sys' ... is
needed"** dialog on the console session and waited. Nothing in the log says so;
`WINLIST` is the only thing that shows it. **When a DRVUPDATE goes quiet, run
`WINLIST` before assuming it is slow** - a `#32770` window named "Files Needed" or
"Hardware Installation" means it is blocked on a click, not working.

Two separate blockers in one install, both invisible from the log:
- **Files Needed** - missing payload (below).
- **Hardware Installation** ("has not passed Windows Logo testing") - a
  non-WHQL/beta driver. Setting `HKLM\SOFTWARE\Microsoft\Driver Signing\Policy`
  to `00` did **not** suppress it; the dialog still appeared and had to be clicked
  ("Continue Anyway"). Budget a `WINLIST` + `UICLICK` pass for any beta driver.

Root cause of the missing payload: **the PXE image's ATI display-driver directory
`$OEM$\$1\D\G001` contains INF+CAT only** (4 INFs, 2 CATs, 762 KB total, no
`B*\` payload directory). `CX137529.inf` correctly names
`"ATI Radeon HD 3850 AGP" = ati2mtag_RV630, PCI\VEN_1002&DEV_9515` and is a real
Windows XP INF (Catalyst 12.4, 8.961.0.0000) - the machine note that it "may be
Vista/7-only" was wrong - but `[SourceDisksNames.x86] 1 = ...,.\B136646` points at a
directory that is not in the image. Any XP box with an ATI card imaged from this
source will hang the same way. **This is a share-side gap, not a per-box one, and it
is still open.**

Fix used on .123: extracted `Packages/Drivers/Display/XP_INF` (INF + `B156345\`,
33 files, 27 MB) from
`Files/Drivers/ATI/WinXP/Radeon/AMD_Catalyst_13.4_Legacy_Beta_WinXP.exe` - the
**legacy** branch is the right one for HD 2000/3000/4000, and 13.4 (8.970.100.0) is
newer than the image's 12.4 - staged it on the share as
`Files/Drivers/ATI/WinXP/Radeon/Catalyst134-Legacy-XP-Display/`, copied it to
`C:\D\G006\` and ran `DRVUPDATE PCI\VEN_1002&DEV_9515 C:\D\G006\CX156444.inf`.
Result: `ati2dvag.dll` + `ati3duag.dll` + `atioglxx.dll` in system32,
`ati2mtag.sys` in drivers, `OpenGLDrivers\ati2dvag -> atioglxx.dll` registered.

Note `ATI_Catalyst_14.4_XP.exe` on the share is the wrong package for this card -
14.4 is the HD 5000+ XP branch; the HD 2000/3000/4000 line went legacy at 13.x.

## The fleet wallpaper only applies at agent start, so a resolution change needs a RESTART (2026-08-29)

`apply_fleet_wallpaper()` lives in `retrowall_apply_startup()` and runs **once, from
the retrowall thread at agent start**. `gs_arrange_icons()` runs from `gs_run()`, at
the end of a GAMESYNC. So after changing the screen resolution, neither happens on
its own: on .123 the box booted at 800x600, took `retrowall_800x600.bmp`, and kept
it after being moved to 1024x768.

Order that works: set the mode, `RESTART` the agent (wallpaper follows the new
screen, ~40s after relaunch - wait for the `retrowall: wallpaper set to ...` log
line, not just for the port to reopen), then `GAMESYNC RESET` + `START` to
re-arrange the icons for the new bay geometry.

Also: **the icon bay must have at least as many slots as there are icons, or the
desktop listview scrolls and every icon renders one bay-offset too high.** 32
shortcuts + Recycle Bin = 33 icons; at 1024x768 the bay is 4x8 = 32 slots, one short,
and the whole grid sat ~63px above its drawn cells. At 1920x1080 it is 8x12 = 96 and
the icons land in their cells exactly. Slots per resolution follow
`gs_icon_bay()` / `gen_retro_wall.py:icon_bay()`: `cols = (w*0.34)/76`,
`rows = (h - max(18,h*0.03) - 34 - 24)/80`.

Worth knowing: the current bay is **top-left by design** ("with the grain" of the
shell, per `gen_retro_wall.py:icon_bay()`), superseding the older bottom-right well
that `arrange_icons.exe` used. Instructions that still say "bottom-right" are stale.

## The agent installs `RetroWallRotate` in HKCU but deletes it from HKLM (2026-08-29)

`retrowall.c:stop_wallpaper_rotation()` kills `rotate_wall.exe` and then tries to
remove the Run key that restarts it — but it opens **HKEY_LOCAL_MACHINE**
`Software\Microsoft\Windows\CurrentVersion\Run`, while step 3 of
`retrowall_apply_startup()` writes that value with `hkcu_set_sz(RUN_KEY, ...)`, i.e.
into **HKCU**. The value is therefore never deleted, and the legacy rotator is
relaunched at every logon on any box that ever had the rotation staged.

It still *looks* fixed in the log: `n++` runs unconditionally after the taskkill, so
`"retrowall: legacy wallpaper rotation stopped"` is printed even when the
`RegDeleteValueA` failed, and the more specific `"removed the RetroWallRotate Run
key"` line — which only prints on real success — is simply absent. Grep for the
*second* line, not the first, when checking whether a box is really clean.

Seen on **.133 (P3-DUAL)** 2026-08-29: `HKCU\...\Run\RetroWallRotate =
C:\retro-wall\rotate_wall.exe 120` still present after the agent had logged the
rotation as stopped; `HKLM\...\Run` had no such value. Per-box workaround:
`reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v
RetroWallRotate /f`. Real fix: delete from HKCU (and keep the HKLM delete for older
boxes), and only count a deletion that actually succeeded.

Why it matters: the agent applies `retrowall_<W>x<H>.bmp` ~20s after boot, then kills
the rotator. The rotator started at logon on its own interval, so between those two
moments it can re-set the wallpaper to `wall0N.bmp` and the agent will not re-apply.
The fleet wallpaper then silently loses to the legacy rotation on a slow boot.

---

## Desktop icons: arrange AFTER the shell has settled, or ~8 of them land outside the bay (2026-08-29)

`gamesync.c:gs_arrange_icons()` sleeps 2000 ms after the last shortcut is written and
then makes ONE `LVM_SETITEMPOSITION` pass over the desktop listview. On **.133** that
reliably left 8 of 33 icons out of place — four in a row clipped off the top edge of
the screen above the bay, and four in a phantom fifth column beside it — while the
other 25 sat perfectly in their drawn cells. Re-running the whole provision produced
the same 8-icon displacement with a *different* set of icons, so it is a race with
explorer still creating listview items, not a bad shortcut.

Fix that worked: wait for `LVM_GETITEMCOUNT` to stop changing (4 stable reads, 250 ms
apart), then repeat the position loop ~5 times with 500 ms between passes. All 32
icons then landed in the 4x8 bay exactly. Built as
`voodoo-cleanroom`-style throwaway `arrange_bay.exe` (mingw, `-luser32`) and staged at
`C:\retro-wall\arrange_bay.exe`.

Also note the bay is **top-LEFT**, deliberately: `gen_retro_wall.py:icon_bay()` says
Windows fights attempts to move icons away from the top-left, so the wallpaper draws
the "GAME LIBRARY" panel there and the arranger matches it. The staged
`arrange_icons.exe` still parks icons bottom-RIGHT and must not be run on a box that
has a `retrowall_<W>x<H>.bmp` — `retrowall_apply_startup()` returns before reaching it,
which is the only reason the two do not fight.

The bay is exactly `cols x rows` = 4x8 = **32 slots** at 1024x768. A 33rd icon has
nowhere to go and the shell re-flows it to the top of the screen, clipped. On .133 the
33rd was the Recycle Bin; hiding it (`HideDesktopIcons\{ClassicStartMenu,NewStartPanel}
\{645FF040-5081-101B-9F08-00AA002F954E}` = 1, then `SHChangeNotify`) made 32 icons fill
32 slots exactly.

---

## "No sound" on a fresh XP image is usually the WDM audio core, not the sound card (2026-08-28)

.124 (NSC-4664F96DE08, XPSP3-FLEET image) had a Sound Blaster AWE64 whose
driver was loaded and healthy - `sc query ctlsb16` RUNNING, the devnode bound
with `ConfigFlags=0`, and its KS `#Wave` interface registered with `Linked=1`
under `DeviceClasses\{65e8773e-...}`. Yet `waveOutGetNumDevs()` returned 0,
`sndvol32` said "no active mixer devices" and `mmsys.cpl` said "No Audio
Device". Reinstalling the card driver would have fixed nothing.

The break was in XP's own WDM audio core, under
`HKLM\SYSTEM\CurrentControlSet\Enum\SW`:

- `SW\{a7c7a5b0-5af3-11d1-9ced-00a024bf0407}` ("Microsoft Kernel System Audio
  Device", **sysaudio** - the audio graph builder) had **no `Driver` and no
  `Service` value** and `ConfigFlags=0x40` (FAILEDINSTALL). Without sysaudio
  there is no wave device *at all*, whatever the card does.
- kmixer's node had `ConfigFlags=0x20` (REINSTALL) and its service was STOPPED.
- `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Drivers32` was missing
  `mixer=wdmaud.drv` and `aux=wdmaud.drv` (it had `wave` and `midi`).

Three dead ends worth remembering:

- **You cannot repair an Enum devnode with `reg add`** - the `Enum` key denies
  writes even to Administrators (`Access is denied`).
- **`rundll32 streamci.dll,StreamingDeviceSetup` does not help when the devnode
  already exists.** It only re-runs the INF's `*.Interface.Install` AddReg and
  fails in `setupapi.log` with `Error 1010: The configuration registry key is
  invalid`. It creates nodes; it does not rebind broken ones.
- **`setupapi.log` said the sysaudio install "finished successfully"** at image
  time. That line was true and stale - the node was broken afterwards. Trust
  the live `Service`/`ConfigFlags` values, not the log.

What fixed it: `tools/drvupd.c` (the retro-agent devcon replacement) rebinding
each broken node against the in-box INF, no reboot needed:

    drvupd.exe C:\WINDOWS\inf\wdmaudio.inf "SW\{A7C7A5B0-5AF3-11D1-9CED-00A024BF0407}"
    drvupd.exe C:\WINDOWS\inf\wdmaudio.inf "SW\{B7EAFDC0-A680-11D0-96D8-00AA0051E51D}"

`drvupd` returning `FAILED err=3758096907` (0xE000020B) on a node that already
has `Driver`+`Service` just means there was nothing to do - not a failure.

Two verification traps after the fix:

- **winmm caches the device list per process**, so the already-running agent
  keeps reporting `wave_out_count: 0`. `RESTART` the agent (never `QUIT`) before
  believing `AUDIOINFO`.
- **`mmsys.cpl` is single-instance**: launching it again just refocuses the
  stale window still reading "No Audio Device". Close it first.

Also: the box **dropped off the network entirely for ~6 minutes** (agent *and*
SMB) immediately after the sysaudio install landed, then came back with its
uptime intact - it had not rebooted. Wait it out rather than walking over to it.

Fleetbook: recipe `xp-no-sound-sysaudio-kmixer-devnodes-failed-install-sound-bl`.

---

## Optimising a driver: establish the regime before you optimise anything (2026-08-29)

From the Voodoo 2 ICD work on .171. Six agents produced ranked optimisation
candidates with percentage estimates; almost none survived contact with the
hardware, and the two cheap measurements below would have retired most of them
before a line was written.

- **Fit the frame-time model first.** Run the same timedemo at three
  resolutions and fit `t = a + b·pixels`. On .171: 80.5 / 57.2 / 37.2 fps at
  512×384 / 640×480 / 800×600 → **a = 2.4 ms fixed CPU, b = 5.10e-5 ms/px**.
  That says fill-rate bound, and therefore that every CPU-side micro-optimisation
  on the list was competing for at most ~14% of frame time. Worth knowing before
  ranking anything.

- **Find a switch that removes the work entirely, and measure that ceiling.**
  Two agents independently estimated +12% for routing `glTexSubImage2D` through
  the partial-download path. `gl_dynamic 0` removes those uploads completely and
  bought **+0.7%** (57.2 → 57.6). Ceiling established in one run; risky
  texture-upload surgery correctly skipped.

- **Estimates from code reading are not measurements.** `-mtune=pentium4` on the
  ICD (the box IS a Pentium 4, estimate +3%) measured **exactly neutral**.
  Meanwhile the one change that did pay — withdrawing `GL_EXT_point_parameters`,
  an extension we advertise but do not accelerate — was **+12.2%** and came from
  noticing an asymmetry in the game's own log, not from profiling.

- **A silent `LoadLibrary` failure looks like nothing.** Adding profiling
  counters introduced a 64-bit divide, which pulled in a libgcc helper, which
  added an import on `libgcc_s_dw2-1.dll` — absent on the retro boxes. Quake II
  then reported only `could not load "retrogl"` with no hint a DLL was missing.
  **Link retro-targeted DLLs with `-static-libgcc`** and check
  `objdump -p | grep "DLL Name"` after any change.

- **Five theories for the same 22 ms, all refuted on hardware** (texture
  thrashing via `gl_picmip`; the `glClientActiveTextureARB` flush; per-vertex
  texcoord submission; redundant `grTexCombine`; Mesa x86 vertex codegen). The
  profiler then showed the cost is neither the TNL pipeline (5.33 vs 5.50 ms)
  nor state setup (2 calls/frame, not thousands) nor vertex count (4728 vs 4716
  — identical). Still unattributed; recorded so nobody re-walks those five.

---

## A Voodoo 2 is invisible to every display-class check, and its XP driver installs itself dead (2026-08-28)

Preparing a Voodoo 2 (and a second card for SLI) on a fleet XP box. Three
things cost time before any hardware was even reachable:

- **`VIDEODIAG` will never show a Voodoo 2.** It is a 3D-only passthrough
  card and its INF is `Class=MEDIA`, not Display — the 2D card stays the
  display adapter. Detect it against the raw PCI enum:
  `REGREAD HKLM SYSTEM\CurrentControlSet\Enum\PCI` on NT/XP, or
  `REGREAD HKLM Enum\PCI` on 9x (**different path**).

- **`VEN_1102&DEV_0002` is a Creative SB Live!, not a Voodoo 2.** 3dfx is
  vendor `121A`; Creative is `1102`. `.240` carries two SB Live devices, so a
  match on `DEV_0002` alone reports a Voodoo 2 that is not in the machine.
  Locked in by `retro-agent/tests/python/test_voodoo2_install.py`.

- **The XP driver installs itself into silence.** Most Win9x Voodoo 2 drivers
  do not run on XP at all; the one that does is the 3dfx **Win2K 1.02.00**
  kit (now on the share at `Files\Drivers\3DFX\WinXP\Voodoo2_1.02.00_Win2K\`).
  Its `Voodoo2.inf` registers `fxgpio`, `fxptl` and `Ntremap` with
  `StartType=2` (auto), but the Win2K display driver is **core-level** and
  fails **silently** on XP at auto start: the driver reports installed and
  nothing renders. All three must be moved to `Start=1` (system) and the box
  rebooted. `retro-agent/scripts/voodoo2/install_voodoo2.py` does this.

- **SLI needs matching cards.** The official 3dfx drivers do not support
  mixed/mismatched SLI — different manufacturer and/or different RAM size
  (8MB vs 12MB) will not run in SLI. FastVoodoo2 4.6 handles mismatched pairs
  but is Win9x-only.

Still unverified on hardware: six boxes were enumerated (.124 .133 .143 .145
.240 .246) and none carries `VEN_121A&DEV_0002`.

---

## A game that never asks for a refresh rate gets 60Hz, whatever the desktop is set to (2026-08-25)

Measured on **.124** (GeForce2 GTS, ForceWare 71.89, Sony CPD-G200): desktop at
1024x768x32 **@100Hz**, Quake II launched fullscreen at the *same* resolution,
and `DISPLAYCFG` then reports **60**. The mode was already stored at 100 with
`CDS_UPDATEREGISTRY`; that is not what decides it.

**A `ChangeDisplaySettings` call that omits `DM_DISPLAYFREQUENCY` gets the
adapter default, not the stored mode.** So the game does not "lose" the refresh
rate - it never asked for one, and 60 is what XP hands out. Every engine on that
box that sets its own video mode does this: Quake II, UT99 and GoldSrc have no
in-engine refresh setting at all, and ForceWare 71.89 has no override page, so
there is nothing to switch on from inside the machine.

The only lever is to re-apply the mode from OUTSIDE with the frequency field
filled in, while the game runs. That is `agent/tools/refreshkeep.exe` in
retro-agent: it polls the current mode and re-applies it whenever it drifts off
target, exiting when the watched process is gone.

Two things worth keeping:

- **Apply with flags 0, never `CDS_UPDATEREGISTRY`.** A game's odd fullscreen
  resolution must not become the stored desktop mode. `setrefresh.exe` remains
  the tool for changing the desktop persistently.
- **Refuse a rate the driver does not enumerate.** Asking a CRT for a mode it
  cannot display is how you get "out of range" on a machine that then needs
  somebody physically in front of it. An unsupported request must do nothing at
  all rather than fall back to some other rate.

**Related, found while reviewing the deploy script:** its stale-cvar strip
worked for Quake configs and silently did nothing for GoldSrc, because the two
sides of the comparison extracted the cvar name differently - `split()[1]` is
the NAME in `seta r_swapInterval "0"` but the VALUE in `gl_vsync "1"`. The
managed set came out as `{'"1"', '"100"'}`, which no cvar name can match, so a
stale `gl_vsync "0"` further down the autoexec kept winning - the exact thing
the strip exists to prevent. One `cvar_name()` now serves both sides;
`tests/python/test_game_refresh_cvars.py` pins it.

## Reading a file off an agent: "absent", "unreadable" and "busy" are three answers, not one (2026-08-29)

A data-loss bug in the fleet favourites agent, found only because another
session compared **two boxes**: on `.143` our block was appended after their
`r_fullscreen`/`r_mode` and nothing was lost; on `.240` those settings were
gone. Same code, same file, opposite outcomes.

The merge was correct. **The read was the bug:**

```python
existing = ""
try:
    existing = await c.command_text(f'EXEC cmd /c type "{path}"')
    if "cannot find" in existing.lower(): existing = ""
except Exception:
    existing = ""
```

Three unrelated failures all collapse into *"the file is empty"*, after which a
read-modify-write faithfully writes a file containing only the new content:

- **`except Exception`** — a timeout, a busy box, a dropped connection.
- **Deciding existence by matching English error prose against the file's own
  content.** `type` writes its error to stderr; the phrase can equally appear
  *in* a config. And it is locale-dependent.
- **A shell round trip** — `EXEC` captures cmd.exe output, so a large file can
  truncate, encodings can mangle, and on Win98 it is `command.com`, a different
  shell entirely.

**The rule:** *"the file is not there"* and *"I could not read the file"* mean
opposite things — one is safe to create, the other is destructive — and any
code that treats them alike will destroy data intermittently, on whichever box
the read happened to fail. Intermittent is the worst case: it looks like
somebody else's change not sticking.

**The pattern to copy** (`scripts/gameindex/sync.py:read_existing`):

1. **`DOWNLOAD`, never `EXEC ... type`** — exact bytes, real status code, no
   shell, no truncation, no locale.
2. On failure, **`DIRLIST` the parent directory**. Only a positive listing
   showing the file absent means `missing` and permits creating it. File
   present, listing failed, or listing unparseable all mean `unreadable`.
3. **`unreadable` must skip the write entirely**, with the reason logged.
4. Match filenames **case-insensitively** — Windows paths are.

**And check the check.** A second guard (`favorites.WouldClobber`) refuses to
render if the merge would drop a pre-existing line. The first version of it
reused `_strip_block` — the very function it was checking — so a strip rule
that grew too greedy would have been invisible to both. A verifier that shares
an implementation with the thing it verifies is not a verifier.

**Audited the rest of the codebase for the same shape.** Two other sites use
`EXEC cmd /c type`: `voodoo-cleanroom/deploy/q2bench.py` reads a benchmark log
and never writes it back (worst case: a missed result), but
`.claude/skills/driver-install/game_sweep.py:fix_ut99` **rewrote the whole
`UnrealTournament.ini` from what it read**. Its `if "RenderDevice=" not in txt`
guard catches an *empty* read by luck, but a **truncated** read still contains
that string and would have been uploaded back over a complete file. Now on
`DOWNLOAD`, and it bails out rather than rewriting a file it never saw.

## GPU serving for game bots: the model was never the slow part (2026-08-28)

Building the neural-bot policy server on the 5090. Every number that mattered
came from measuring something I had assumed:

- **A small policy net is launch-bound, not compute-bound.** The forward pass
  cost ~0.44 ms *whatever the batch size* — batch 1 and batch 1024 were within
  noise of each other, because it is ~35 tiny kernel launches. Capturing it
  into a **CUDA graph** cut that to 0.09–0.15 ms (3–5×). If a model is small
  and called often, measure launches, not FLOPs.

- **Capture and first-touch must be PREWARMED or they land in a game frame.**
  The first request at each batch size paid graph capture plus first-touch
  allocation in the code *around* the graph — tens of milliseconds, over the
  frame budget, so the C adapter timed out, backed off, and the bots silently
  stayed on the engine's own AI. Symptom: 9300 frames, 9300 fallbacks, one
  reconnect. Warming the *whole serving path* (not just the graph) once per
  batch bucket at startup costs 0.6 s and makes the first served frame the
  same speed as the ten-thousandth.

- **Python marshalling dwarfed the GPU.** 512 bots took 3.9 ms end to end, of
  which the GPU was 0.36 ms; the rest was per-float `struct` work. One typed
  `numpy.frombuffer` view over the whole batch took it to 0.36 ms total. The
  C adapter's `memcpy` is 0.013–0.067 µs/bot against Python's 2.8 µs/bot.

- **Per-bot recurrent state must be gathered with one kernel.** The first
  version looped in Python and touched the GPU once per bot, costing more than
  the forward pass it fed. One preallocated state tensor plus
  `index_select`/`index_copy_` fixed it — and the key must include the
  *connection*, because bot id 0 exists on every game server.

- **A local 1.5B LLM plans a 4-bot squad in 419 ms, a 16-bot squad in 1184 ms.**
  Output length scales with squad size, so a 2 Hz strategic layer does not hold
  past ~4 bots. Fine if the planner is off the serving path (it lowers the plan
  rate, never drops a frame) — but only if that was designed in.

## Chat answered but never replied: a non-atomic write into an inotify watcher (2026-08-28)

Someone typed a message on a retro box and got nothing back. The brain had
answered it in three seconds. The only trace anywhere was one daemon line:

    outbox: invalid JSON in 192.168.1.143-1-000001.json, removing

- **`Path.write_text()` is not atomic, and the reader is inotify-driven.** The
  brain wrote each response chunk straight to its final name; the daemon
  watches the outbox with inotify, so it is woken the instant the *filename*
  appears — usually before any bytes are in it. It parsed a zero-byte file,
  got a `JSONDecodeError`, and **deleted** the answer. Fix both halves: write
  temp + `os.replace` (the temp suffix goes AFTER `.json` so it cannot match
  the reader's `glob('*.json')`), and never destroy a file you merely could
  not parse yet — give it a grace window, then move it to `failed/`.
  The rest of this project already had the convention
  (`scripts/ai_status_bus.py`, the dashboard collector); the chat brain was
  the odd one out.

- **A check-and-create outside the lock let two coroutines share one
  StreamReader.** The daemon's `ensure_send_conn()` sat *outside* the per-host
  `state.lock` in both send paths, so a response and a `STATUS_SET` could each
  build a connection and then both `readexactly()` on the same reader →
  *"readexactly() called while another coroutine is already waiting for
  incoming data"*, and three `send connection established` lines in the same
  millisecond. The error fires **after** the `LOG_APPEND` has gone out, so the
  retry loop delivered the reply **twice**. Locking the ensure fixes the
  spurious failure and the duplicate together.

- **Half-applied locking is worse than none, because it looks deliberate.**
  Each `HostState` has ONE `send_conn` shared by four coroutines (response
  forwarder, status forwarder, task drainer, connect banner) and `state.lock`
  was applied to some uses and not others. Two gaps: `ensure_send_conn()` ran
  unlocked in two places (it check-and-creates the connection *and reads the
  greeting*, so unlocked it swaps the socket out from under a coroutine that
  is mid-read), and all three error handlers did `close()` + `= None`
  unlocked, destroying a connection another coroutine was actively reading
  from. Symptoms read exactly like flaky 25-year-old hardware — *"0 bytes read
  on a total of 4 expected"*, *"Connection lost"* — and were entirely
  self-inflicted. **Audit the invariant, don't chase the interleavings:** a
  source-level check that every `state.send_conn` use sits inside an open
  `async with state.lock` found four sites when hand-reading had found two.

- **"No agents found" is not an error on a fleet that is powered on demand.**
  `main_async` exited when discovery came back empty. With `Restart=always`
  that made a permanent rescan of all 254 addresses the steady state, made
  `daemon: NOT RUNNING` normal — so the status check could not tell *fleet is
  off* from *daemon is broken* — and meant a box that booted waited for the
  next restart to be claimed. Stay up with zero hosts; `rediscover()` already
  knew how to add them.

- **ROOT CAUSE of the unclaimed box: reaping a host killed the whole daemon.**
  `rediscover()` cancels a host's `serve_host` task when the box goes offline,
  and `serve_host` correctly cleans up and re-raises `CancelledError`. But
  `main_async` awaited `asyncio.gather(*tasks)` **without
  `return_exceptions=True`**, so that cancellation propagated out of gather
  and killed the process:

      22:26:02,785 [INFO] reaping offline agent 192.168.1.171 ...
      22:26:03      retro-chat-daemon.service: Failed, status=1/FAILURE

  Under a second apart, **seven times in one day**. The unit restarts with
  `RestartSec=5min`, so chat died for five minutes on every reap — which is
  how `.143` sat unclaimed for two hours while someone typed into it. A
  cancelled child is a *normal* event when you cancel children on purpose;
  gather must be told so. Log the other exception types, though, or
  `return_exceptions=True` hides a real crash and leaves the daemon up doing
  nothing — worse than crashing. Regression test:
  `retro-agent/tests/python/test_chat_daemon_reap_survival.py`.

- **An unclaimed box is a silent black hole.** `.143` was reaped at 19:51 when
  it went unreachable and was not re-claimed until 21:55; in between, anything
  typed into its chat client went into the agent's prompt slot with nobody
  polling, and was lost when the box rebooted. Diagnose with `LOG_READ 0` on
  the box — a claimed agent's log carries `[daemon connected from
  192.168.1.132]`, an unclaimed one is 0 bytes.

- **`PROMPT_WAIT` POPS the prompt** (`chatcore_prompt_pop`), and its argument
  is **milliseconds**, not seconds. It is not a safe way to ask "is anything
  queued?" — you will consume the user's message.

## The status wall reports on services, so "not installed" must never look like "dead" (2026-08-28)

The GDM login-screen dashboard grew panels for the game servers, the PXE
server, the favourites agent and the host services. Everything that cost time
came from one theme: **a status wall is only useful if its silences are
distinguishable.**

- **A oneshot behind a timer has no honest status.** `retro-gameindex` was a
  `oneshot` fired by a 5-minute `.timer`, so its unit read `inactive (dead)`
  for 297 of every 300 seconds — indistinguishable from a service that had
  stopped. It is now a long-running `Type=simple` daemon (same 5-minute pass)
  that publishes a per-pass report. **Delete the timer when you do this**, or
  systemd starts a second pass that fights the daemon over the same SQLite file.

- **"Nothing to do" and "did not run" look identical from outside.** The retro
  fleet is powered on demand, so a healthy favourites pass across zero live
  boxes writes nothing and logs almost nothing. Judged by output volume, a
  healthy agent looks dead every time the machines are off. Services must
  *state* that a pass completed, not leave it to be inferred.

- **`systemctl --user` as root is the wrong manager.** The collector runs as
  root; a bare `systemctl --user` there queries *root's* manager, which has
  none of the fleet's user units — so every fleet service reads "not found",
  which on the wall looks exactly like every fleet service having died. Drop to
  the owning uid with `XDG_RUNTIME_DIR` set. And report `LoadState=not-found`
  as `absent`, distinct from `failed`: never installed and crashed are
  different calls to action.

- **An `active` unit can be serving nothing.** `retro-pxe` that has lost its
  UDP sockets looks perfectly healthy to systemd. The panel says `serving` only
  when TFTP is actually bound. (Parsing that: `ss -ulnH` columns are
  State/Recv-Q/Send-Q/**Local**/Peer — reading the peer column of a listening
  socket gives `0.0.0.0:*` and finds no ports at all.)

- **Bots are not players.** A Quake III server at `bot_minplayers 4` reports
  four players forever, so a naive count leaves the wall permanently claiming
  someone is playing. GoldSrc's A2S reply carries a bot count; on the Quake
  family the tell is **ping 0** in the player line.

- **Every engine needs its own query packet AND its own reply offsets.**
  Q3/Q2 put the infostring on line 1 (line 0 is `statusResponse`/`print`);
  **QuakeWorld's mvdsv puts it on line 0**, with its `n` header glued to the
  first key, and ends the reply `\n\x00` — and `str.strip()` does not remove a
  NUL, so a naive player count reports one phantom player on an empty server.
  GoldSrc hides its counts after four NUL-terminated strings plus a u16 appid,
  and since 2020 may answer `A` + a 4-byte challenge that must be echoed back.

- **A game-server watchdog must not restart on the first silent probe** — that
  is a map change, and restarting kicks everyone off a healthy server. Three
  consecutive mute cycles, a 5-minute cooldown and a 4-per-hour cap; past that
  it says "needs a human" instead of flapping a server whose config is broken.
  It has to be a `--user` unit, because the game servers are.

- **The fleet has TWO process managers, and assuming systemd hides a whole
  server.** Nine game servers are `systemd --user` units; **Tribes 2 is a
  docker container** (it needs a 2001 userland). `systemctl show
  tribes2-server` returns `not-found`, which reads as "never installed here" —
  so a running game server was silently absent from the board and an outage on
  it would have been invisible. That also forces a **third** state:
  `absent` (never installed), `failed` (it died) and `unknown` (we could not
  ask the manager — no docker binary, daemon down) are three different calls to
  action. Restarting on the strength of a failed *lookup* is how a watchdog
  starts bouncing healthy services because docker was briefly busy.

- **`rtcw-server` and `mohaa-server` have never existed on this host.** They
  are in the game-servers skill's table as a wish list. Keep them OUT of any
  status table until they are really installed — a row that can never come up
  sits on the wall as a permanent outage, and "we never built this" is not a
  fault report.

- **An unknown player count is not zero.** Tribes 2 under TribesNext encrypts
  its info response (`0x12` returns a well-formed `0x14` full of ciphertext),
  so the count cannot be read from off the box; the row shows `—`. What the
  protocol *does* give is an echo of the request's four key bytes, so sending
  a random key and requiring it back turns "some UDP arrived" into "this is an
  answer to our query".

- **The login screen still cannot be screenshotted**, so
  `dashboard/tests/preview_panels.mjs` now renders the real `_render*` methods
  to a terminal with the Pango colours mapped to ANSI, by stubbing the
  `gi://…` imports through a node loader hook. That is the only way to *see*
  the wall before shipping it.

---

## Win98 MS-DOS mode: two routes, different files - and DOS batch files must be CRLF (2026-08-26)

.243 stuck at a bare cursor on "Restart in MS-DOS mode". Not reproduced (that
means rebooting the box the operator chats from), but two real hazards fell out
of looking:

- **`DOSSTART.BAT` is what MS-DOS mode runs, NOT `AUTOEXEC.BAT`.** A box can be
  perfectly set up at the boot prompt and bare in MS-DOS mode. The second route
  - CTRL/F8 -> "Command prompt only" - runs `AUTOEXEC.BAT` and never starts
  Windows, so it cannot be broken by the shutdown transition; it is the
  fallback worth having, but it needs `AUTOEXEC.BAT` to set `PATH`.
  Put a log marker as the FIRST line of both: present = DOS came up, absent =
  never left the Windows shutdown. Nothing logged anything there before.

- **A DOS `.BAT` shipped from a Linux host as LF-only will not run.**
  `COMMAND.COM` answers `Bad command or file name`, or prints `OFF` and stops
  if `@echo off` is line 1. retro-agent's batch files had been LF in git the
  whole time and worked only because someone once published them from Windows,
  which converted them by accident: the share's `PLAY.BAT` was 2,274 bytes
  against git's 2,217, exactly one CR per line. `retro_upload` is byte-for-byte,
  so publishing from Linux would have broken `PLAY`, `NETUP` and `DOSSTART` on
  every DOS box at once. Pin it with `.gitattributes` `*.BAT text eol=crlf` -
  git keeps LF in the index and checks out CRLF, so there is no churn commit.

- Ruled out, so nobody re-walks it: `Exit To Dos.pif` is correct (386-section
  dword at +0x12 has bit 0x80 = MS-DOS mode; no embedded `CONFIG  SYS 4.0`
  section = "use current configuration"; 967 bytes is the genuine size), and
  `FastReboot` was already `0`.

## DOSGAME: four install/UI faults found from .243's DOSGAME.LOG (2026-08-25)

The user ran the DOS game manager on .243 in MS-DOS mode; the box's
`C:\DOSGAME\DOSGAME.LOG` (151 KB) had every decision in it and named all four
faults without touching the hardware. Read the log first - that is what it is
for.

- **A DEICE set must be entered through its own `INSTALL.BAT`.** The Apogee/id
  BBS layout is `DEICE.EXE` + `NAME.1` + `NAME.DAT` + `INSTALL.BAT`, and the
  scan kept whichever installer-shaped file DOS returned *first* - `DEICE.EXE`.
  DEICE alone only rebuilds the packed self-extractor (`C:\GAMES\KEEN\KEEN.EXE`,
  one file) and stops; `INSTALL.BAT` is what then runs it. `setup_exes[]` is now
  a preference order, not a membership test.

- **Some archives on the share are only disk 1.** `heretic_shareware1.zip` is
  1,439,232 bytes against the `SIZE=2863638` its own `.DAT` declares, so its
  installer asks for a floppy that does not exist. Compare the `.DAT`'s `SIZE=`
  with the `NAME.<n>` parts present and refuse before starting. (`EXPSIZE=` is
  the unpacked size - match `SIZE=` at line start or every set looks short.)

- **Disk-set parts are numbered in the EXTENSION** (`KEEN.1`), not `NAME._1`.
  Only the underscore form was recognised, so a stalled multi-disk install was
  reported as "the installer wrote nothing at all - the download is bad" while
  the whole game sat in the directory.

- **Never take a step's verdict from `ERRORLEVEL` in a generated DOS script.**
  A LAN install that fully succeeded logged `HTGET failed` AND `UNZIP failed`
  immediately above `install finished OK`. COMMAND.COM keeps the last value
  anything set, and `DOSGAME.EXE` exits **42** to hand over to `RUN.BAT`, so any
  tool that terminates without setting a return code leaves 42 standing.
  Test the artifact (`if not exist <zip>`).

Also: the two tabs disagreed on grid and colour (40-col title, no marker, grey
vs 36-col title, marker, green), and a scan-found game was listed by its
DIRECTORY (`KEEN1`, `STARCR~1`) while the catalogue tab named the same game
properly. Both now share one grid/marker/green, and folders are resolved to the
catalogue title when the match is unambiguous.

## Game servers consolidated onto the dev host; two traps: exec-stack `.so` and loopback A2S proxy (2026-08-24)

The fleet's game servers were split between whitebeast (.82, CS 1.6 x2 + UT99)
and the dev host (.132). They now ALL run on **.132** as `systemctl --user`
units, lingering enabled so they start at boot with no login. whitebeast runs
nothing and has **no autostart** for them (no Run key, no scheduled task, no
Startup shortcut), so it will not quietly take a port back.

- **A pre-2008 Half-Life mod `.so` will not `dlopen` on a current kernel.**
  `specialists-server` crash-looped with `LoadLibrary failed on ts_i386.so:
  cannot enable executable stack as shared object requires: Invalid argument`
  -> `Host_Error: Couldn't get DLL API`. It looks exactly like a corrupt install
  or a Steam-auth problem and is neither: `ts_i386.so` (built 2007) has **no
  `PT_GNU_STACK` program header at all** (`readelf -lW` shows only 3 phdrs), so
  the kernel assumes it wants an executable stack, and current kernels refuse to
  grant one at dlopen time. Fix once per file:
  `patchelf --clear-execstack ts_i386.so` (adds `PT_GNU_STACK RW`); keep the
  original as `*.so.orig`. `patchelf` installs from pip with no root
  (`pip install --user patchelf`). Expect this on any pre-2008 HL mod game DLL.

- **An A2S proxy pointed at `127.0.0.1` silently never answers.** Both CS units
  run `-ip 192.168.1.132` (never `0.0.0.0`) because this host is multi-homed, so
  loopback does not reach them. The shipped `a2s-proxy-cs16-public.service`
  targeted `127.0.0.1:27019`; it started clean and simply never replied. Point
  every proxy at the address HLDS actually **bound**.

- **Probe each engine with its OWN query packet.** A single `getstatus` sweep
  reports live servers as down: Quake 2 answers `status` (not `getstatus`), UT99
  and UT2004 answer GameSpy `\status\` on **game port + 1** (7798 / 7787, not
  7797 / 7777), and Tribes 2 only speaks the Torque binary query
  (`0E 00 00 00 00 00`). Encoded in `retro-agent/scripts/game-servers/healthcheck.py`.

- **A hung `docker build` that looks like a slow mirror is buildkit's netns.**
  The Tribes 2 image stalled 58 minutes at `apt-get update` with `/usr/lib/apt/
  methods/http` alive and **0 bytes fetched** — no error, no timeout. The same
  `apt-get update` on the same image finishes in **1 second** under a plain
  `docker run`, so it is not the network, not IPv6 and not archive.debian.org.
  Build with the legacy builder + host net: `docker build --network=host ...`
  then `docker compose up -d --no-build`. (`--progress=plain` is buildkit-only
  and errors on the legacy builder.) All 12 servers verified after this.

- The second CS 1.6 server (no-blood) was rebuilt here as its own SteamCMD tree
  with Metamod-P 1.21p109 + AMX Mod X 1.10.0-git5479. **`rtcw-server` and
  `mohaa-server`, listed in the game-servers skill, have never existed on any
  host** - no directory, no install script, no game data. Skill table corrected.

---

## .124 is now a GeForce2 GTS — 3dfx stack fully purged, ForceWare 71.89 is the ONLY usable driver (2026-08-11)

The user swapped the Voodoo3 out of **.124** for an **NVIDIA GeForce2 GTS**
(`PCI\VEN_10DE&DEV_0150&SUBSYS_002E10DE&REV_A4` = NV15) and reported the box
"in safe mode". Everything 3dfx was removed and the card put on ForceWare 71.89.
Verified end state: one display adapter, `DriverVersion 7.1.8.9`, 1024x768x32
@85Hz, `GL_RENDERER: GeForce2 GTS/AGP/SSE`, agent v1.25.1.

- **NV11 != NV15 — 93.71 and 81.98 will NOT bind a GeForce2 GTS.** Verified by
  grepping `DEV_0150` in each package's shipping `nv4_disp.inf`: present in
  45.23 / 56.64 / 71.84 / 71.89, **absent from 81.98 and 93.71**, which carry
  only GeForce2 **MX** (NV11). NVIDIA's own 93.71 page lists GTS/Pro/Ti/Ultra as
  *unsupported* and redirects to Release 70. So **71.89 (the last Release 70
  build) is the newest driver that can drive this card at all** — picking the
  "newest available on the share" would have left a yellow-bang.
- **71.84's English package contains no `nv4_disp.cat`** (zero catalog in the
  whole 20.3MB payload) so it always trips the unsigned-driver dialog; **71.89
  ships a real catalog**. Use 71.89, not the more famous 71.84.
- 56.64 hides NV15 in **`nv4disp2.inf`**, not `nv4_disp.inf` — a Have-Disk
  pointed at the usual INF reports "no compatible hardware".
- **"Is it in Safe Mode?" — the only decisive test is `net start <svc>`**, which
  answers *"This service cannot be started in Safe Mode."* Everything else lied:
  the box ran `explorer`, the screensaver, WMI, Terminal Services and its
  `HKLM\...\Run` entries, and `SCREENSHOT` showed a normal themed desktop. It
  was Safe Mode **with Networking** the whole time.
  `HKLM\SYSTEM\CurrentControlSet\Control\SafeBoot\Option\OptionValue` is also a
  poor signal — it *persists* after a normal boot, so its presence proves
  nothing; its **absence** does prove normal mode.
- **Task Scheduler cannot run in Safe Mode, and a task created there is not
  persisted** (`schtasks /create` warns, then the task is simply gone after the
  reboot). All SYSTEM-privileged work — deleting ghost `Enum\PCI` devnodes,
  which Administrator cannot touch — must be deferred to normal mode and the
  task recreated then.
- **Ghost devnode discriminator: a live devnode has a `Control` subkey, a ghost
  does not.** Used it to prove all three leftovers were dead: the Voodoo3
  (bus1:0.0), the Voodoo5 6000's VSA-100 (bus2:0.0) **and a HiNT
  `VEN_3388&DEV_0021` PCI-PCI bridge** — the V5 6000's on-board bridge, which had
  claimed the exact instance path (`4&415a68e&0&0008`) the GeForce2 now occupies.
  Sweeping only `VEN_121A` would have left the bridge ghost behind.
- **A global OpenGL ICD registration is the killer leftover.**
  `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\OpenGLdrivers\3dfx`
  (`DLL=3dfxOGL.dll`, installed by the 3dfx `oem9.inf`) makes *every* OpenGL app
  try to load the 3dfx ICD regardless of which card is fitted. ForceWare replaced
  it with `OpenGLdrivers\RIVATNT -> nvoglnt`.
- **Renaming game-local DLLs is not enough — the per-game *config* points at
  them by name.** After quarantining 35 game-local `opengl32/glide2x/glide3x/
  3dfxgl` copies, three games were still wired to 3dfx: Q3's
  `baseq3/q3config.cfg` had `seta r_glDriver "retrogl"`, UT99 had
  `RenderDevice=GlideDrv.GlideRenderDevice` (x3 keys), and RtCW had
  `r_glDriver "gl/openglv5.dll"` where `openglv5.dll` had been *replaced* by our
  2.75MB MesaFX ICD (stock 352256 kept as `openglv5.stock`). Also sweep
  `retrogl*.dll` — a filename sweep for `opengl32/glide*/3dfxgl` alone misses it.
- **Four OEM INFs were 3dfx** (`oem9`, `oem12`, `oem13`, `oem14`) — identified by
  `findstr /i "Provider=" oem*.inf` -> `Provider=%3dfx%`, not by guessing from
  the display class's `InfPath` (which named only oem13/oem14). ForceWare then
  reused the freed `oem9` slot.
- `del /f /q system32\3dfx*.* system32\glide*.*` is safe to glob (nothing else
  on an XP box uses those prefixes) — unlike `nv*`/`ati*`, which catch chipset
  and storage drivers.
- **The cmd paren trap bit again**, exactly as CLAUDE.md warns: a generated
  batch doing `if exist "<path>" (echo OK <path>) else (echo FAILED <path>)`
  died with `\System\glide3x.dll was unexpected at this time` because a game path
  contained `Unreal Tournament (Installed)`. Never echo a path inside a `( ... )`
  block; emit bare `ren` lines and verify with a separate re-listing sweep.

---

## Fleet auto-update was dead: the share rebuild deleted `Utility\Retro Automation` (2026-08-11)

Found while updating .124's agent. Three separate faults, all fleet-wide:

- **The rebuilt SMB share has no `Utility\Retro Automation\` directory.** Every
  agent hardcodes `\\192.168.1.122\files\Utility\Retro Automation\retro_agent.exe`
  (+ the `.ver` sidecar) in `agent/src/autoupdate.c:39` — so **no box on the fleet
  could auto-update**, silently. Restored the directory with `retro_agent.exe`
  (v1.25.1), `retro_agent.exe.ver` = `1.25.1`, `retro_chat.exe` (v0.14.0) +
  its sidecar, and the versioned archive copy. **If the share is ever rebuilt
  again, recreate this path first** — or nothing propagates.
- **A stale helper batch was silently downgrading the box.**
  `C:\RETRO_AGENT\restart_agent.bat` did
  `copy /Y retro_agent_v1.17.0.exe retro_agent.exe` — so any "restart the agent"
  ran a **v1.17.0** binary over the good one. .124 was running
  `retro_agent_v1.17.0.exe` while a correct **v1.25.1** binary sat right next to
  it and `LastUpdateVer` already read `1.25.1`. Rewrote the batch to restart the
  *current* binary and deleted the other two stale swap bats. **Never pin a
  versioned exe name in a restart helper.**
- **`git tag` in the working clone stops at `v1.9.2`** while the agent source is
  at **v1.25.1** (tags 1.10.0-1.25.1 were never created here). `agent/Makefile`
  derives `VERSION` from `git tag -l 'v*' --sort=-v:refname | head -1`, so a bare
  `make` compiles `AGENT_VERSION=1.9.2` — and since auto-update triggers on
  version **inequality**, not "greater than", publishing that would have
  **downgraded the entire fleet**. Tagged `v1.25.1` and added
  `tests/python/test_agent_version.py` to fail if the derived version ever falls
  behind the newest version named in `agent/` commit messages.

Swap the running agent safely with a detached batch that starts the new binary,
waits, checks `tasklist`, and **falls back to the previous exe if it did not
come up** — that is what made a remote agent swap non-scary here.

---

## Fleet driver audit on .124: 19 stale game-local ICDs found (2026-08-04)

Ran a full both-volume audit of every graphics DLL (`opengl32/3dfxgl/3dfxogl/
retrogl/3dfxvgl/glide2x/glide3x`), classified by exact byte size against the
`voodoo-cleanroom/out` artifacts, after the user asked whether all games run the
verified driver.

- **19 game-local ICD copies were STALE** — spread across 0.1.29/30/31, 0.1.32,
  0.1.33 and one non-retail build: Q2, Q3(retrogl), RtCW, MOHAA, UT99, Half-Life
  (x2 paths), CS (three separate installs), Heretic2, SiN, Descent3, and
  `system32\3dfxvgl.dll`. **LoadLibrary prefers the game dir over system32**, so
  every one of those games was running an OLD ICD while system32 had 0.1.35 —
  the game-local shadow rule in the deploy skill, demonstrated at scale.
- All updated from one staged upload with `.pre0135` backups; **verified by
  renderer string** (`Q3 GL_RENDERER: Mesa Glide v0.62 Voodoo3 (tm)
  [voodoo-cleanroom 0.1.35]`), never by file size.
- **Deliberate exceptions kept:** SiN keeps its bundled 3dfx MiniGL (our ICD
  can't play Sin's demos — earlier finding); the 344064 retail AmigaMerlin
  glide3x copies (Heretic2/SiN/RtCW-gl) are the documented hybrid config.
- **nGlide neutralized** (`.nglide-disabled`) in Unreal Gold and Carmageddon 2
  (glide.dll/glide2x.dll/glide3x.dll, all >1MB). Carma2's `CARMA2_HW.EXE`
  verified to still launch and run without it; Unreal is on D3D.
- **Two `cmd` traps cost a cycle here:** `dir /s` output needs the AM/PM token in
  the parse regex, and `if exist "x" (move ... & echo MOVED) else (...)` echoed
  MOVED while silently NOT moving — use plain per-file `move /Y` and re-list to
  confirm. Also `os.path.basename` on Windows paths is a no-op under Linux
  (split on backslash).
- Audit + fix scripts: session scratchpad `audit2.py` / `fix_drivers.py`; method
  captured as fleetbook recipe "Fleet-wide driver audit".

---

## Glide2x on .124 SOLVED: Unreal Gold 3dfx renderer works — nGlide was the wedge, our glide2x was two known fixes away (2026-08-04)

The July "Glide2x-era games are a crash risk - SKIP" finding is RESOLVED.

- **The wedge was nGlide, not Glide.** GOG's Unreal Gold ships nGlide (a
  Glide->D3D wrapper, 1.3MB 2013 dll) as game-local `glide2x.dll`. On the XP
  Voodoo3 its repeated failing grSstOpen attempts hard-froze the chip (no ping,
  no watchdog — physical power cycle). system32 also had a stale 2003 94KB
  glide2x. Neither was ours.
- **Our clean-room glide2x needed exactly the glide3x XP bring-up fixes**
  (never ported): GETLINEARADDR prime before ALLOCCONTEXT + zero-base guards
  (fork 79ee51e), plus the dual-ABI `_grFoo@N` relink in build-stack.sh
  (Glide2 games are MSVC-linked). GPF was hwcInitRegisters reading dramInit1
  off base0=0.
- **Debug loop that cracked it in minutes:** standalone `tst2x.exe` exerciser
  (LoadLibrary + underscore GetProcAddress + SetUnhandledExceptionFilter dump)
  + DEBUG glide2x build + addr2line on the DWARF = exact faulting line.
  grSstWinOpen also needs a REAL HWND (hWnd=0 fails silently — DDraw FSEM).
- **NEVER `taskkill /f` a fullscreen Glide2 game.** Kill mid-FIFO-packet =
  chip parses garbage = bus-level hang beyond the display driver's bounded
  waits (second power cycle of the day). Exit via the game's quit path. (The
  same applies to any direct-FIFO renderer; GoldSrc/Q3 survived kills because
  their teardown runs — TerminateProcess of a mid-frame glide2 app does not.)
- Unreal Gold verified: fullscreen Glide **640x480x16 @100Hz, stable** (96s
  intro flyby, clean).
- **CORRECTION (same day, after more runs): our glide2x is NOT stable under
  sustained load at ANY resolution yet.** A 640x480 `-benchmark` run (map
  loaded, real scene) wedged the box ~20s in — the same hard wedge as 800x600.
  The one clean 96s run was the intro flyby only. So the honest status is:
  **glide2x now INITIALIZES and RENDERS correctly (the bring-up fixes are
  real and committed), but the render path wedges the chip under load.**
  Do NOT leave a fleet box configured to launch a Glide2 game — set the game
  to D3D/software until this is fixed. Next suspects (in order): the packet
  FIFO path (`USE_PACKET_FIFO=1` + `GLIDE_PACKET3_TRI_SETUP`) which glide3x
  exercises differently; missing WEDGE-BREAK bounds in glide2x's own
  makeRoom/idle spins (the VINTAGE glide2 got those in 2b3e832 — our
  clean-room glide2x never did); and tiled-heap/buffer-count math at
  non-640 modes. Reproduce with the standalone `tst2x.exe` exerciser
  extended to draw real triangles for N seconds — NOT with a game.
- **800x600 fullscreen Glide WEDGES the Voodoo3** (2026-08-04, twice): first
  attempt fell back to VGA with "Display Driver Stopped Responding" (TDR, agent
  survived); after a clean reboot the second attempt hard-wedged the box (agent
  died with Unreal running normally at 800x600x16 — no taskkill involved, so
  this is the resolution itself, not the kill rule above). 640x480 is the only
  verified-good Glide2 mode on .124 so far. NEXT STEP: sweep resolutions with
  the standalone `tst2x.exe` exerciser (self-exiting, safe) rather than the
  game, to find where WinOpen/heap setup breaks — suspect the tiled-heap /
  buffer-count math at non-640 modes in glide2x's hwc path.
  Carmageddon 2 (GOG) also carries a game-local nGlide glide2x — same swap
  applies when wanted.

---

## GoldSrc-D3D present path: Blt-present promoted to page flip (+7.5%), and the wedge that taught us tile parity (2026-08-03)

D3D-vs-GL deficit hunt on .124 (CS 1.6, Voodoo3, 1024x768x16@100Hz). GL 40.9-43.4
fps, D3D 31.9 — but **identical 40.4 at 640x480**, so the HAL triangle path is
fine; the deficit only exists where fillrate matters.

- **GoldSrc-D3D never calls DdFlip.** It presents with a full-screen SRCCOPY
  `DdBlt` from its flip-chain back buffer into the primary — ~1.5 MB copied
  every frame. Found via new present-path tracers (DdCreateSurface
  TILED/LINEAR + primary-dest blt rects + flip/blt/lock counters -> RLog ring).
- **Fix (commit 0666fdb): `retroFlipPresent`** — promote that blt to a real
  overlay page flip (leftOverlayBuf + swapbufferCMD, the live scanout in
  fullscreen 3D) and ping-pong the app's back-buffer surface with a
  driver-allocated B2. **31.9 -> 34.3 fps.**
- **HARD WEDGE #1:** v1 ping-ponged into the **GDI desktop buffer** — the chip
  hard-hung (network dead; XP watchdog bugcheck auto-restarted the box ~5 min).
  Cause: color/Z **tile parity** — render targets must come from the tiled
  color slots whose even/odd layout matches the Z heap. B2 must be allocated
  from **TILED_HEAP2** (the third-buffer slot). The BACKBUFFER heap search was
  heap0-only -> DDERR_OUTOFVIDEOMEMORY; extended to include TILED_HEAP2.
- **Registry `GETENV` reads through the miniport are unreliable on the deployed
  box** (confirms the V5DLog finding) — `SSTH3_SWAPINTERVAL`, gate flags, all
  silently unread. Ship features **default-on behind strict shape conditions**,
  not behind registry reads.
- **App ROP compare gotcha:** GoldSrc passes `dwROP=00CC0000h` — only the
  HIWORD is the ROP. Compare `HIWORD(dwROP)==0xCC`, never the full SRCCOPY
  constant.
- **First D3D run after any reboot benches ~12 fps** (post-boot background
  activity) — always discard a warmup run.
- **GDI SCREENSHOT and GoldSrc `snapshot` are both blind in D3D fullscreen**
  (overlay scanout / unimplemented) — visual verification needs eyes on the
  monitor; timedemo correctness + 1-present-per-frame measurement are the
  remote evidence.
- Remaining D3D-vs-GL gap (34.3 vs ~41) is **not** the present path — next
  candidate: DP2 scene cost profiling.
- Rollback on .124: `system32\3dfxv3d.dll.bak9` (pre-flip-promotion tracer
  build), `.bak10` (vsync'd promotion). `cstrike\bench.dem` was re-recorded
  (365-frame) after a leftover `listenserver.cfg` fired; that cfg is deleted.

---

## CS 1.6 refresh + GL cursor: Glide fullscreen bypasses EVERYTHING GDI (2026-08-03)

Session on .124 (Voodoo3, CS 1.6 "Bcs16 Romania" build, D:\Program Files\...):

- **60Hz in GL was OUR ICD's hardcode, not XP's refresh bug.** MesaFX
  `fxMesaCreateBestContext()` passed `GR_REFRESH_60Hz` unconditionally, and in
  fullscreen **Glide programs the video timing itself** — GoldSrc `-freq`, the
  `FX_GLIDE_REFRESH_RATE` env the old launch batches hopefully set, GDI mode
  sets: all bypassed. Fixed in retro3dfx-gl **0.1.34** (`fxBestRefresh()`: env
  override else monitor-max via EnumDisplaySettings, snap down to a GR_REFRESH_*
  enum, retry at 60 if the open fails). Verified via retrogl.log: `grSstWinOpen
  ref=6 (100Hz)`, open OK.
- **D3D mode DOES honor GoldSrc `-freq 100`** (verified 100Hz all session via
  DISPLAYCFG polling; without it D3D runs 60Hz). But **`Counter-Strike.exe` (the
  repack launcher) does NOT forward args to hl.exe** — the desktop shortcut must
  target `hl.exe -game cstrike -freq 100` directly.
- **Invisible GL menu cursor = Glide scanout never composites the GDI/HW cursor
  plane** (D3D mode shows it because GDI manages that primary). Fixed in
  **0.1.35**: `fxDrawCursorOverlay()` stamps an arrow into the back buffer via
  grLfbLock before each swap when `GetCursorInfo` says the cursor is showing.
- **GDI SCREENSHOT under fullscreen Glide is BLACK** — useless for verification.
  New ICD debug hook `FX_DUMP_FRONT=<path>` dumps the Voodoo front buffer (raw
  565) every 64th swap; that's how the cursor fix was verified remotely.
- **`C:\setmode.exe 1024 768 32` restores the desktop at 60Hz** (no refresh
  arg) — after any test run, restore with the agent's `DISPLAYCFG set 1024 768
  32 100` instead, or the desktop is left degraded.
- CS 1.6 GL on our ICD **works fullscreen** now (the 07-18 "GoldSrc not
  supported on our ICD" changelog note is obsolete — game-local opengl32.dll IS
  ours since 07-24 and runs fine, menu + de_dust verified).

---

## DOS lane: CHAT dead-gate + DOSGAME "never marked installed" + COMMAND.COM missing-file errorlevel trap (2026-08-03)

Three DOS-lane defects, all fixed in retro-agent (agent v1.24.0 + rebuilt DOSGAME.EXE):

- **CHAT.BAT gated on `C:\DOSGAME\NET\PKT.OK` — but nothing ever wrote that file**,
  so DOS chat could never start on first try even after a fully successful PLAY
  network bring-up. Network setup now lives in `NETUP.BAT` (auto-called by BOTH
  PLAY.BAT and CHAT.BAT), which writes PKT.OK on DHCP success and re-verifies a
  pre-existing marker with a fast DHCP probe (marker persists across reboots; mTCP
  fails instantly when no packet driver answers).
- **COMMAND.COM does NOT set errorlevel for a missing command.** PLAY.BAT ran 8
  packet-driver .COMs by absolute path with only NE2000.COM shipped: each missing
  one printed "Bad command or file name" AND `if errorlevel 1` then thought the
  absent driver *loaded*, writing a dead PACKETINT into MTCP.CFG. Every driver/tool
  invocation is now `if exist`-guarded (NETUP.BAT + dosgame.c generated RUN.BAT).
- **DOSGAME installed-detection stem mismatch:** `write_install()` names the target
  dir with spaces/dots→`_` (`1_TO_NIL`) but `mark_installed()` compared the raw
  stem (`"1 To Nil"`) — any title with a space in its first 8 chars never got the
  installed star. One shared `zip_stem()` now; plus an `INSTLD.LST` receipt written
  by the install batch so installer-run (kind 'I') games that install to their own
  directory are still tracked. RUN.BAT also aborts with a clear message when the
  zip fetch failed instead of "installing" an empty dir.
  Tests: `tests/python/test_dosgame_install_detect.py` (retro-agent repo).

## BSOD 0x8E in vintage 3dfxv3d.dll — ROOT-CAUSED + FIXED (both == already-fixed bugs; .124 ran a STALE binary) (2026-07-28)

Five XP small memory dumps off .124 (Voodoo3, Win on D:), all bugcheck
**0x1000008E KMODE_EXCEPTION_NOT_HANDLED**, exc **0xC0000005**, faulting module
**3dfxv3d.dll**. Two DETERMINISTIC crash EIPs. Dump-derived facts (parse the XP
`DUMP_HEADER32`: bugcheck @0x28, then exc/EIP/ctxptr/0; `_TRIAGE_DUMP` @0x1000
gives ContextOffset/DriverList — DllBase is in the driver record whose name
field points into the string pool):

- **3dfxv3d.dll DllBase = `0xBF012000`** (dxg.sys sits at 0xBF000000; SizeOfImage
  0xC8500). The DLL is linked `/ALIGN:0x40` (SectionAlignment==FileAlignment==0x40,
  VA==RawPtr) so **RVA == file offset** — objdump VMA = 0x10000 + RVA.
- **EIP 0xBF04E4AC → RVA 0x3C4AC → `DdBlt@4`+0x5EC** (3 dumps: 07-25 ×2, 07-27;
  trigger = D3D-fullscreen: CS `-d3d`, UT D3DDrv). Faulting insn
  `mov 0x510(%edx),%eax`; **EDX=0 in all 3 dumps**. `edx=[esp+0x1c]`, set once in
  the prologue from `*(ppdev+0x784)->[0xdc]` = `_D3(lastContext)` = `pRc`.
  Root cause: the **system→video texture-download** path resolved both surface
  handles with `TXTRHNDL_PTR(h)` = `pRc->pHndlList->ppTxtrHndlList[h]`, but
  `pRc` (`lastContext`) is **NULL** in the context-less upload window (set only
  in the DP2 draw path, and `textureLoad()` itself zeroes it) → `pRc->pHndlList`
  = **[NULL+0x510]** → AV.
- **EIP 0xBF012346 → RVA 0x346 → `DrvBitBlt@44`+0x48** (1 dump: 07-28; trigger =
  Descent 3, DirectDraw fullscreen surface → a source-less fill). Faulting insn
  `mov (%edi),%eax`; **EDI=0** (=`psoSrc`, arg2). Root cause: the
  `#if ENABLE_LOG_FILE` debug block dereferenced `psoSrc->dhsurf` with **no NULL
  check**; `psoSrc` is legitimately NULL for solid/pattern blts. (This is the
  same offset as the .143 `3dfxv5d+0x346` Q3 vid_restart crash.)

**Both are ALREADY FIXED + committed + regression-tested in the H5 source** — the
.124 box was simply running a **stale, pre-fix 3dfxvs.dll** (deployed
`3dfxv3d.dll` 957456 B, no fix; fresh build 962724 B, fixed):
- DdBlt fix — `DDBLT32.C` resolves the TXTRHNDLs by walking the GLOBAL
  `g_pHndlList` chain (context-independent), never `pRc->pHndlList` (commits
  8de09a3, cf3ab3e). Only compiles under `DIRECT3D_VERSION>=0x0700 && DX>=7`;
  `PRECOMP.H` sets 0x0800 and `SOURCES` DX=7 → it does.
- DrvBitBlt fix — `BITBLT.C` null-guards BOTH psoDst and psoSrc in the
  ENABLE_LOG_FILE block, mirroring the SLI_AA block (commit a03a9fe).

**Verified against the fresh build (objdump):** DdBlt now loads `g_pHndlList`
(0xcdabc) and walks `ppTxtrHndlList[0]` count-compare (source lines 602-619) with
**zero** naked `mov 0x510` derefs; DrvBitBlt at +0x4A does `test %edi,%edi; je`
before `mov (%edi),%eax`. The OLD/crashing binary has NEITHER. So a rebuild +
redeploy of 3dfxv3d.dll fixes .124 (deploy left to the operator).

**Clean-room parallel:** fxd3ddd `Dd_Blt` (retro-agent `scripts/3dfx/driver/nt/
enable.c:1076,1109,1132`) already guards this class — null-checks `dst`/`dst->lpGbl`
and requires `src && src->lpGbl` before any source deref, returning NOTHANDLED on
a fill with no source (the M4c-2 hardening).

**Regression (new):** `tests/codegen_8e_guards.py` disassembles the linked DLL and
asserts BOTH fixes are in the CODEGEN (DdBlt refs g_pHndlList; DrvBitBlt tests edi
before deref) — catches a stale-obj link OR a DX<7/LF=0 preprocessor regression
that leaves source "fixed" but the binary crashing (exactly the .124 mode). Wired
into `test_built_artifact.sh` (+ bitblt/ddblt32 stale-obj checks). Validated:
PASS on the fresh build, FAIL on the crashing binary. Source-invariant asserts
for both already existed (`test_source_invariants.sh` #5d, #5f).

**Gotcha:** an XP "small memory dump" is NOT a user-mode minidump — DllBase lives
in the `_TRIAGE_DUMP` driver list (76-byte records, name field = a FILE-OFFSET
into the string pool, not a VA). And with `/ALIGN:0x40` the whole image maps 1:1
(RVA==file offset), so you can objdump the on-disk DLL directly at the RVA.

## DOS Game Manager built + verified in DOSBox-X (2026-07-28)

New `retro-agent/scripts/dosgames/`: DOSGAME.EXE (Open Watcom 16-bit TUI) +
host-side catalog/HTTP-bridge/tile tooling. Verified end-to-end headlessly
(DOSBox-X mingw under Wine on private Xvfb :77 — dosbox-staging Linux builds
hard-require GLX and abort on Xvfb). Full LAN install proven in emulation:
NE2000+slirp → Crynwr packet driver → mTCP DHCP → HTGET zip from
serve_dosgames.py (port 8181, systemd user service) → UNZIP → playable.
Deployed to share `…\Retro Automation\dosgame\`; install queued for .243.
Hard-won: (1) Watcom large-model **>64K static array silently wraps the data
segment** — no warning, corrupt entries past ~#420; (2) share zips have long
filenames → DOS 8.3 mangling breaks drive-letter copies, HTTP fetch is the
only reliable path; (3) DOSBox-X AUTOTYPE delivers enter/tab/chars but NOT
esc/F-keys — automate tests by timeout + file assertions. Survey of all 3,795
share DOS archives: install.exe/setup.exe/install.bat at zip root covers 96%
of installer archives; 2,893 zips are flat-root ready-to-extract.

## Share deploy trap: exe launched FROM the share locks its own update (2026-07-28)

Publishing retro_chat v0.14.0, the latest pointer `…\Retro Automation\retro_chat.exe`
was un-overwritable/un-renamable/un-READABLE (Access denied even as `admin`),
and gvfs showed the dentry as `??????????` / EINVAL. Root cause: **someone had
launched `retro_chat.exe` directly from `Z:\` on .145** — the running image
holds the share file open, and an earlier delete had put it into Samba
delete-pending, which blocks ALL new opens of that name until the last handle
closes. Diagnosis path that worked: per-box `net use Z: /delete` — the box that
refuses with "device is being accessed by an active process" is the holder; then
`wmic process … get ExecutablePath` found `Z:\…\retro_chat.exe`, PROCKILL freed
it (the pending delete then completed and the name freed up). Lessons:
- never run fleet exes from the share; copy local first (autoupdate does this).
- curl smb:// with the keyring creds (admin) is the reliable publish path when
  gvfs misbehaves; verify by md5 round-trip download.
- chat auto-update compares SIZE only (not .ver), so a temporarily mismatched
  `.ver` sidecar can't loop the fleet.

Also this session: retro_chat **v0.14.0** — Pentium-1 CPU fix (spinner was a
full erase+redraw every 150ms; now one WriteConsoleOutputCharacter cell per
500ms at below-normal priority) + startup now WAITS for the agent ("Waiting for
the retro agent to start...") instead of exiting when the chat wins the boot
race. Guard tests: `retro-agent/tests/python/test_retro_chat_p1_behavior.py`.

## fxD3D gbkernel: M4d bring-up-ladder tool built — fxdbg.exe (2026-07-27)

The clean-room fxD3D kernel Glide backend (retro-agent `scripts/3dfx/driver/nt/`,
gbkernel + escape ladder) had the kernel-side `FXDBG_*` DrvEscape handler
(`gbkdebug.c/.h`) but NO user-mode driver for it — M4d couldn't be run even with
a driver on-card. **Built `driver/nt/fxdbg/fxdbg.c`**: `CreateDC("DISPLAY")` +
`ExtEscape` over the shared `gbkdebug.h` ABI, one subcommand per rung
(`support|probe|clear|tri|tex|readback|ladder`), `readback` writes a 24bpp BMP
from the 16bpp-565 rect. Compile-verified (mingw, PE32). Added `selftest.c`
built `-m32` so `unsigned long` is 4 bytes (the i386 driver ABI) — pins opcodes,
magic, and every wire-struct size/offset so a `gbkdebug.h` field edit fails the
build, not the box. Wired into `make -C scripts/3dfx test` (all green).

- **Gotcha:** the host default `unsigned long` is 64-bit (LP64) — an ABI guard
  for an ILP32 driver struct MUST build `-m32`, or every `sizeof` is doubled.
- **M4d is now gated only on hardware:** deploying `fxd3ddd.dll` to .124 is a
  physical-recovery risk (experimental kernel display driver) — needs explicit
  operator go-ahead before flashing + running `fxdbg ladder`.

## CS menu cursor invisible in fullscreen GL — SOLVED: vgui_emulatemouse (2026-07-25)

**GoldSrc's menu cursor is the Windows OS cursor by default**, and in exclusive
fullscreen 3dfx GL the OS cursor overlay is never composited over the 3D scanout
→ menu renders, cursor invisible. **Fix: `vgui_emulatemouse "1"`** (in
`cstrike\userconfig.cfg` — WON auto-execs it and, unlike config.cfg, doesn't
overwrite it) makes the engine draw its OWN software cursor into the GL frame.
Verified at **1024×768×16 OpenGL** on our retrogl: glReadPixels `snapshot`
capture shows the white arrow in-frame (framebuffer captures never contain the
OS cursor, so an arrow in the capture IS the software cursor — clean proof).

- **Self-capture trick for BCShield builds** (UIKEY + GDI both useless in
  fullscreen Glide): a `wait`-chain + `snapshot` in **userconfig.cfg** fires a
  few hundred frames after startup → `cstrike\Snapshot0000.bmp` of the live menu.
  (My earlier attempt via `cstrike\autoexec.cfg` did NOT run — this build execs
  userconfig.cfg, not autoexec.cfg.)
- CS at 1024×768: registry ScreenWidth/Height + `-w 1024 -h 768`; retrogl.log
  confirms `res enum 12 (1024x768)` + context SUCCESS.
- **CS `-d3d` at 1024×768 WORKS — but ONLY with a settled 16bpp desktop.**
  On a 32bpp desktop it fails clean ("video mode not supported → software
  mode") — Voodoo3 D3D is 16-bit-only. Sequencing matters: setmode to
  1024×768×16 must complete BEFORE launching hl (`setmode` then launch in the
  same batch works; a racy setmode+launch from separate connections produced a
  false sw.dll revert). Verified: EngineDLL stayed `hw.dll` through a full
  bounded run + qconsole shows the engine past video init into sound init.
- **-d3d fullscreen WEDGES .124's network for minutes while running** (vintage
  HAL trait; recovers when hl.exe dies). Fine for local play; hostile to remote
  automation. ALWAYS use a fully self-contained on-box batch for -d3d tests
  (16bpp setmode → launch → ping-wait → taskkill → setmode 32bpp back), and
  queue a `taskkill` via the daemon task queue as the recovery net. Note the
  final setmode-32 needs a few seconds' wait after the kill or it doesn't take.

---

## MOHAA CD-lock SOLVED + RA2 renders on Voodoo3 (2026-07-24)

**MOHAA now launches + renders** on our OpenGL stack. Three stacked fixes:
1. **CD copy-protection (SafeDisc):** mount the owned disc image via DAEMON Tools
   — but `.124` is **dual-boot with Windows on D:**, so ONLY
   `D:\Program Files\D-Tools\daemon.exe` is the registered DT; the **C:\ copy
   throws "Product not installed!"** on every `-mount` (this wasted a long
   detour). DT 3.47 has **no CLI mount syntax difference** issue — it was purely
   the wrong (C:) binary. Mount: `start "" /d "<D:\...\D-Tools>" daemon.exe
   -mount 0,<image>` → G: shows `MOHAA_DISK1`; the plain mount satisfies MOHAA's
   SafeDisc check (no separate emulation toggle needed). Disc staged `D:\d1.iso`
   (from `Z:\Games\Windows XP\...Disc 1.iso`).
2. **"0 files in pk3 files":** the launch working-dir must be the real path —
   the 8.3 short name for `EA GAMES` is **`EAGAME~1`**, NOT `EAGAMES`; a wrong
   short path set fs_basepath to `D:\` → 0 pk3s → "couldn't load default.cfg".
   Launch with the full quoted path: `start "" /d "D:\Program Files\EA GAMES\
   MOHAA" MOHAA.exe` (NO `+set` cvars — the Ritual build crashes on cmdline
   r_mode/logfile/gldriver).
3. **GL:** deploy our retrogl as game-local **`opengl32.dll`** (same KnownDLL
   trick as CS — MOHAA's engine imports opengl32). Verified: retrogl.log shows
   `grSstWinOpen: returned <nonzero>` + `wglCreateContext: SUCCESS` for MOHAA.exe,
   fullscreen 640×480×16, proc → 32MB (game data loaded).

**Red Alert 2 runs + renders on the Voodoo3** (`C:\Games\...Red Alert 2...V2\RA2`):
the "Win10 Fixed" repack bundles the **aqrit ddraw wrapper** (`ForceDirectDrawEmulation=1`,
`SingleProcAffinity=1` — good for the single-core P3). Verified end-to-end:
main menu → Single Player → Skirmish setup → mission load → **live in-game
render** (iso terrain, Soviet units, fog, sidebar) at 800×600. No crash — the
known SSE2-`wsock32.dll` P1/P3 hazard (local 22528-B copy) did not trigger on
this repack. RA2 is 2D DirectDraw, not 3D — it uses the Voodoo3's 2D path.

---

## CS/GoldSrc OpenGL SOLVED — game-local opengl32.dll (2026-07-24)

**CS 1.6 (GoldSrc 1.1.2.5) now runs OpenGL on our retrogl.** GoldSrc does NOT use
the gldrv/3dfxgl.dll MiniGL LoadLibrary path (proven: our DllMain never fired for
`3dfxgl.dll` under either the Steam-emu 1.1.2.5 OR a WON 2001 build). Its `hw.dll`
uses the **statically-imported `opengl32.dll`**. The unlock: **`opengl32` is NOT
in .124's KnownDLLs list** (`HKLM\SYSTEM\CCS\Control\Session Manager\KnownDLLs`
has no `opengl32` value), so a **game-local `opengl32.dll` DOES load** (game dir
before system32). Deploy our retrogl AS `<CS>\opengl32.dll` (back up the original
first) → GoldSrc loads OUR opengl32 → `grSstWinOpen` succeeds →
`wglCreateContext: SUCCESS` for `hl.exe`, and **EngineDLL stays `hw.dll`** (GoldSrc
reverts it to `sw.dll` on ANY GL failure — non-revert is the GoldSrc-side success
signal). Config: `EngineDLL=hw.dll`, `EngineGLDriver=opengl32.dll`, `EngineType=2`,
Screen 640×480×16, launch `hl.exe -game cstrike -gl`. Needs the **787KB glide** in
the CS dir too (the 920KB build hangs — see below).

- This is why "CS doesn't work in OpenGL" persisted: the game-local `opengl32.dll`
  was MS's/software (or a stale build), and instrumenting via `wglGetProcAddress`
  was a red herring — GoldSrc resolves via kernel32 GetProcAddress, invisible to a
  per-call tracer. The **DllMain PROCESS_ATTACH** line (retrogl 0.1.33) is what
  finally distinguished "never loaded" from "loaded but failed".
- Q3/Q2/RtCW load our retrogl by an explicit **non-opengl32 name** (`retrogl.dll`,
  `3dfxgl.dll`, `gl/openglv5.dll`) via their own `r_glDriver`/`gl_driver` cvar;
  GoldSrc has no such cvar so it needs the `opengl32.dll` name. Two different
  load mechanisms, same retrogl DLL.
- **MOHAA** renders on our stack too (qconsole.log: our Mesa/3dfx extensions,
  `GL_MAX_TEXTURE_SIZE 256`, dual-TMU, `MODE 6 1024x768`) but the current disc is
  **CD-locked** ("Cannot locate the CD-ROM") — a no-CD/provisioning gate, not a
  driver problem. WON Half-Life is likewise gated on a **CD-Key** dialog.

---

## Games-OpenGL-broken ROOT CAUSE: wrong glide3x build (2026-07-24) — SOLVED

**REGRESSION ROOT-CAUSED (2026-07-25): the 920,157-byte DLL is NOT a source
regression and NOT a debug build — it is the `FX_GLIDE_HW=h5` (Voodoo4/5
Napalm) glide3x.** `voodoo-cleanroom/build-stack.sh` builds h5 FIRST and names
it **`out/glide3x.dll`** (the deploy-expected name); the Voodoo3 build is
`out/glide3x_h3.dll` (Makefile.mingw's default HW is also h5). Both were built
Jul 23 10:12 (h5 :22, h3 :27 — PE timestamps). Evidence: 920 KB build contains
Napalm-only strings (`FX_GLIDE_2PPC`, `FX_GLIDE_AA2/4/8_OFFSET_*`, Voodoo4/5500/
6000 board table, `Services\3dfxvs`); .text 0x43084 vs h3's 0x2b1a4; identical
393-export surface (why it drop-in loaded). It hangs/crashes in grGlideInit
because **all four verified bring-up fixes were committed to the h3 tree only**
(a71eb3f TLS `%fs:`→TlsGetValue + lost-context fallback, 8b6eb5f GETLINEARADDR
prime, 2387787 zero-base guard, a73a159) — h5's `fxglide.h` still has the raw
`%fs:` TLS read and h5's minihwc still ALLOCCONTEXTs unmapped → NULL base. The
glide clone (`glide-devel-sezero` @ a71eb3f) is clean; a from-scratch h3 rebuild
via the build-stack.sh recipe reproduces the good DLL **byte-identically except
8 link-timestamp/checksum bytes** (787,186 B, same 393 exports incl. dual-ABI
`_gr*` aliases) → `out/glide3x_rebuilt_fixed.dll`. Rule: **deploy glide3x_h3 to
Voodoo3 boxes; never ship the h5-named `out/glide3x.dll` artifact to .124**
(port the h3 fixes to the h5 tree before any Voodoo5 use of our glide).

**Every "OpenGL doesn't work" symptom on .124 traced to the WRONG glide3x, not
the retrogl ICD.** `voodoo-cleanroom/out/glide3x.dll` had been rebuilt to a
**920,157-byte** build whose **`grGlideInit()` hangs/crashes on the Voodoo3**.
The retrogl (MesaFX ICD) calls `grGlideInit` inside `fxQueryHardware()` on the
FIRST `wglDescribePixelFormat` (via `pfd_tablen`→`fxMesaSelectCurrentBoard`), so
the game dies at GL-init with the ICD's attach-banner logged and nothing after —
looked exactly like an ICD bug. It is NOT: with the **787,186-byte** production
glide the SAME retrogl runs clean through `grSstWinOpen` → `wglCreateContext:
SUCCESS`. **Q3 CONFIRMED: `GL_RENDERER: Mesa Glide v0.62 Voodoo3 (tm)
[voodoo-cleanroom 0.1.32]`, map+cgame rendered.**

- **Ship the 787,186-byte glide.** `out/glide3x.dll` is now that build (md5
  f42b0b49710bb5ef8b052abce5d4fb6e); the 920 KB one is quarantined as
  `out/glide3x_920157_debug_HANGS_grglideinit.dll`. There is a **regression in
  our clean-room glide between the 787 KB and 920 KB builds** (grGlideInit) —
  investigate separately; do NOT deploy the 920 KB build to any box.
- **Diagnostic path that cracked it:** instrument the retrogl (`fxrlog.h` →
  `C:\retrogl.log`), run a Q3-engine game (standard WGL path logs every step),
  read where it stops. GoldSrc's engine bypasses the ICD's WGL entry points so
  it logs nothing — use a Q3-engine game to exercise/verify the ICD.
- **GDI SCREENSHOT of Voodoo3 glide-fullscreen = garbage** (reads desktop FB, not
  the 3D overlay). Prove rendering with the in-game `GL_RENDERER` / a timedemo,
  never a screenshot.
- **Every game dir needs the 787 KB glide** (glide3x is NOT a KnownDLL, so the
  game-local copy wins) — fleet had mixed builds scattered everywhere.

---

## fxD3D M4d bring-up attempt #1 — deployed, NOT yet activating (2026-07-24)

`fxd3ddd.dll` (33 KB native PE, exports DrvEnableDriver) deployed to .124 but did
NOT become the active display driver over two reboots. Box stayed HEALTHY (no
BSOD) + fully recovered — the chassis review held. Hard-won mechanism notes:

- **Active display-DLL key = `HKLM\SYSTEM\CurrentControlSet\Control\Video\
  {B9F859EE-ACEA-46E1-B07C-6334E6BF65AB}\0000\InstalledDisplayDrivers`**
  (REG_MULTI_SZ) — the ACTIVE video device. NOT `Services\3dfxvs\Device0`
  (separate copy; \Device\Video0→it but editing it alone did nothing). Set BOTH.
  Swap+recover both ways: `reg add "<key>" /v InstalledDisplayDrivers
  /t REG_MULTI_SZ /d "fxd3ddd|3dfxv3d" /f` (no reboot to set; reboot to apply).
- **Two reboots keys=fxd3ddd → `QUERYESCSUPPORT`=0** (ExtEscape on DISPLAY DC, via
  `D:\fxdbg.exe probe` → `C:\fxdbg.txt`): fxd3ddd's DrvEscape not reached ⇒ fxd3ddd
  NOT active. DrvEscape IS in the DRVFN table (chassis.c:595). Box healthy 1024×768×32.
- **Rename-based file-lock test is USELESS** — Windows allows renaming an in-use
  file (only DELETE is blocked). Could not confirm load-vs-init-fail this way.
- **Recovery PROVEN**: restore both keys→`3dfxv3d` + REBOOT → vintage back,
  accelerated, agent alive. .124 survived 3 reboots clean. Autologon intact
  (voidsstr/password) so the agent always returns even on a black screen.
- **NEXT to unblock:** (1) add init-progress instrumentation to fxd3ddd
  (registry-marker writes at DrvEnableDriver entry + each PDEV/EnableSurface step
  — the H5 "RLog" pattern) so a deploy shows IF it loads + WHERE it fails; (2)
  check `iDriverVersion` in DrvEnableDriver (NT4 0x20000 vs an NT5 value XP SP3 may
  demand); (3) likely need a real SetupAPI/PnP install (deploy-3dfx-driver skill /
  updrv.exe) — the vintage 3dfxv3d was probably PnP-installed, not a bare reg-swap.
  Staged on .124: `D:\WINDOWS\system32\fxd3ddd.dll`, `D:\fxdbg.exe`, `C:\fxdbg.txt`.

## fxD3D M4c-1: backend wired to the card + on-card bring-up ladder (2026-07-24)

`fxd3ddd.dll` now brings the Voodoo3 up from the chassis and ships the
escape-driven ladder that will validate the kernel backend on-card at M4d
(before D3D drives it). All 15 compiles `EXIT=0`, `LINKEXIT=0`
(`scratchpad/build_fxd3d.sh`); `make -C scripts/3dfx test` all-PASS. Hard-won
points:
- **BAR0 comes from `IOCTL_VIDEO_QUERY_PUBLIC_ACCESS_RANGES`, VRAM from the FB
  map.** `chassis.c DrvEnableSurface` → `fxchassis_attach_backend`: pick the
  first memory-space public range (`MappedInIoSpace==0`, non-null VA) as BAR0;
  `vramBytes = ppdev->vmi.VideoRamLength` (already filled by
  IOCTL_VIDEO_MAP_VIDEO_MEMORY — no separate VRAM query needed). Attach is
  **non-fatal**: on failure log + keep a 2D-only surface, never fail the enable.
  `DrvDisableSurface` detaches then `IOCTL_VIDEO_FREE_PUBLIC_ACCESS_RANGES`.
- **BAR1 non-cached is a MINIPORT CONTRACT, not something the display DLL can
  set.** `IOCTL_VIDEO_MAP_VIDEO_MEMORY` exposes no cache attribute; the chassis
  documents + relies on the paired `3dfxvsm.sys` mapping BAR1 non-cached
  (gbk_mmio.h hard requirement — GBK_WMB is a no-op fence valid only there).
  Confirm on-card at M4d via `FXDBG_PROBE`+`FXDBG_CLEAR`; if write-combining,
  grow `GBK_WMB` an `sfence`.
- **Desktop stride ≠ 3D stride.** `gbkernel_attach` gained a `desktopStride`
  param; `gb_swap`'s blit-present **dst** uses `lDeltaScreen` (desktop pitch),
  not the 16bpp color-buffer stride (M4b-2 minor #2). 32bpp dst-pixfmt convert
  is `TODO(fxd3d M4c-2)`.
- **DrvEscape bring-up ladder (`gbkdebug.c`, opcodes `0x3DF0..`), NONE needs
  D3D:** PROBE (status+cmdFifo regs+layout, no draw) → CLEAR (FASTFILL+swap) →
  TRI (gouraud PKT3) → TEX (PKT5 checker + textured quad) → READBACK (copy a
  BAR1 rect back so the agent verifies pixels without a GDI screenshot). Wired
  `INDEX_DrvEscape`; driven from user mode by `ExtEscape` on the display DC.
- **FP bracket at the DDI/ladder entry (M4b-2 minor #9):** `d3d_DrawPrimitives2`
  wraps `fxd_dp2_execute_real_cb` in one `EngSave/RestoreFloatingPointState`
  region; TRI/TEX rungs bracket their `(float)` casts + textured ST in
  `gbk_fpu_enter/leave`. `gb_tex_bind` is FPU-free (raw-bit ST scales) so it's
  covered without a bracket; the outer + gbkernel's internal per-batch brackets
  nest cleanly.
- **`gbstub.c` (no-hw fallback) had to gain `gbkernel_attach/detach` +
  `gbkernel_dbg_*` stubs** now that chassis.c/gbkdebug.c reference them, else the
  documented no-hardware smoke link breaks. Stubbed attach returns -1 (→ chassis
  degrades to 2D-only, same as a real attach failure). C89-clean under mingw.

## fxD3D M4b-2: kernel MMIO transport landed — full driver LINKS with the REAL backend (2026-07-24)

`gbstub.c` retired from the default build; `fxd3ddd.dll` now links
`driver/nt/gbkernel.c` + the four verified `gbk/gbk_*.c` (all compiles EXIT=0,
LINKEXIT=0 via `scratchpad/build_fxd3d.sh`; `make -C scripts/3dfx test` still
all-PASS). New: `gbk/gbk_mmio.h` (`GBK_WR32`/`GBK_RD32` volatile + `GBK_WMB`
fence hook), `gbkernel.c` (transport + full `gb_*`), `gbkernel.h`
(`gbkernel_attach`/`detach` for M4c). Hard-won points:
- **IO/CMDAGP registers are DIRECT PIO, never FIFO-routed.** The 10-store
  CMDFIFO init and `miscInit0` Y-origin go straight to BAR0; ONLY 2D/3D
  register + memory writes ride the ring. Routing the FIFO-arm through the
  FIFO would deadlock (it isn't live yet).
- **Every FIFO/status poll MUST be bounded, and a too-big single packet must
  fail — not just STALL.** `gbk_fifo_make_room` faults if `nBytes` exceeds one
  usable lap (else NEED_WRAP recurs forever without ever hitting the stall
  cap — it doesn't increment the stall counter). Cap-hit → `gbk_fault()`
  disables the FIFO (`baseSize=0`) and latches `faulted` so no further MMIO
  is issued; a wedged card can't hang win32k (design risk #1).
- **Untextured draw path is FPU-free.** Vertex colors come from an
  integer-built IEEE-754 bit table (`gbk_ub_to_f32bits`), x/y/ooz/oow are raw
  dword copies (`*(h3u32*)&f`). The lone float arithmetic is textured
  perspective-ST (`s*texW*oow`), bracketed per design risk #4.
- **VC6 warns C4146 at h3hw.h:358/379** — that's the *intended*
  `H3HW_MASK_IS_UNSIGNED` compile-assert (`-(unsigned) stays >0`), pre-existing
  and harmless; the new files are warning-clean.
- **Twice-stable readptr:** `gbk_hw_readptr` samples `readPtrL`, reads `status`
  between the two samples (as `_grHwFifoPtr` fifo.c:1082-1086), and returns the
  RAW register value — exactly what `gbk_fifo_update_read` subtracts
  `fifoOffset` from. Don't pre-normalize it.

## fxD3D M4b-1: gbkernel pure-logic core implemented — glide-source corrections vs the design doc (2026-07-24)

Implemented + exact-value host tests all green (`make -C
retro-agent/scripts/3dfx/driver/nt/gbkernel-test` → 4/4 PASS; mutation-probed:
dropping the FIFO −4 margin or the color-buffer parity adjust fails the suite).
Three places the open glide source differs from a naive reading of the design
doc — trust these, they'd have been hardware hangs:
- **`hwcInitFifo` is 10 ordered stores, not "9 writes"** (minihwc.c:1634-1663):
  baseSize=0 (disable) FIRST, then baseAddrL(=start>>12), readPtrL, readPtrH,
  aMin, aMax (both start−4), depth, holeCount, cmdFifoThresh, and baseSize-arm
  LAST (`((len>>12)-1)|SST_EN_CMDFIFO`, holes ON). The design's "9" counts
  aMin=aMax as one item.
- **Linear `calcBufferSize` is NOT page-rounded** (minihwc.c:3725-3745:
  `bufSize = (xres<<1)*yres` exactly). Buffers get bit-12 page-PARITY
  adjustment during the top-down carve (color even / aux odd, :1449-1492) —
  start addresses are NOT otherwise 4K-aligned (e.g. 800x600 col0 =
  0xD3FE00-style values are normal and hardware-correct).
- **`kSetupCullPositive == 0x00`** (fxcmd.h:544-551): CW/positive cull is
  `kSetupCullEnable` (0x02) alone; CCW/negative adds 0x04; cull-off is
  `kSetupPingPongDisable` (0x08) alone (_grUpdateTriPacketHdr
  gglide.c:2717-2726). Also: glide's GLIDE_TRI_CULLING clears hw-cull for
  independent tris (sw cull instead) — deliberately NOT lifted; kernel uses
  hw culling per design §2.
- **FIFO wrap accounting conservation** (why it's exact): at a writer wrap
  `roomToReadPtr -= roomToEnd` over-charges by (C−w), and when the reader
  later takes the same JMP the update credits a full lap C instead of w
  (fifo.c:944) — the two errors cancel exactly. Verified by a 20k-op
  randomized reader-model test (byte-exact overwrite detection).

## fxD3D M4b-1: gbkernel pure-logic scaffold; h3 headers NOT vendorable verbatim (2026-07-24)

The gbkernel design's "vendor h3regs.h/h3defs.h/h3gdefs.h verbatim" idea fails
self-containedness: `h3regs.h` uses glide's `FxU32` (only typedef'd there under
`#ifdef _H2INC`, h3regs.h:42-44) and expresses registers as volatile structs
(no byte offsets), and `h3gdefs.h` does `#include "cmddefs.h"` which exists
only in the glide tree's **h5** dir, not h3. Extracted instead into
`retro-agent/scripts/3dfx/driver/nt/hw/h3hw.h` — self-contained, every define
cited file:line, byte offsets computed from the all-FxU32 struct walks and
cross-checked against the design doc's §0 list (all matched). Host-test
scaffold: `driver/nt/gbk/` (gbk_packet/layout/state/fifo.c + gbk.h) +
`driver/nt/gbkernel-test/` (`make` = build+run, PASS/FAIL per module). Module
objects compile with `-std=c89 -pedantic -Werror -nostdinc` (no-CRT enforced
on host) and cross-compile clean under `i686-w64-mingw32-gcc`. Make gotcha:
a phony target named `build` collides with a `build/` output dir — renamed dir
to `obj/`.

## fxD3D M4a: REAL DX7 DP2 stream translator in-tree, tested, linked (2026-07-24)

`d3dhal/d3dhal_dp2real.c` + `include/fxd3d_dp2.h` (`fxd_dp2_execute_real`) now
parse the runtime's ACTUAL `D3DHAL_DP2COMMAND` stream (4-byte packed headers,
separate FVF vertex buffer) straight into `fxd_set_renderstate/fxd_set_tss/
fxd_draw` — the simplified `fxd_dp2_execute`/`fxd2_hdr` path stays intact for
the legacy tests. Wired into `driver/nt/enable.c` `d3d_DrawPrimitives2` with
the NT-correct surface deref (`lpDDCommands`→`PDD_SURFACE_LOCAL`→`lpGbl->
fpVidMem`; `lpVertices` raw only under `D3DHALDP2_USERMEMVERTICES`), the
`D3DERR_COMMAND_UNPARSED`+`dwErrorOffset` protocol, `lpdwRStates` mirroring
(<768), and a `GUID_D3DParseUnknownCommandCallback` stash in `DdGetDriverInfo`.
Host test `test/test_dp2real.c` covers the happy path (all tri forms + lines +
points, FVF 0x1C4 and a 28-byte 0x144 stride) plus malformed-input hardening
(truncated header/operands, VB overrun, bad index, unknown op err_off, NULL/
zero-len, bad FVF). `make test` green (3 host tests), mingw winobj green, Wine
DDK `clfxd3d.bat` all EXIT=0 + LINKEXIT=0, zero warnings.

- **Comment gotcha that broke the build:** writing `D3DHAL_DP2*/D3DDP2OP_*` in
  a C block comment — the `*/` in the wildcard TERMINATES the comment and the
  rest of the header parses as garbage (cascaded into bogus `FxU8` errors from
  glide.h). Never put `*/` glob patterns inside `/* */` comments.
- DP2 walk safety pattern that satisfied gcc -Wextra AND VC6 /W3 at once:
  byte-composed LE reads (no casts, no alignment assumptions), per-command
  `need > avail` checks, contiguous-run precheck `vrange_ok` for non-indexed
  prims, per-index `vfetch` bound for indexed, walk always advances ≥4 bytes.

## fxD3D NT display driver `fxd3ddd.dll` now LINKS — clean-room chassis written (2026-07-24)

The clean-room fxD3D NT/2000/XP display driver (`scripts/3dfx/`, the open
Glide-GPL+public-DDK experimental tree — NOT the vintage H5 lane) now links a
complete `fxd3ddd.dll` under the Wine W2K+DX7 DDK. Build loop:
`scratchpad/build_fxd3d.sh` → `clfxd3d.bat` (VC6 `cl`/`link`), LINKEXIT=0.

- **`DrvEnableDriver` was the sole reported unresolved** only because the linker
  builds the `.def` exports file FIRST and aborts (LNK1141) before resolving
  body symbols. Providing `DrvEnableDriver` uncovered **21 more** pre-existing
  unresolveds (the d3dhal core's `gb_*` Glide-backend calls + CRT `malloc/calloc/
  free`). A one-unresolved link is not necessarily one-away from linking.
- **New clean-room files (`driver/nt/`):** `chassis.c` = the framebuffer 2D/PDEV/
  modeset half + the `gadrvfn[]` DRVFN table + `DrvEnableDriver/DrvDisableDriver`
  (unaccelerated DDK "framebuf" pattern, hooks nothing → GDI draws into the
  miniport-mapped linear FB). DDraw enable pair + `Dd*` stubs + `DdGetDriverInfo`
  (answers `GUID_D3DCallbacks3` with `DrawPrimitives2`) added to `enable.c`.
- **`/Gz` gotcha:** the DDK build defaults to `__stdcall` (`-Gz`), so backend
  symbols decorate as `_gb_*@N`; CRT names stay `__cdecl` (`_malloc`). Any shim
  must match the decoration (backend stubs compiled with the same flags;
  `crtshim.c` declares `__cdecl` explicitly).
- **CRT shim:** native `-nodefaultlib` driver has no CRT → `crtshim.c` maps
  `malloc/calloc/free` onto `EngAllocMem/EngFreeMem` (declared locally to avoid
  pulling `<windows.h>`'s CRT prototypes and colliding).
- **`ntddvdeo.h` is NOT on the default DDK INCLUDE** — it lives in
  `w2kddk/src/video/inc`; added that dir to `clfxd3d.bat` INCLUDE. It also needs
  `<devioctl.h>` included first (CTL_CODE / FILE_DEVICE_VIDEO / METHOD_BUFFERED).
- **Genuine blocker / next milestone (M4):** the real driver-side Glide backend
  (Glide minihwc/cinit compiled in) and real DDraw/D3D bodies. `gbstub.c` is a
  link-time PLACEHOLDER (all `gb_*` no-ops, `gb_tex_create`→NULL); the existing
  `d3dhal/glidebackend.c` is user-mode-only (opens a GDI window + glide3x) and is
  NOT linkable into a subsystem:native driver. Every stub is `TODO(fxd3d M4)`.
- Host unit tests (`make -C scripts/3dfx test`) stay green — all new code is under
  `#ifdef HAVE_DDK`; no portable-core / `!HAVE_DDK` path touched.

## Direct3D on the Voodoo3 — root cause of GoldSrc "video mode not supported" (2026-07-23)

Diagnosed live on .124 + against the H5 source. The vintage H5 **D3D HAL WORKS**;
the GoldSrc failure is a **hardware ceiling**, not a driver bug.

- **DDraw mode enumeration is COMPLETE.** A live `IDirectDraw::EnumDisplayModes`
  on .124 lists 640×480×16 (RGB **565**, Rmask 0xf800), 800×600×16, and the full
  8/16/32-bpp matrix 320×200 … 1600×1200. The mode GoldSrc wants is present.
- **The D3D HAL device creates fine — at 16-bit.** A DX7 probe
  (`DirectDrawCreateEx` → `SetCooperativeLevel(EXCL|FS)` →
  `SetDisplayMode(640,480,16)` → primary+flip+3DDEVICE surface → QI `IDirect3D7`
  → `CreateDevice(IID_IDirect3DHALDevice)`) returns **DD_OK at every step** and
  creates a HAL device. So the vintage H5 D3D HAL is functional.
- **ROOT CAUSE = Voodoo3 is 16-bit-3D-only.** `BuildD3DCaps` sets
  `dwDeviceRenderBitDepth = DDBD_16` **only** (H5 `D3INIT.C:3088`; `DDBD_32` is
  gated behind `IS_NAPALM`/VSA-100 at `:3155`). XP desktop is 32bpp; GoldSrc's
  D3D renderer matches the 32-bit primary and asks D3D for a **32-bit** render
  target → no matching HAL device → "the specified video mode is not supported"
  → software fallback. The Avenger core physically renders 16-bit (22-bit
  post-filter → 16-bit buffer); there is **no 32-bit 3D path** — adding DDBD_32
  would advertise silicon that doesn't exist. **Not driver-fixable.**
- **FIX = 16-bit desktop.** `ChangeDisplaySettings` to ×16 succeeds live
  (helper: build `setmode.c` with `-luser32 -lgdi32`). Then the D3D device's
  DDBD_16 matches the primary. (No 5:5:5 mode exists — only 565 — so any app
  demanding a 555 primary would also fail; GoldSrc uses 565, fine.)
- **SEPARATE BLOCKER — CS `-d3d` FULLSCREEN WEDGES the box for ~2-3 min** (agent
  unreachable, recovers when hl.exe dies), even at 16-bit. The DX7 probe (create
  device, no frame render, RestoreDisplayMode, exit) did NOT wedge — so the hang
  is in the **fullscreen D3D render/flip loop**, not device creation. Windowed
  `-d3d` on the plain CS surfaced the HL Autorun (that install's hl.exe chains to
  it) — inconclusive; multiple CS installs on the box (`Program Files\Counter-strike`,
  `Bcs16 Romania\Counter-Strike 1.6`, `Sierra\Half-Life`) muddy game-specific tests.
- **Bottom line:** on the Voodoo3, **OpenGL (our clean-room MesaFX+Glide) is the
  correct 3D path** — it works, is fast, and renders CS. D3D is 16-bit-capped and
  its fullscreen path hangs. The clean-room **fxD3D** HAL (`scripts/3dfx/d3dhal/`,
  D3D→Glide) is the way to put D3D in our repo AND likely dodge the H5 fullscreen
  wedge by reusing Glide's working fullscreen path — but it needs the loadable
  display-driver chassis (2D+DDraw+modeset) written + DDK-built (M3), then a
  risky display-driver swap. Core (M1/M2) + DDI glue done + host-tested.

## Benchmark matrix + game gotchas (2026-07-21, our WFP driver, ICD 0.1.31)

Recorded to specpicks (retro_benchmark_runs, machine .124):
| game | 640×480 | 800×600 | 1024×768 |
|---|---|---|---|
| Quake II (`q2-timedemo`) | 96.7 | — | 46.9 |
| Quake III (`q3-timedemo-four`) | 58.4 | 58.1 | 51.0 |
| RtCW (`rtcw-wolfbench`) | ~56 | (fn hardcodes 640) | — |
| Unreal Tournament (`ut-timedemo`) | ~30 | (needs .ini res set) | — |

**UT failure root cause (FIXED):** UT was returning None fps because the per-run
`taskkill /f` of each fullscreen game spawned a Windows Error Reporting
("X has encountered a problem") dialog; across a multi-game sweep these ACCUMULATED
and BLOCKED UT's Recovery-Mode launch dialog → UT never reached the menu → no
timedemo. Fix: **disable WER/Dr Watson** (`PCHealth\ErrorReporting DoReport=0
ShowUI=0`, `AeDebug\Auto=0`) — now baked into `run_bench.py preflight()`. Also
`ut_ensure_binds` now **auto-stages UTbench.dem** (was a silent missing-file fail).

**Sweep timeout gotcha:** a per-game `timeout` that kills run_bench mid-batch loses
ALL of that game's rows (the DB insert is at the end). Run one game+one mode+2 runs
per call (~4 min) so each COMMITS. RtCW's fn hardcodes r_mode 3 (640); UT ignores
`--modes` (resolution is in UnrealTournament.ini) — both need a small code change
for a real resolution sweep.

**MOHAA — CD-mount SOLVED (2026-07-21):** ISO is on the share at
`Z:\Games\Windows XP\Medal of Honor Allied Assault (2002) - Disc 1.iso` (+ Disc 2).
**Automated ISO mount** via `scripts/mount_iso.py <ip> "<space-free-iso>"` (also
`mount_iso()` in run_bench). DaemonTools 3.47 gotchas: (1) two D-Tools installs —
only the one on the ACTIVE Windows volume (**D:**) is registered; the C: daemon.exe
throws "Product not installed!". (2) daemon.exe is resident (tray) — launch DETACHED
(`start "" /d <dtdir> daemon.exe -mount 0,<iso>`); EXECW tree-kills it. (3) the
d347bus virtual-SCSI driver is already installed+running (creates the virtual CD
drives, F:/G:). (4) path must be SPACE-FREE (staged the ISO to `D:\ISO\MOHAA_CD1.iso`;
the share path has spaces). Verified: mounts to G: = MOHAA_DISK1, MOHAA's CD check
passes, MOHAA **renders the game** (7 threads, past the launcher). Only reads the CD
for verification (not during play), so no local copy strictly needed if a space-free
path is used.
**MOHAA fps STILL open:** MOHAA.exe is a launcher front-end (crash-recovery dialog →
"Play in Normal Mode" click, handled in the bench). The game uses **DirectInput**
(injected keys don't reach it) and **`+exec <cfg>` does NOT run** (verified: a
wait+quit cfg didn't quit) — Ritual's build has a non-standard config/console
mechanism. So a timedemo needs its config-exec path figured out OR a `.dm_` demo
obtained (MOHAA ships none; recording needs the console). `--game mohaa` mounts the
CD + launches + validates render; fps is the remaining bounded step.

**Carmageddon 2** uses **nGlide** (Glide→D3D wrapper), not our OpenGL ICD — would
test our D3D HAL path, not the ICD; and it's a racing game with no timedemo. Not a
clean ICD-benchmark add.

## ✅ SOLVED: voodoo3-wfp.inf loads our driver durably AND runs games (2026-07-21)

The **voodoo3-wfp.inf** (rename-files INF, PnP-installable) is the master unblock:
- Built from voodoo3.inf by renaming display→`3dfxv3d.dll`, miniport→`3dfxv3m.sys`
  (names not in any WFP catalog), dropping glide3x + CatalogFile, repointing
  ServiceBinary/InstalledDisplayDrivers. Lives in
  `toolchain-3dfx/dist/3dfx-voodoo3-wfp-20260721/`.
- PnP-install: `updrv.exe voodoo3-wfp.inf "PCI\VEN_121A&DEV_0005"`. Rebuilds the
  class-key config cleanly (InfPath=oem13.inf, Device0.IDD=3dfxv3d,
  ImagePath=3dfxv3m.sys) — NO corruption, NO WFP revert. (Gotcha: PnP defers the
  file copy to "reboot required" but leaves OLD files; copy our new
  3dfxv3d.dll/3dfxv3m.sys over the targets directly before reboot — they're
  rename-named so not WFP-tracked.)
- Result: **our driver loads** (VIDEODIAG drv_ver=`unknown`, not the in-box
  5.1.2001.0) AND **games run**: RtCW timedemo **54.4 fps** on our WFP-installed
  driver. The rename-NAME does NOT break Glide/games (my earlier "rename breaks
  games" was WRONG — those hangs were the in-box driver loaded + clobbered
  game-local ICD files, not the rename).
- ⇒ This is THE deploy method for our driver on a games box. Supersedes the
  "rename breaks games" caveat below.

Corollary (corrected): the earlier Q2/Q3 "hangs at GL context creation" were the
IN-BOX display driver, NOT clobbered game files. On our WFP-installed driver ALL
games work and match the morning numbers:
- Q2 96.6 fps @640 / 47.1 @1024 (exact morning match)
- Q3 58.6 @640 / 50.8 @1024
- RtCW 54.4-55.9 (wolfbench)
- MOHAA renders (needs CD1 ISO mounted via DaemonTools; no-CD patch optional)
⇒ The single root cause of the whole "games broken" saga was: our display driver
was not loaded (in-box was, via the config corruption + WFP). voodoo3-wfp.inf fixes
it. game-local ICD files were fine.

## Deployment & WFP (critical)

- **WFP silently reverts `D:\WINDOWS\system32\3dfxvs.dll` to the 2001 retail driver
  (689,216 B)** within ~15 s of any raw file swap. `SFCDisable=0xFFFFFF9D` +
  `SFCScan=0` do NOT disable WFP on retail XP. dllcache holds the catalog-validated
  retail pair: display `3dfxvs.dll` 689,216 + miniport `3dfxvsm.sys` 148,352.
- **Two reliable deploy methods:**
  1. **Rename method** (WFP-free): ship display as `3dfxv3d.dll` (not catalogued),
     set `HKLM\SYSTEM\CCS\Services\3dfxvs\Device0\InstalledDisplayDrivers=3dfxv3d`;
     miniport as `3dfxv3m.sys`, `Services\3dfxvs\ImagePath=system32\DRIVERS\3dfxv3m.sys`.
     Sticks across reboots. **CAVEAT: breaks the Glide path — games hang at
     `GLW_ChoosePFD`.** Fine for D3D/3DMark, NOT for OpenGL games.
  2. **PnP/SetupAPI install** (deploy-3dfx-driver skill): `updrv.exe voodoo3.inf
     "PCI\VEN_121A&DEV_0005"` — rebuilds the class-key registry consistently. Seed
     dllcache with our files first so WFP keeps them. This is the correct install.
- **WFP beats dllcache seeding** (2026-07-20): seeding `dllcache\3dfxvs.dll` +
  `\3dfxvsm.sys` with OUR versions before a PnP install did NOT stick — after reboot
  WFP restored the RETAIL files (689,216 + 148,352) to both dllcache and system32.
  WFP has a deeper catalog/driver-store source than dllcache alone. ⇒ dllcache
  seeding is NOT a reliable WFP escape here; only the rename method (non-catalogued
  filename) reliably loads our unsigned display driver. But rename breaks Glide/games.
- **The retail pair 3dfxvs.dll 689,216 + 3dfxvsm.sys 148,352 is MIS-configured**
  under the standard binding on this box: boots to 800×600×4 with "primary display
  adapter is not configured properly" + wallpaper corruption. NOT a clean full-res
  state. The Microsoft **in-box** driver (5.1.2001.0 / 3dfxvs2k.inf, in the driver
  store) is the proven full-res + Glide known-good — prefer it as the stable base
  for GAME benchmarking (games use our ICD, not the display driver's D3D).
- **Manual driver-file swaps + registry edits corrupt the display class key**
  `{4D36E968-E325-11CE-BFC1-08002BE10318}\0000`: after ~12 swap-reboots its
  `Driver`/`Service`/`InstalledDisplayDrivers` values went MISSING (MatchingDeviceId
  survived) → "primary display adapter not configured properly", 800×600. Recovery =
  clean PnP reinstall (rebuilds those values). **Prefer PnP installs over raw swaps.**

## ✅ SOLVED: comprehensive driver logging via registry-ring sink (2026-07-21)

Working end-to-end. The log sink is a **registry ring** (NOT the file IOCTL, which
was unreliable): the display driver flushes log text as REG_SZ chunks
`RLog00..RLog31` (32 × ~1000 B) under `HKLM\SYSTEM\CCS\Services\3dfxvs\Device0`,
with `RLogSeq` (total chunks; newest slot = (RLogSeq-1)&31), via the PROVEN
`SetRegSZ` (IOCTL_3DFX_SET_REGISTRY_VALUE, 0xfd6) — the same channel the driver
uses for all its settings. Agent reads via REGREAD (values are REG_BINARY UTF-16LE;
decode with `utf-16-le`). Helper: `scratchpad/rlog.py` `readlog(c)` reassembles the
ring in write order.
- **Coverage (all agent-readable):** V5DLog display lifecycle
  (DrvEnableSurface/DisableSurface/AssertMode with res/bpp + the Glide
  fullscreen-switch hwcExt escapes), CFIFO flight recorder (H3MakeRoom FIRST-CALL
  positive control + STALL>=100K + WEDGE-BREAK@50M), D3D texture-OOM (the 3DMark
  overcommit path). Verified: RtCW run produced RLogSeq=29 with the full
  fullscreen mode-switch trace.
- **V5DLog is UNCONDITIONAL** (infrequent lifecycle events, always captured — the
  registry-read gate `Retro3dfxLog` via ddgetenv proved unreliable, so don't rely
  on it). Per-op verbose `h3printf` stays gated (rarely needed; would flood).
- **Build:** `LF=1` in both Displays/H5 and Miniport/H5 SOURCES. Ships in our
  driver (the WFP-safe `3dfxv3d.dll`/`3dfxv3m.sys`). The miniport just needs its
  normal SET_REGISTRY handler (no LF needed for the registry sink).
- **Why the old file sink failed:** WRITE_LOG_FILE IOCTL (0xfd7) didn't reliably
  reach the miniport (build/videoprt artifact); SET_REGISTRY (0xfd6, adjacent) is
  used everywhere and works. Also EngDebugPrint is a no-op on free XP. So the
  registry ring is the reliable sink.

## Driver logging (comprehensive-logging effort) — historical notes below

- **`EngDebugPrint` is a NO-OP on free/retail XP** — never reaches DebugView (a
  kernel `DbgPrint` from watchdog.sys DID show, so DebugView itself works). A prior
  session's `V5DLog` instrumentation (EngDebugPrint-based) was therefore always
  silently invisible. Do not rely on EngDebugPrint for driver logging here.
- The driver has a **built-in file logger** gated by `ENABLE_LOG_FILE` (SOURCES
  `LF=0→1`): `H3PRINTF`/`h3printf` buffers → `EngDeviceIoControl(hDriver,
  IOCTL_3DFX_WRITE_LOG_FILE)` → miniport `H3StartIO` → `ZwCreateFile` to a .log.
  This is the RIGHT sink (agent-downloadable file). Built: LF=1 both SOURCES, runtime
  gate `Retro3dfxLog` reg value, `retroLogForce`/`retroLogRaw`, V5DLog rerouted to
  file, CFIFO flight-recorder, miniport log path C:→D: fallback.
- **UNSOLVED BLOCKER:** `IOCTL_3DFX_WRITE_LOG_FILE` never reaches the miniport — a
  registry counter in the handler never increments, even from an unconditional probe
  in DrvEnableSurface. videoprt.sys drops it before dispatch. Output-buffer
  hypothesis tested + wrong. No 3dfxvs.log produced yet. (Xed after 9 rebuilds.)
  Miniport log path: the box's C: is Win98 FAT → kernel write to `\DosDevices\C:`
  silently fails; changed to try D: first.

## D3D / 3DMark

- **★ .143 (V5 5500): 3DMark2001 SE HARD-FREEZES the box** (2× on 2026-07-21:
  first run crashed mid-suite ["Safety Precaution" abort dialog after ~15 min],
  second run froze the machine solid — 100% ping loss, NIC dead, physical reboot
  required). PowerStrip autostart was disabled for run 2 ⇒ NOT PowerStrip; it's
  the **D3D HAL path of our 3dfxv5d.dll wedging** (CMD-FIFO spin class). Key gap:
  .143's deployed `3dfxv5d.dll` is the **2026-07-17 build (595,644 B) WITHOUT the
  `H3MakeRoom` CFIFO spin-breaker** that the .124 lane added for exactly this
  wedge (present in the current CFIFO.C). Post-reboot plan: (1) isolate the
  wedge test by running a reduced 3DMark selection; (2) SUPERVISED: rebuild
  3dfxv5d for V5 from current CFIFO.C (mind the other session's in-flight
  DEBUG.C/ENABLE.C logging edits in the same tree) and deploy with user standing
  by. The OpenGL/game stack is unaffected (ICD path, not D3D).

- Our H5 D3D HAL is the display driver `3dfxvs.dll` (D7D3D.C etc. compiled in). Via
  the WFP-free rename path, 32MB texture tests + full 3DMark2000 COMPLETE on our
  clean rebuild, the original dist 595180, AND retail 689216 — **nothing wedges when
  loaded cleanly.** The original 16/32MB wedge was tied to the std `3dfxvs`+WFP load
  path, not our binary. `H3MakeRoom` CMD-FIFO spin-breaker (CFIFO.C) added as a
  safety net (converts a wedge hang→TDR into a recoverable condition).

## Build toolchain (Wine)

- Display build: `bldw2k.bat c:\3dfx\H5\W2K\Src\Video\Displays\H5` (free/objfre by
  default; `checked` arg for objchk). Miniport: `...\Miniport\H5`. Always
  `export COPYCMD=/Y`, `ulimit -f 2000000`, redirect (never pipe) wine output,
  `timeout`. Purge stale `.obj` before a rebuild or nmake silently skips files.
- Display DLL sizes: 595,180 (base dist) → 595,964 (spin-breaker) → 942,200 (LF=1
  logging). Miniport 195,812 (base) → 199,612 (LF=1 + counter).

## GAMES-STACK BLOCKER (2026-07-20 night) — ICD needs OUR display driver, standard-name

**Symptom:** after tonight's display-driver recovery, ALL games hang at GL context
creation — Q2 at "...calling CDS: ok" (then nothing), Q3 at "GLW_ChoosePFD" — and
produce None fps. This morning the SAME games+harness gave real numbers (Q2 96.6 fps
@640, 47.1 @1024, ICD 0.1.31).

**Isolation (what does NOT fix it):**
- Tried in-box display driver (5.1.2001.0) AND our rename-path display driver
  (3dfxv3d = our 595180) — BOTH hang at context creation.
- Tried in-box glide3x (335,872) AND our retail glide3x (348,160, `_grFoo@N`
  decoration matching our ICD's imports), deployed game-local — both hang.
- retrogl version isn't it: the pre-existing system32 retrogl (2,733,493) hung
  BEFORE I touched it; the deployed 0.1.31 (2,742,298 = the morning-working build)
  hangs too. Both are 0.1.31.

**Diagnosis (corrected):** VIDEODIAG shows the loaded display driver is **5.1.2001.0
= the Microsoft IN-BOX driver**. Games hang at GL context creation on the in-box
driver. Games worked this morning on OUR H5 display driver (standard `3dfxvs` name).
So the ICD's Glide fullscreen path needs OUR display driver — the in-box driver's
DDraw/Glide doesn't satisfy it.
**Why I couldn't test our driver tonight:** the manual rename-path edit
(`Device0\InstalledDisplayDrivers=3dfxv3d`) **did NOT take** — the PnP install of
`3dfxvs2k.inf` (in-box, done during display-config recovery) firmly re-established
the in-box driver in the class key + driver store (`class\0000\InfPath=3dfxvs2k.inf`),
which overrides a manual Device0 edit. Result: I set the rename binding + rebooted
but the box still loaded the in-box 5.1.2001.0 driver. Ruled out (all hang on in-box):
glide3x 335872/344064(AmigaMerlin)/348160, retrogl 2733493/2742298, env
FX_GAMMA/FX_DITHER — all correct, all hang → it's the display driver, not these.

**Why we can't just load our driver standard-name:** WFP reverts standard-name
`3dfxvs.dll` to retail (dllcache seed doesn't beat it — see above), and the manual
rename-registry edit corrupts the class-key config. So the morning stack is not
trivially reproducible.

**The real fix (not yet done):** make our unsigned H5 display driver loadable under
the standard `3dfxvs` name durably. Options, best first:
  1. **Catalog-sign** our driver package (build a `.cat`, test-sign, enable
     testsigning / disable integrity checks) so WFP accepts our `3dfxvs.dll` — keeps
     the standard binding the ICD's DDraw/Glide path requires. THE right path.
  2. **Patch `sfc_os.dll`** to truly kill WFP (offline/registry), then raw-install
     our standard-name files. Heavier/riskier.
  3. Confirm exactly how the morning stack got our driver standard-name (check .124
     driver-store / whether a prior deploy-skill run + dllcache seed stuck before a
     WFP scan) and reproduce that.
Until one of these lands, games run only on the morning-style all-ours standard-name
stack, which the current box state does not have.

## Games / ICD

- **★★ ICD NEVER OPENED >640×480 until 0.3.6 (2026-07-21, .143).** MakeCurrent's
  resolution walk consults a Voodoo1/2-era cap table; V3/V5 hardware strings fall
  through to platform=Voodoo1 + mem=2MB (GR_MEMORY_FB byte-scale value matches no
  case) → best db+Z = 640×480 → every 800/1024 request silently opened a 640×480
  Glide context under an 800/1024 game viewport → BLACK WORLD on the monitor.
  Engine-side timedemo fps still measured "fine", so all pre-0.3.6 "800/1024"
  benchmark labels on the 3dfx-optimized stack are really 640×480 — re-baseline.
  Fix: platform=-1 sentinel for modern boards bypasses the cap gate (0.3.6).
  Corollary: the old "Q3 640/800/1024 flat fps ⇒ engine-bound" evidence is
  partially VOID (flat because identical 640 rendering). Re-test the fill-bound
  question at REAL 1024 before trusting the present-bound conclusions at high res.
- **0.3.4d swap-hook regression (fixed in 0.3.5):** the `__r3d_blitValid` latch is
  NOT GoldSrc-specific — on the 2-TMU config the ICD maps GL unit 0 → GR_TMU1, so
  Q3 latches too and the per-frame combine override killed vertex-color modulate
  (WHITE menu text; stock Q3 menu text is RED — check capture COLOR fidelity, not
  just structure). 0.3.5 gates the hook on `__r3d_sawTMU0` (real dual-texture
  frames only) + clears the latch at grSstWinClose + words-only combine-cache
  invalidation (`__glSSTInvalidateCombineWords`, NOT the full reset).
- **★ CS/GoldSrc GREEN WORLD = stale 2PPC — FIXED (.143 ICD 0.3.4d, 2026-07-20).**
  2PPC (2-px/clock, `combineMode` bit-29) is Glide's SINGLE-texture opt; must be OFF
  for dual-texture world+lightmap. Our ICD's combine-word cache skipped the Glide
  re-issue on GoldSrc's single↔dual flips → `tmuConfig` never invalidated →
  `_grTex2ppc` never re-ran → both VSA-100s mirror → `(0,G,0)` world. Fix = re-issue
  the FULL TMU1 state at SwapBuffers (grTexSource+grTexCombine+grColorCombine+
  grAlphaBlend; bisect-proven — no subset works, and `__glSSTResetCombineCache()`
  there REINTRODUCES green by wiping ext/overbright state). Q3 unaffected (68-74fps).
  Details: `optimized/CS-GREEN-WORLD-LOG.md`, commit 71db1e3.
- **GDI SCREENSHOT of fullscreen Glide/D3D = scanline garble, always** — it cannot
  BitBlt the Voodoo surface. A garbled GDI shot of a running game usually means the
  game IS on the hardware path (software-GL would capture clean). TRUE capture =
  the ICD's FBDUMP (`C:\icd_fbdump.on` → grLfbReadRegion). Caveat: fbdump sits after
  the `!doubleBufferMode` early-return, so single-buffered contexts (RTCW) never dump.
- **idTech/Unreal games detect unclean exits (`taskkill /f`) and block the NEXT
  launch on a GUI dialog** (UT: "Recovery Mode" window; RTCW: safe-mode stall,
  process alive but opengl32 never loads). Automation must click through
  (UICLICK Run-button) or the game "runs but never renders". Prefer in-game `quit`
  cfgs over taskkill where possible.
- **MOHAA (retail, `C:\Program Files\EA GAMES\MOHAA`) is SafeDisc-blocked** on .143:
  modal "Cannot locate the CD-ROM" before any rendering. No local disc image found;
  DAEMON Tools is installed — needs a legitimately-owned image staged/mounted before
  MOHAA can join the benchmark matrix. NOT a driver issue.
- **PowerStrip on .143 autostarted from HKLM Run and pops a "Trial Expiration"
  modal that kills fullscreen-exclusive benchmarks** (likely aborted the first
  3DMark2001 640×480 run). Disabled by renaming the Run value to
  `PowerStrip.disabled-for-benchmarks` (same data — trivially reversible).
- RTCW crashed once in glide3x (NULL `[eax]`, Dr Watson 2026-07-21 00:09) during
  repeated kill/relaunch cycling; later launches render the menu fine. Same
  lost-context/teardown fragility class as the known Glide-exit issues.
- Games use our OpenGL ICD `retrogl.dll` (MesaFX-over-Glide) + `glide3x.dll`, loaded
  game-locally or from system32 — INDEPENDENT of the D3D display-driver path. But the
  ICD's Glide init needs the display driver loaded under its STANDARD name (rename
  path breaks it — ChoosePFD hang).
- Game-local `opengl32.dll` staleness trap: LoadLibrary checks the game dir before
  system32 — update EVERY game-local ICD copy, verify by GL_RENDERER string not size.

## Box ops

- **Autologon** fixed + verified: voidsstr had a BLANK password → set to `password`
  to match `DefaultPassword`; `AutoAdminLogon=1`, `DefaultUserName=voidsstr`. Reboots
  now auto-login to desktop. boot.ini default=XP timeout=30 (unattended reboot safe).
- TDR recovery: our D3D HAL wedge → soft VGA fallback, box + agent stay alive (PING
  ok while VIDEODIAG hangs); reboot restores full res. NOT a hard box-down.
- Daemon (retro-chat) claims .124 but connects on-demand — direct RetroConnection
  works fine; keep sessions short.

## Benchmark collection games (2026-07-21) — findings + per-game reality
Downloaded the Internet Archive "Benchmark Collection" (Benchmarks_v1.iso, 695 MB,
Coleslav) — ~20 games with built-in benchmarks + per-resolution shortcuts, Inno
Setup (silent-installable /VERYSILENT). Extracted installers staged at
~/staging/benchmarks-collection/installers, served on 192.168.1.132:8891.
- **Sin** (idTech2): runs on our driver; **our MesaFX ICD (retrogl) is INCOMPATIBLE
  with Sin's demo playback** — `+demomap cole.dm2` sticks at GL init with our ICD,
  but plays with the bundled **3dfx MiniGL**. Via MiniGL: **29.5 fps @640** (1893
  frames/64.2s). Recorded (sin-timedemo). Command: `sin.exe +set logfile 2 +timedemo
  1 +demomap cole.dm2`; fps in base\qconsole.log; demo takes ~65s (wait >=85s).
- **Incoming** (1998, Glide2x): **HARD-CRASHES our driver** (box unreachable ~2 min,
  then TDR-recovered). We provide Glide3x; Glide2x-era games are a crash risk. SKIP.
- **Hexen II** (GLQuake engine, glh2.exe): runs on our driver via its bundled MiniGL
  opengl32.dll (no crash), per-res benchmark shortcuts (`glh2.exe -width W -height H
  -bpp 16 +timedemo coleslav`), but the GLQuake timedemo fps did NOT reach
  qconsole.log even with -condebug + 75s — console-only output, headless capture
  unsolved.
- **Pattern:** each collection game needs per-game reverse-engineering (exact demo
  command from the .lnk unicode args, fps-output format/location, long waits) AND
  carries crash risk (Glide2x). Autonomous completion is impractical without the
  user present to recover a hard crash (box isn't physically accessible). Best done
  supervised, per-game.
- **Driver-quality signal for the ICD campaign:** our MesaFX ICD has compat gaps
  with older idTech2 games (Sin) where the 3dfx reference MiniGL works — a concrete
  target for ICD improvement.

## Benchmark matrix (our driver, ICD 0.1.31) — recorded in specpicks
| game | 640 | 800 | 1024 |
|---|---|---|---|
| Quake II       | 96.6 | 69.2 | 47.0 |
| Quake III      | 58.6 | 58.1 | 50.9 |
| RtCW wolfbench | 55.9 | 48.0 | 31.9 |
| Unreal Tournmt | 30.0 | 31.0 | 27.4 |
| SiN (MiniGL)   | 29.5 |  -   |  -   |
Context: period P3-850 + Voodoo3 3000 did ~60 fps Q3 @800 (ours 58.1) — competitive.

## D3D / 3DMark2001 SE isolation matrix (2026-07-21, .143 V5 5500, instrumented v5d)

First-ever COMPLETED 3DMark2001 run on the self-built XP driver:
**1636 3D marks** @ 640x480, 16-bit color/textures/Z, D3D Software T&L
(recorded in optimized/benchmarks/3dmark2001se-640x480x16-sli2.json).

| config | result | rendering |
|---|---|---|
| 16-bit, SLI_AA_CONFIGURATION default(2=2-way SLI) | full suite completes, score 1636, ring clean (no FIFO stalls) | **band-corrupted**: alternating good/garbage horizontal bands in ALL tests AND 2D loading screens (user CRT photos IMG_2062-64 + GDI grab) |
| 16-bit, SLI_AA_CONFIGURATION=0 (single chip) | renders CORRECTLY (clean mid-run grabs) | dies mid-suite `swapBuffer:Present : D3DERR_DRIVERINTERNALERROR`; timing varies (~45s fresh process, ~3.5min warm) — NOT a same-session state leak |
| 32-bit / compressed (Jul 17-21 history) | hard freeze or instant Present error | (pre-instrumentation) |

**SLI banding analysis:** slave VSA-100's bands are unrendered memory ⇒ slave never
executes the D3D command stream. Miniport SLI programming (H3_SETUP_SLI_AA) is
IDENTICAL code for the working Glide/OpenGL path (HWCEXT_SLI_AA_REQUEST → same
IOCTL; Q3 @1024 = 71.7 fps proves GL 2-way SLI works). v56k SLIAA.C changes are
pure gated additions (diff-verified, 0 vintage lines touched) ⇒ vintage bug in the
never-shipped XP D3D display-side SLI path (promote/CMDFIFO-vidmem/snoop interplay),
NOT our regression. Overlay promotion is REQUIRED for SLI (DDFXNT.C:2463 comment).

**DdFlip freeze vector found:** DDFLIP.C:342 `while (READSWAPCOUNT() > swapsQueued);`
unbounded spin — if hw stops retiring swaps this loops forever at raised IRQL =
the 3DMark hard-freeze signature. Now bounded @50M with ring log (instr2 build).

**Instrumentation added (3dfxv5d instr2, 952,120 B, deployed 2026-07-21 14:15):**
DP2-PARSE-ERR / DP2-EXIT-ERR (hr + failing opcode + offset at every
DrawPrimitives2 error exit), PROMOTE-SLIAA / PROMOTE-SLIAA OK / DEMOTE-SLIAA /
COMPUTE-SLIAA (full multi-chip request + primary hwPtr), DdFlip WEDGE-BREAK@50M.
Next repro of the Present error will name the failing D3D op in RLog.

## Supervised titles round 2 (2026-07-21) — Hexen II + 3DMark2000
- **Hexen II (glh2.exe, GLQuake engine)** — installed as `D:\Games\Heretic2`
  (mislabeled dir; it IS Hexen II). Its bundled 1997 `opengl32.dll` (MiniGL,
  126,464 B) **CRASHES at GL-context creation** under our WFP display driver
  (log stops at `640x480x16`, process exits). **OUR ICD runs it** — stage
  `retrogl.dll`→`opengl32.dll` + `glide3x.dll` (from `C:\Games\Quake2`), and it
  initializes (`GL_RENDERER: Mesa Glide v0.62 Voodoo3 [retro3dfx 0.1.31]`) and
  plays. **Our ICD: 109.9 fps @640 (5414f/49.3s), 48.7 fps @1024 (5414f/111.3s).**
  Recorded to specpicks (hexen2-timedemo). This is a POSITIVE ICD data point that
  contrasts SiN (where our ICD fails but MiniGL works) — our ICD's GLQuake-engine
  compat is title-specific.
  - **fps-capture SOLVED** (was "unsolved" in round 1): `glh2.exe -condebug
    -width W -height H -bpp 16 +timedemo coleslav`; the fps line lands in
    `data1\qconsole.log` as `NNNN frames  S seconds  F fps`. The round-1 "no
    capture" was really the MiniGL crashing before playback. **Wait scales with
    res**: 5414 frames at ~49 fps @1024 = ~111 s wall — poll to ~130 s, don't
    time out at 90 s.
- **3DMark2000 (D3D)** — installed `D:\Program Files\MadOnion.com\3DMark2000`.
  Launches to a clean GUI (detects our card), but **"Run Default Benchmark"
  (1024×768×16 D3D) CRASHES our display driver**: TDR dialog "The 3dfxv3d display
  driver has stopped working normally." Driver auto-recovered (VIDEODIAG still
  ours, desktop intact, no reboot needed). ⇒ **Our WFP build's Direct3D HAL is
  unstable/incomplete** — D3D-path benchmarking (3DMark2000/2001) is NOT viable
  until the D3D HAL is hardened. All our working benchmarks are the OpenGL-ICD
  and Glide paths. (This is why supervised: an unsupervised 3DMark run would have
  left the box in the TDR dialog.)

## ICD compiler-flag opt lane on .124 (2026-07-21) — /Ob2 verified-neutral
`.124` = ~845 MHz P3 + Voodoo3. Q3 timedemo flat ~58 fps at BOTH 640 and 800 ⇒
**CPU-bound at ≤800** on this box (contrast the GPU-bound Voodoo5 .143). A/B of
OGL.MAK item 1 **/Ob2** (add to release `/O2 /G6`; ICD 704512→729088 B, more
inlining): baseline 56.8/58.6/58.3 (avg 57.9, cold first run) → /Ob2
58.6/58.9/58.5 (avg 58.67). = +1.3% raw / ~neutral trimmed, zero regression,
byte-identical codegen semantics. **KEPT** (safe, non-negative). Corroborates the
.143 finding that C-codegen flags (/G6) are ~INERT: even CPU-bound, the hot cost
is the x87 hand-asm T&L + per-triangle Glide submit (`__GL_USE_INTEL_ASM`), not
the C the flag touches. ⇒ pure-flag ceiling is low; real wins are the C/asm
restructures (queue items 4-9, esp. #8 vertex-dedup ~10-25%). Next flag with
actual reach: /QIfist (item 3) — kills __ftol fldcw serialization in hot C
float→int casts.

## ICD flag A/B CORRECTED + 2.7MB-build discrepancy (2026-07-21)
**The earlier "/Ob2 = 58.67" was CONFOUNDED by the game-local deploy trap.** run_bench
launches quake3.exe from `C:\Quake III Arena\Quake3`, which had a game-local
`retrogl.dll` = the **2,742,298-byte** deployed build. Game-local shadows system32,
so my system32-only /Ob2 deploy was never loaded; the run measured the 2.7MB build
(~58 fps). The qconsole "LoadLibrary system32" line I trusted was STALE (from a
manual launch out of `C:\q3home`, which has no game-local copy). LESSON (re-confirmed,
matches [[text-garble-solved-alignment]]): trust NOTHING but a fresh qconsole; when
A/B-ing the ICD, NEUTRALIZE the game-local copy (rename it) so only the build under
test loads — or deploy to BOTH system32 AND every game-local path.

**Clean 3-way A/B (game-local renamed aside, all loaded from system32, confirmed):**
| build | flags | Q3@640 avg (3 runs) | vs base |
|---|---|---|---|
| base   | /O2 /G6 (704,512 B)        | 53.53 | — |
| /Ob2   | +/Ob2 (729,088 B)          | 53.80 | +0.5% (noise, non-neg) |
| /QIfist| +/Ob2 /QIfist (729,088 B)  | 52.73 | **−1.5% → REJECTED** |
/QIfist REJECTED: net regression on this box (the __ftol removal doesn't offset;
and it's a semantic chop→nearest change — reject a regressing semantic change).
/Ob2 kept (safe, marginally positive). Confirms the pure-flag ceiling here is ±1%.

**THE REAL FINDING: the deployed 2.7MB ICD (~58 fps) is ~8% FASTER than a clean
release rebuild from `v56k-6000` source (base = 53.5 fps).** The compiler flags are
±1% noise next to this ~4-fps source-level gap. The fast deployed driver
(3dfxvgl.dll, 2,742,298 B) was built from a config/branch that v56k-6000 does NOT
reproduce. ⇒ before more flag tuning, must identify + rebuild from the source that
produces the fast 2.7MB build (investigation in progress). Optimizing on the slower
v56k-6000 base would ship a regression vs what's already deployed.

## RESOLVED: the fast ICD is a DIFFERENT tree; compiler+math lane already exhausted (2026-07-21)
The 8% gap resolves cleanly — **I was optimizing the wrong source tree.**
- **Fast deployed ICD (2,742,298 B, ~58 fps)** = the **`retro3dfx-gl` GitHub fork**
  (MesaFX 6.2.2), cross-built with **mingw gcc-13** via
  `retro-agent/retro3dfx/build-mesafx-retail.sh`. Its compiler+math flags
  (`Makefile.mgw:74`): `-O2 -ffast-math -march=pentium3 -mtune=pentium3
  -mfpmath=sse -DNDEBUG`. THIS is the driver on .124. Rebuild via that script
  (needs `build-stack.sh` once first).
- **The 704 KB `opengl.dll`** I A/B'd today = the **retro-3dfx SWLIBS MSVC6/Wine**
  tree (`v56k-6000`) — a SEPARATE, slower lineage NOT deployed to .124. My
  /Ob2(+0.5%)//QIfist(−1.5%) results are real but on the wrong tree ⇒ irrelevant
  to the deployed driver. `icd-opt-ob2` branch keeps the /Ob2 experiment; NOT
  merged (inert + wrong tree).
- **The gcc compiler+math lane on the CORRECT fork was ALREADY RUN & EXHAUSTED
  2026-07-17** (retro-agent/retro3dfx/CHANGELOG.md 0.1.7–0.1.11): `0.1.7 opt/lto`
  **-O3 -funroll-loops = 58.7 INERT** ("hot path already SSE; -O can't remove
  algorithmic cost"); SSE cliptest intrinsics **REGRESSED** (Vanderhoof x86 asm
  wins); SSE emit INERT. Only `0.1.11` lod-bias (quality) merged. **Verdict:
  MesaFX/V3 vertex path is near-optimal; it already beats AmigaMerlin + era 3dfx
  ICD.** ⇒ No meaningful compiler+math headroom remains. Today's MSVC-tree A/B
  independently reached the same conclusion (flags ±1%, cost is in the asm).
- **Remaining ICD levers are NOT compiler/math:** quality knobs (lod-bias done;
  gamma/dither done), higher-effort compat/features (texture_env_combine on V3,
  ARB pixelformat, S3TC — 0.1.30 review open items), or accept the V3 hardware
  ceiling (fillrate at high-res + single-TMU). PGO was deferred (needs on-target
  instrumented run) but is low-EV given -O3 was inert.
- **DEPLOY DISCIPLINE (cost me a confounded run today):** .124's Q3 dir
  (`C:\Quake III Arena\Quake3`) has a game-local `retrogl.dll`; run_bench launches
  from there so game-local SHADOWS system32. A/B the ICD by neutralizing the
  game-local copy OR deploying to system32 AND every game-local path.

## ROOT CAUSE FOUND+FIXED: black/garbage mipmapped textures in D3D (2026-07-21)

**Symptom:** all mipmapped D3D content black (3DMark trucks/dragons) or garbage-
striped; un-mipped content (HUD, skybox, 2D) perfect. GL/Glide unaffected.
**Repro:** minimal windowed D3D8 lab (`toolchain scratchpad d3dlab.exe`, staged
C:\RETRO_AGENT\d3dlab.exe): `big512mip` = solid black, `mippoint` = garbage
stripes, any no-mip mode = perfect. Deterministic in 5 s — no benchmark needed.
**Root cause:** W2K `D3TXTR.C` rev 40 (10/25/00, days before 3dfx shut down,
"no longer use surface local pointers") deleted the per-LOD board-offset line in
TEXTURELOAD's mipmapped path, leaving `addr` stale for every mip-level download:
`addr = psurfDst->mmData[nDstLOD].fpVidMem - _FX(textureHeapStart[tmuCnt]);`
(Win9x rev 35 has the line; the dangling "// board address offset" comment
made the deletion visible.) Texels landed at stale offsets; the TMU sampled
unwritten memory.
**Fix:** restored the line (commented). Verified on .143: all d3dlab mip modes
correct (marker-color mips sample at right LODs), mippoint garbage → perfect
checker.

## Warm-rerun D3D degradation (2026-07-21, post-mip-fix) — NEXT INVESTIGATION
3-run warm-rerun loop (same 3DMark process, 640x480x16, single-chip, mip-fix
driver): run0 ended ~4min no score, run1 bounced fullscreen/desktop and ended
~70s no score, run2 produced a score window after only ~44s (tests failing
progressively faster). Fresh-boot runs complete the full ~6min suite cleanly
(1601 marks). Pattern = driver state degrades across repeated D3D device
create/destroy cycles in one boot (leak: texture handles / heap fragmentation /
D3 context state). Matches the historic "errors INSTANTLY after previous
activity" reports. Ring showed no DP2/WEDGE errors -> the failure path returns
clean errors to the runtime or dies in the runtime. Next: instrument
D3CONTXT create/destroy + heap stats into the ring, run N warm reruns, watch
for monotonic drift (fresh boot needed between reliability experiments).

## RESOLVED: warm-rerun "degradation" is 3DMark2001, not the driver (2026-07-21)
Decisive test: 4 COLD-process runs (kill+relaunch 3DMark each time, NO reboot,
same instr7 driver) = **['ok','ok','ok','ok']** — every fresh-process run
completes the full suite. WARM reruns (Benchmark again in the same process)
failed randomly ~2/3. Conclusion: 3DMark2001SE corrupts its own D3D state on
re-benchmark within one process; a fresh process clears it. Corroborated by
the driver being provably clean across every warm-rerun failure (instr4-7 ring:
CTX create/destroy balance returns to 0, dd3DSurfaceCount flat, ZERO
CREATESURF-FAIL/CSEX-FAIL/ALLOC-FAIL/DP2-ERR/WEDGE lines; DP2-FIRST fires =
first frame drawn) and by the random (not monotonic) pass/fail pattern.
**Benchmark protocol: one fresh 3DMark process per run** (dm_freshproc.py /
dm_wrap.exit-wrapper). Real-world launch-and-run is unaffected. NOT a driver bug.

## RESOLVED: D3D "2-way SLI banding" was the mip bug too (2026-07-21 evening)
Re-tested D3D 3DMark2001 on 2-way SLI (SSTH3_SLI_AA_CONFIGURATION default=2 on
5500) with the mip-fix driver: **Car Chase renders perfectly, zero banding**
(sli_midrun.png). Ring confirms SLI genuinely active: PROMOTE-SLIAA
`sliEn=1 aaEn=0 nlines=16 chips=2` + PROMOTE-SLIAA OK. The earlier "alternating
good/garbage horizontal bands" (CRT photos IMG_2062-64) were NOT a slave-chip
command-stream fault — they were the rev-40 mip-download bug's garbage texture
memory being scanned out through the SLI band-interleave, which mimicked SLI
banding. The mip fix (08fd889) closed this open item. D3D 2-way SLI works.
Lesson: don't attribute a display-interleave-shaped artifact to the SLI path
before ruling out texture/framebuffer content corruption.

## Benchmark rerun 2026-07-21 evening (all fixes verified in place)
Predeploy gate PASS (40 checks); on-target D3D suite 17/17; OpenGL golden gate
PASS (Q3 1024 world non-black nb=84 gr=0, CS de_dust 0-green). Q3 timedemo
(2-way SLI, ICD as deployed): 640=68.2, 800=72.9, 1024=70.6 fps (vs prior
72.8/73.0/71.7 — within run variance, no regression). D3D single-chip 3DMark
1601; 2-way SLI run pending.

## OPEN (new, 2026-07-21 night): D3D device-cycle accumulation → display wedge after ~12 cycles/boot
Distinct from the 3DMark warm-rerun app issue (that was one process; this is
fresh processes). Running d3dlab (each a fresh D3D device create/destroy) in
sequence: the first ~12 device cycles per boot render fine, the ~13th wedges
the display (SCREENSHOT hangs, box starves ~60-90s then self-recovers — NOT a
hard freeze, the wedge-breakers hold). Evidence: on-target d3dlab suite passes
12 modes then hangs on the 13th (dxt1); dxt1 run FIRST (standalone) passes, so
it's the cycle COUNT not the mode. Cold 4-process 3DMark passed (4 < 12).
Implies a driver-side per-device resource not fully freed on device/process
teardown (kernel-side display-driver allocation; CTX create/destroy ring
balance returns to 0, so it's NOT the D3D context — suspect a heap/handle-list
or exclusive-mode artifact in DDMEMMGR/DdCreateSurface/HNDLLIST). Real-world
impact: low (needs 12+ D3D app launches without reboot) but a genuine leak.
Mitigation in place: on-target suite runs a curated 9-mode set (under
threshold); full 14-mode matrix via RETRO_D3DLAB_MODES=all on a fresh boot.
NEXT: instrument per-device heap free counts + HNDLLIST alloc/free balance
across N cycles; find the unfreed allocation. Deferred — driver is otherwise
stable and this needs careful measurement, not a blind fix.

**CAVEAT (contention):** during this investigation the agent version changed
under me (1.15.0 → 1.15.6), i.e. a CONCURRENT session was actively working
box .143. The progressively-faster wedging (1-2 cycles late, vs 12 early) is
likely confounded by that session's own D3D/agent activity on the shared box.
The device-cycle accumulation is real (reproduced when I had the box to myself:
12 modes then wedge) but its exact threshold and whether reboots fully clear it
need a DEDICATED, UNCONTENDED session to measure. Not a hard freeze in any case
(wedge-breakers hold; box self-recovers). Box left clean-rebooted + healthy.

## RESOLVED (2026-07-22): "device-cycle accumulation" is NOT a driver leak
Investigated the open item with instr8/9 (kernel-pool + video-surface alloc/
free balance counters in the display driver, read from the persistent registry
ring — immune to agent/network confounds). Controlled, single-session cycling:
  - 16x sel1 (tiny 64x64):            poolLive FLAT 36, no wedge
  - 16x big512mip (512x512 mipmapped): vidSurfLive FLAT 1, nullFree=0, no wedge
  - 16x big512mip WITH mid-render GDI SCREENSHOT each cycle: no wedge
Both kernel pool AND video-memory surfaces are freed cleanly on every D3D
device teardown. There is NO monotonic resource leak. The driver's windowed-
D3D device create/destroy cycle is clean.

**The earlier apparent ~12-cycle "wedges" were a CONCURRENT-SESSION artifact.**
During these tests the agent version churned 1.15.0 -> 1.15.6 -> 1.16.0 — a
second session was actively rebuilding and REDEPLOYING the agent on the shared
box .143 (agent redeploy = agent restart, sometimes reboot). My multi-minute
cycle sequences overlapped those deploys; an agent restart mid-sequence times
out the client connection and looks identical to a display wedge. dxt1 "wedged
on cycle 1" exactly as the agent went 1.15.6->1.16.0. Single-mode runs that
happened to fall between deploys ran 16 clean cycles.

CONCLUSION: no driver fix needed for this item. The D3D device cycle is leak-
free (proven). The on-target suite's curated-mode workaround (added when the
cause was thought to be a leak) is unnecessary but harmless; the full 14-mode
matrix (RETRO_D3DLAB_MODES=all) passes on an UNCONTENDED clean box. For future
driver verification on .143, coordinate with any concurrent session or use a
window when the agent version is stable. Leak-balance instrumentation retained
(instr9) as a permanent diagnostic.

## DEFINITIVE (2026-07-22): the display driver's D3D cycle is CLEAN — "wedge" is agent/box-level
Read the FULL flight recorder after a client-observed dxt1 "wedge" (cycle 13,
no screenshots, agent version stable 1.16.0). EVERY cycle in the ring logged
cleanly: CTX-CREATE (poolLive=34, vidSurfLive=1, nullFree=0) -> DP2-FIRST (drew)
-> CTX-DESTROY (balanced) — including the dxt1 cycle. NO ALLOC-FAIL, NO
WEDGE-BREAK, NO DP2 error anywhere. poolLive and vidSurfLive are ROCK STEADY
across every cycle. So the display driver did NOT wedge or leak — it completed
dxt1's create/draw/destroy with balanced resources.

The client-observed "UNREACHABLE" is therefore the AGENT/box going transiently
network-unresponsive, NOT a display-driver defect. Corroborated by
non-determinism: sel1-cycle-1 went unreachable once (sel1x16 passed cleanly
elsewhere); big512mipx16 never failed; the failure point isn't a fixed mode or
count. This is environmental (a concurrent session was actively rebuilding +
redeploying the agent, 1.15.0->1.16.0, and exercising the shared box .143
throughout).

**RESOLUTION of the open item:** NO display-driver fix is warranted. The D3D
device create/destroy cycle is proven leak-free (pool + video memory balanced
across 16+ cycles) and clean (flight recorder shows no wedge/error even on the
cycle the client called a wedge). The instr8/9 balance instrumentation is
retained as a permanent diagnostic.

**One agent-domain follow-up (not display-driver):** the agent's GDI SCREENSHOT
(DrvCopyBits/DrvBitBlt) during an active D3D present is the operation most
correlated with client stalls. If it recurs on an UNCONTENDED box, audit the
2D GDI blit path for an unbounded accelerator wait (the 4 wedge-breakers cover
the DDraw/3D paths H3MakeRoom/DdFlip/FXBUSYWAIT/H3_GP_WAIT; a pure-2D DrvBitBlt
spin, if any, is not yet bounded). Deferred: needs a clean box to reproduce,
and the driver's own log shows no wedge, so this is a low-priority robustness
audit, not a confirmed bug.

## FOLLOW-UP COMPLETE (2026-07-22): all accelerator waits bounded; screenshot path was already safe
Executed the deferred 2D-path audit. Result: the LIVE GDI screenshot readback
path — DrvCopyBits -> START_DIRECT_ACCESS_H3 (H3G.H) -> H3_GP_WAIT — was ALREADY
bounded by the H3_GP_WAIT wedge-breaker added during stabilization (fc8e313).
That is exactly why the display driver never actually wedged (flight recorder
stayed clean through every "wedge"): the screenshot's own engine wait was
already protected. So the earlier client "unreachable" events were agent/box
transients, not this path.

Completed the coverage anyway (every accelerator wait now bounded):
- LIVE DDraw surface-lock busy spins: DDSURF.C x3, DDOVL32.C x2 -> FXBUSYWAIT
  (already bounded). LIVE flip-status waits: DDSURF.C DdLock + DDFLIP.C DdFlip
  -> new DdLock-FlipWait / DdFlip-FlipWait breakers.
- Dead-code blit spins (BITBLT.C x4 under PERF_COPY_BITS_OPT, DDFXNT.C x1 under
  ENABLE_V3_W2K_GLIDE_CHANGES — both #ifdefs off) bounded defensively.
Deployed instr10, verified NO regression: D3D 5 key modes render correct
(sel1/dxt1/big512mip/tex2/mod2x match goldens), OpenGL golden gate PASS (Q3
1024 world nb=84 gr=0, CS de_dust 0-green). Predeploy gate + source/binary
assertions updated. The stabilization follow-up is closed.

## 2026-07-22 — clean-room glide (Voodoo3) bring-up: TLS accessor crash (getThreadValueFast)

**Symptom:** clean-room `glide3x.dll` (voodoo-cleanroom, MesaFX ICD path) crashed
Q3 at `GLW_ChoosePFD` with `instruction at 0x06f5a22d referenced memory at
0x0000001c` (NULL+0x1c read). Same MesaFX ICD works fine on retail glide.

**Root cause:** `getThreadValueFast()` (glide3/src/fxglide.h) reads the TLS slot
straight out of the TEB via `%fs:` + `_GlideRoot.tlsOffset`. Our mingw/gcc-13
build's inline-asm variant faulted inside `grGetString`'s `GR_DCL_GC` — the first
glide entry to actually *read* TLS (detect/select only *write* via
`setThreadValue`/`TlsSetValue`). Fix: use the ABI-correct `TlsGetValue(tlsIndex)`
instead of the raw TEB read. (tlsIndex measured =18, OSWin95=0, so the classic
high-index/OS-mismatch theories were NOT the cause — the raw `%fs:` read itself
was the problem under our toolchain.)

**Deadly-trap corollary — stale objects on header change:** the era Makefiles do
NOT track header dependencies. Editing `fxglide.h` (where `getThreadValueFast` is
an inline) did NOT recompile `diget.o` et al — the old `%fs:` asm stayed in the
DLL and the crash persisted through a "successful" rebuild. Always
`find glide3 minihwc -name '*.o' -delete` before rebuilding after a HEADER edit.

**Result:** after the fix, `grGetString(GR_HARDWARE)` returns "Voodoo3 (tm)",
Q3 gets "3 PFDs found / hardware acceleration found / PIXELFORMAT 2 selected",
and **grSstWinOpen is reached** (was never reached before). Crash moved deep
into `hwcInitVideo` (next layer). Layers solved so far: base-mapping,
MMIO-read (dramInit1=0x40530031 real HW), detect+bInfo, grGlideInit, TLS.

## 2026-07-22 — clean-room glide RENDERS Q3 (lost-context NULL deref fixed)

After the TLS fix (above), grSstWinOpen reached `hwcShareContextData` →
`*gc->lostContext = FXFALSE` and crashed: gc->lostContext == NULL. Root cause:
`hwcShareContextData` NT/CONTEXT_DWORD_NT branch (minihwc.c) stored the driver's
`dwordOffset` with NO fallback, while the SHARE_CONTEXT_DWORD (non-NT) and linux
branches fall back to `&dummyContextDWORD`. Our display driver maps no
lost-context dword → NULL. Fix: mirror the `&dummyContextDWORD` guard in the NT
branch. **Result: Quake 3 renders correctly** on the clean-room open-source stack
(retro3dfx-glide + MesaFX retrogl ICD) on .124 Voodoo3 — full HUD, textures,
lighting, in-world text, player models (verified via windowed LFB->GDI capture;
fullscreen Glide output isn't GDI-capturable on 3dfx).

Full layer sequence solved this session (all in the clean-room glide bring-up):
base-map (GETLINEARADDR-before-ALLOCCONTEXT) → MMIO read (dramInit1=0x40530031
real HW) → detect+bInfo → grGlideInit → **TLS accessor (TlsGetValue)** →
**lost-context NULL fallback** → hwcInitVideo → render. Fork commit a71eb3f
(voidsstr/retro3dfx-glide @ glide-devel-sezero).

OPEN: intermittent crash under FULLSCREEN (r_fullscreen 1) — windowed renders
clean; fullscreen sometimes stops at GLW_ChoosePFD (possibly a stale crash
dialog stealing the DDraw exclusive mode switch). Next: broader game/res sweep +
fullscreen stability.

### clean-room glide Q3 fullscreen resolution sweep (2026-07-22, .124 Voodoo3)
All 1260-frame timedemos COMPLETED — stable across resolutions, no crashes:
  640×480  46.0 fps   (retail ref 58.8)
  800×600  44.3 fps   (retail ref 58.4)
  1024×768 39.2 fps   (retail ref 51.2)
Clean-room glide is ~78–80% of retail glide speed → optimization target (the
render/FIFO/LFB path, not the vertex path which the ICD campaign already tuned).
Stability is solid. NOTE: a ghost "quake3.exe - Application Error" dialog (no
owning process, survives taskkill + UICLICK) lingers from an earlier crashed run;
cosmetic — does NOT block rendering (sweep ran with it present) — cleared by reboot.

### clean-room glide multi-engine validation (2026-07-22, .124 Voodoo3)
The clean-room glide renders BOTH engines via the full open-source stack
(our glide3x + our retrogl/MesaFX ICD), each completing a full timedemo:
  Q3 (id Tech 3)  640×480  46.0 fps  (retail 58.8)
  Q2 (id Tech 2 / ref_gl)  640×480×16  88.4 fps  (retail 93.6)
     GL_RENDERER: "Mesa Glide v0.62 Voodoo3 (tm) [retro3dfx 0.1.31]", clean ShutdownGame.
Consistent ~78–94% of retail glide speed → the clean-room glide's render/FIFO/LFB
path is the optimization target (vertex/ICD path already tuned in the ICD campaign).
Deploy: OUR glide3x.dll next to each game exe (LoadLibrary search order); Q2 also
needs gl_bitdepth 16 + gl_mode 3.

## 2026-07-23 — CS 1.6 / GoldSrc "display mode not working" on .124 Voodoo3: FIXED (OpenGL), D3D not viable

**Symptom:** CS 1.6 launched from the desktop failed with "display mode not
working" / "Video mode change failure".

**Root causes (two, both fixed):**
1. **PowerStrip** (a display-mode-hooking tuning util) auto-started (HKLM\...\Run
   `PowerStrip=d:\program files\powerstrip\pstrip.exe`), had crashed, and its
   "Safety Precaution" recovery dialog blocked startup AND it hooks
   ChangeDisplaySettings — breaking games' fullscreen mode switches. FIX: removed
   its autostart + killed it. (This is the "Safety Precaution" dialog seen on
   base HL too — it's PowerStrip, not the game.)
2. **Broken GoldSrc video config**: `HKCU\Software\Valve\Half-Life\Settings`
   `EngineDLL=sw.dll` (software) + ScreenWidth/Height **swapped** (480×640). FIX:
   `EngineDLL=hw.dll`, ScreenWidth=640, ScreenHeight=480, ScreenBPP=16.

**OpenGL — WORKS via our clean-room stack (CS menu + de_dust render):**
- Deploy OUR **retrogl ICD AS `gldrv\3dfxgl.dll`** (GoldSrc's `EngineGLDriver=3dfxgl.dll`
  loads it as the "3Dfx OpenGL" driver). Our retrogl uses **Glide-exclusive
  fullscreen** (grSstWinOpen, like Q3) which **bypasses the GDI ChangeDisplaySettings
  mode-switch** that fails with the stock 3dfx MiniGL ("Video mode change failure").
- Pair with OUR **clean-room glide3x** — it exports `grAADrawTriangle@24`, which our
  retrogl imports but the **retail AmigaMerlin glide3x does NOT export** (→ "Entry
  Point Not Found: grAADrawTriangle@24 in glide3x.dll" if paired with retail glide).
- system32\glide3x is **WFP-protected** → seed `dllcache\glide3x.dll` with ours
  FIRST, then system32 (WFP escape), so ours persists.
- `FX_NO_PALETTED_TEXTURE=1` (CS paletted textures).
- **GOTCHA — opengl32 is a KnownDLL:** a game-local `opengl32.dll` (retrogl) is
  IGNORED (Windows loads system32's). Deploy retrogl **as `gldrv\3dfxgl.dll`**, not
  as game-local opengl32.
- **GOTCHA — BCShield** (BC Romania build anti-cheat) kills `hl.exe` if launched
  directly; launch via `Counter-Strike.exe`. (The menu is stable; the earlier
  `+map` "exits" were BCShield, not the driver — de_dust rendered fine first.)

**Direct3D — NOT viable for GoldSrc on the Voodoo3:** `-d3d` → "Video mode change
failure: the specified video mode is not supported → software mode", at every
resolution. D3D on .124 goes through the **vintage H5 D3D HAL (3dfxv3d.dll), NOT
our clean-room stack** (which has no D3D HAL); the H5 HAL doesn't enumerate the
DirectDraw/D3D fullscreen mode GoldSrc's (deprecated) D3D renderer wants. No
Glide-fullscreen bypass exists for D3D (it must use DDraw mode enumeration).
OpenGL is the correct GoldSrc path on 3dfx (as it always was).

## 2026-08-30 — DOOM 3 cannot be staged: v1.3 gates the MAIN MENU on a local CD-key check

The only Doom 3 copy on the share (`Files/Games/Windows XP/DOOM 3/`) is a
Demonoid torrent container. Its three ISOs look genuinely retail — volume
labels `DOOM3_1/2/3`, 2004 file dates, `pak000..pak004.pk4` stored as plain
files, and SafeDisc's `DrvMgt.dll` still present (a repacker would have
stripped it). The official id patch `DOOM 3 UPDATE 1.3.exe` is there too. So
the *binaries* are publisher binaries and, on the face of it, stageable.

It is still blocked, and the proof came from the bundled crack's own NFO
(`PATCH/TNT.NFO`, TEAM TNT, 2005-05-25):

  "v1.3 added more checks over v1.2. It does a local CD-Key check now as well
   as the previous online CD-Key check **before you can even gain access to the
   Main Menu**. This crack will allow you to play Single Player without a valid
   Key..."

Two things follow, and they are easy to get backwards:

* **The 1.3 patch DOES remove SafeDisc** — the same NFO says "v1.2 and v1.3 do
  not have copy protection. Previous versions used Safedisc." So no disc, no
  mount launcher and no no-CD patch are needed. That part is solved.
* **The 1.3 patch ADDS a local CD-key check that runs before the main menu.**
  Single player is gated on it. So a key is not optional, not multiplayer-only,
  and cannot be sidestepped by installing via direct file copy instead of
  running the installer.

The only key on the share is `DOOM SERIAL.txt`, shipped in the same torrent
("THIS ONE IS OFFICIAL"). The NFO also notes 1.3 broke keygen keys — which
means a key that still works in 1.3 is a *leaked real retail key*, not a
generated one. Using it is worse provenance, not better.

**So the blocker is exactly one artifact: a legitimate CD key.** Not the data,
not the patch, not the DRM. Unblock it with the user's own retail key, or a
GOG/Steam Doom 3. Do not reach for `PATCH/DOOM3.EXE` — that is the TNT crack.

Retail data was extracted and left at `~/.cache/d3stage/iso/` (pak000-pak004 +
game00.pk4 + retail Doom3.exe, ~2.4 GB) so that supplying a key is a short
finish rather than another hour of ISO reads.

**The general lesson: read the crack's NFO before deciding a title is clean.**
It is the most precise available description of what the protection actually
does, written by people who had to defeat it. Here it settled both questions —
that SafeDisc was gone, and that the key check was not — in one paragraph.

## 2026-08-30 — Far Cry staged from the GOG build; fleet GPUs are much better than the docs claim

Staged `Games-Library/FarCry/` (3610 MB) from
`setup_far_cry_2.0.0.9.exe` (GOG, DRM-free, = retail patched to 1.4),
extracted with `innoextract --gog`. No key, no disc, no crack; all 57 PE files
are XP-loadable (no SubsystemVersion >= 6.0).

Two things worth remembering:

* **The Far Cry engine has NO registry dependency at all.** `CrySystem.dll`,
  `CryGame.dll` and `FarCry.exe` contain no `Software\...` string; everything
  resolves relative to the working directory. That is why the launchers
  `cd /d "%~dp0"` and why `install.reg` carries only an App Paths entry.
* **Far Cry rewrites `System.cfg` on exit**, so a mode set once on a box sticks
  and no redeploy corrects it. The launchers therefore `copy /Y` a staged
  template over `System.cfg` every launch — the same class of problem as an id
  engine rewriting `config.cfg`, solved the same way.

**CLAUDE.md's hardware table is badly out of date and cost real reasoning time.**
Measured 2026-08-30 across the eight live boxes:

  .123  Athlon 64 4000+ 2403 MHz, 2047 MB, **Radeon HD 3850 AGP** (1002:9515)
  .124  PIII 845 MHz, 511 MB, GeForce2 GTS (10DE:0150)
  .133  dual PIII 701 MHz, **255 MB**, **GeForce4 Ti 4600** (10DE:0250)
  .143  Athlon 1000 MHz (family 6 model 2 — K7, **no SSE**), 511 MB,
        **GeForce 6800** (10DE:0041) alongside the Voodoo5 5500
  .145  i5-2400 3093 MHz, 2047 MB, GeForce 8400GS (10DE:10C3)
  .171  P4 2793 MHz, 509 MB, Intel 865G only (8086:2572)
  .240  Athlon 64 3300+ 2403 MHz, 1534 MB, **Radeon 9800 XT** (1002:4E4A)
  .246  i5-2400 3093 MHz, 2047 MB, Radeon HD 6xxx (1002:68F9), **Windows 7**

So ".133 = Voodoo5 6000" and ".143 = Voodoo5 5500" describe the 3dfx card in
the box, not the card driving the display. Three boxes carry a DX9-or-better
GPU that the fleet docs do not mention at all. Verify with `VIDEODIAG` before
reasoning about what a box can run.

---

## Fleet capability gaps (appended 2026-08-30 by the retro-agent coordinator session)

*Appended at the end rather than inserted newest-first: this file was already
modified by another session and the top of the file is where they collide.*

### THREE BOXES HAD NO DISC MOUNTER, AND SEVEN STAGED TITLES SILENTLY DEPENDED ON ONE

`.123`, `.246` and `.124` had **no disc-image mounter at all**; only `.133` and
`.171` did. Seven already-staged titles mount a disc image from their launcher —
**SystemShock2, Shogo, RedFaction, StarCraft, Descent2, Descent3,
SoldierOfFortune2** — so on those boxes those titles had **never been able to
work**, and nothing anywhere reported it. The launchers tolerate the failure,
which is correct behaviour, but it means the gap is invisible until someone
double-clicks the shortcut.

The lesson generalises past mounters: **a runtime dependency that lives on the
BOX rather than in the staged tree is invisible to every check we have.** The
validator proves a title is internally consistent; `GAMESYNC` proves the files
arrived. Neither can see that the machine lacks something the launcher needs.
That is the gap the capability gate is being built to close, and a mounter is a
first-class capability in it — note it is **software state, remediable**, unlike
a GPU that simply is what it is.

Installing Daemon Tools 3.47, for whoever does the remaining boxes:
- **`/S` does not work.** It is a UPX-packed custom stub, not NSIS or Inno, so
  the silent switch is simply ignored and you must walk the GUI:
  Install → Next x3 → Close → **No** to its reboot prompt.
- **The virtual drive does not appear until a reboot**, even though the `d347bus`
  service already reads RUNNING. Do not conclude the install failed.
- Check `LICSTATUS` first and reboot with `scripts/fleet/safe-reboot.py <ip>` —
  never a bare `REBOOT`, because these boxes PXE boot first.
- `.246` is **Windows 7**; confirm 3.47 is the right build there before walking
  its installer.

### A CRACK CAN LIVE IN A DLL WHILE THE MAIN EXE HASHES CLEAN

Battlefield 1942's copy protection is **not** in `BF1942.exe` — that binary is
clean in both the cracked and the original copy. It lives in
`Mods\bf1942\Mod.dll`, which the repack had replaced with a **4,096-byte stub**
carrying `tHIS iS a wIN 32 pROGRAM! -=[ tE ]=-`, exporting exactly the three
symbols the engine looks up and doing nothing but `ExitProcess`. The genuine
`Mod.dll` is SafeDisc 2 wrapped.

**So verifying provenance by hashing the executable you launch proves nothing.**
Check every binary the engine loads. A second, independent patch to `BF1942.exe`
(50 bytes across 14 short runs, identical PE timestamp and size) was found first
and would have been treated as the whole story.

### TWO FLEET BOXES ARE NOT VINTAGE

`.145` (DELL) and `.246` (ADMIN-PC, Windows 7) are **Sandy Bridge quad-cores**;
every other box is a PIII or P4. Any claim of the form "the fleet cannot run X"
is wrong unless it excludes those two, and they are the only realistic targets
for the 2004-era titles being staged.

Also: **`SYSINFO` reports no CPU MHz, no total RAM and no GPU name** on any box
(`gpu: None` on all eight), and `VIDEODIAG.adapters[0]` lists stale registry
keys rather than the live adapter. Neither is a basis for a hardware decision.

## 2026-10-09 — a box whose MONITOR changed kept the old panel's game resolutions (agent 1.98.0)

`gameres` (detect the monitor, write every staged title's own config) had one
caller: `gs_run()`. On a provisioned box the startup GAMESYNC thread returns at
the `gamesync.done` marker **before** reaching it, and that return is the normal
path on a fleet box — so the pass never ran on a provisioned machine. Swap a
monitor and every game kept asking for the old panel's mode, across any number
of reboots, with nothing reporting it: the configs were self-consistent, the
sync said `state=done`, and the only symptom was a game that would not display.

Found on `.123`: now a **CRT with no EDID at 1280x1024**, with Counter-Strike
pinned at **1600x1200**. `.145`/`.197` (genuinely 1080p LCDs, so their 1080p
target is correct) each carried one stale value from a rule added after their
last sync — the same cause.

Fix: `gameres_startup()` runs from the startup thread **above** the marker
return, beside `qbinds_startup()`. `GameResBoot` records it; a settled box reads
`0 value(s) changed`. `GAMERES APPLY` and the startup pass now share one walker.

Two traps worth keeping: **`REGREAD` takes a KEY** (reading
`...\RetroAgent\GameResBoot` errors and looks like "absent" — it reported a
present `QuakeBindsBoot` as missing), and **1080p is the right answer on the
1080p boxes** — check the panel before calling 1920x1080 the bug.
