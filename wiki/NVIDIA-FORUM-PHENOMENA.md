# NVIDIA forum phenomena — what the mail actually contains

VERIFIED 2026-11-11 by reading message bodies over IMAP (`X-GM-RAW` search, batched
`BODY.PEEK[]` fetches). Source corpus: **4,239 notifications / 1,501 threads** from
`notifications@nvidia.discoursemail.com`, plus 13 `news@nvidia.com` newsletters.

The lab is about strange phenomena, so this page keeps only the anomalies. Announcements
are summarised at the end.

## Shape of the corpus

| subcategory | messages |
|---|---|
| Jetson Systems | 1,203 |
| DGX Spark / GB10 | 1,196 |
| NVIDIA NIM | 504 |
| Graphics | 312 |
| DRIVE AGX Thor | 124 |
| Accelerated Computing | 103 |

Biggest threads: `DeepSeek-V4.1-Flash-1017 (EXL3 2.9bpw) on 2x DGX Spark` (148 msgs),
`New Deepseek 4.1 flash recipe` (91), `Native DirectX 12 on Linux` (78),
`Thor uses DP1 for display cannot work` (56), `DGX Spark repeatedly rebooting after most
recent update` (53), `GLM-5.3-Flash: 320B total / 18B active` (52),
`Locked Out of my DGX Spark` (29).

## Phenomena, strongest first

### 1. A 550B model emitting multilingual token soup (11 Nov 2026)
`nvidia/nemotron-3-ultra-550b-a55b`. Three separate reports the same day, **reproducing in
NVIDIA's own playground**, so it is not a client or proxy artefact.

- Single word prompt `test` -> the "Thinking..." panel fills with random tokens, e.g.
  `sognitiveden-Re|` and `ByyDevelopmentExperiment.N-Perresexfinal-Re-Re-Gu---`.
- Direct `curl`, prompt `hola`, `max_tokens: 500` -> `content: null`, ~500 tokens of soup in
  `reasoning_content`, `finish_reason: length`. The model burns its whole budget on garbage
  and never answers.
- Streaming: HTTP 200, 7 events, 12 incoherent characters of reasoning, **empty final
  response**, `finish_reason: stop`, 1.22 s.
- One reporter: "Seems Nemotron Ultra's bugs started to happen today. In previous days it
  was fine."

### 2. The 16,384-token cliff (27 Oct 2026)
Model metadata advertises `max_tokens: 262144`. Actual completions stop at **exactly
16,384** with `finish_reason: length` even when `max_tokens: 40000`.
Reproduction: prompt "Write the integers from 1 to 20000, one per line",
`x-request-id: RRNmS1T38TQIsi1ufxeI0muX`. The **same request to
`nvidia/NVIDIA-Nemotron-3.5-Super-VL` returned the full 40,000 tokens**
(`R43Vi6nEiRlG09qIM8DGK8fM`). So the cap is per-model, hard-coded, and contradicts the
published metadata.

### 3. A sensor that lies — false THERMAL_PROTECTION (6 Nov 2026)
Water-cooled ASUS TUF OC RTX 4090, 40-50 C, nothing above 60 C (memory/hotspot via HWiNFO).
`NvAPI_GPU_GetPerfDecreaseInfo` returns `THERMAL_PROTECTION` **~3x per second**, in 10-30 ms
bursts, under load. Clock never drops, NVML reports no thermal or power slowdown.
Consequence: World of Warcraft Forever polls that API and **caps the game at 60 FPS**.

### 4. Thermal hysteresis — AGX Thor refuses to boot when warm (9-10 Nov 2026)
Spec: operates to 80 C. Observed: runs fine to ~50 C surface, but **shut down at 50 C and
power on again -> no boot until it cools**. NVIDIA's reply: "The system won't fail to boot
based on the condition you mentioned." Unexplained.

### 5. Fans that ignore temperature (DGX Spark, 53-msg thread)
Reboot loop after the 1024 firmware update; correlated with a **second monitor on USB-C**
(HDMI-only seemed stable). A fix shipped, and on 9 Nov a user reported "the same reboot loop
still exists after this fix. The only way out was going back to 1019."
Separately: fans barely spin at high temperature; "86-92 C during inference" with thermal
throttling. An NVIDIA engineer conceded "a handful of thermal/throttling concerns that
remain open and under investigation".

### 6. Bricked by your own password (29 msgs, 3-5 Nov 2026)
Owner locked out of a DGX Spark. RMA refused **because he had set a password**; two weeks of
daily attempts failed; the thread's diagnosis is that the blocker is the **TPM**, not BIOS, so
pulling/reflashing the BIOS chip does not help. His summary: "dont tell NVIDIA that you set
the password. It means they dont replace it."

### 7. Catalog entries that cannot be called
- `Kimi K3.1 Pro` is listed as a **Free Endpoint** but every programmatic call returns 404;
  the model page itself says API access is "not available yet". Reporter's words: "a listing
  that cannot be called should not be labeled as a free endpoint".
- `Kimi 2.6` still listed, always 404. Community explanation: "They simply forgot to remove
  the endpoint... deprecated long time ago", and "they switched to the 'use it briefly to
  evaluate it and we'll deprecate it' tactic".
- `DeepSeek V4.1 Flash`: still working but "almost 80% of the time I just get Error 504
  Gateway Timeout" (8 Nov); "Internal server error happen too much for me" (9 Nov).

This is the same defect class the lab already logged as **catalog != entitlement**
(`wiki/MODEL-400.md`): the catalog's `status: active` is not an entitlement.

### 8. Region-locked phone verification
Kazakhstan (+7), Kyrgyzstan (+996) and Pakistan (+92) are missing from the verification
country list, so no API key can be generated. Five separate requests on 11 Nov alone.
NVIDIA's forum answer is a boilerplate: "Account access issues are not handled here through
the forums."

### 9. Display path, echoing the lab's own finding
`Thor uses DP1 for display cannot work`: after pinmux + DCB edits, the display stays dead and
`/sys/class/drm` still exposes `card2-HDMI-A-1` instead of a DP node. Resolved 11 Nov as
**hardware** - "both DP channels were caused by hardware issues". Same failure shape as
`wiki/USB-C-HDMI-NO-VIDEO.md`: the sysfs node tells you what the board actually negotiated,
not what the pinmux claims.

## Product facts worth keeping (announcements, not phenomena)

| product | the number that matters |
|---|---|
| Nemotron 3.5 Lightning | open **30B MoE / 3B active**, built for always-on agents, **runs in Ollama on-device** (12 Aug 2026) |
| Nemotron 3.5 Super VL | open multimodal (text/image/doc/video), "highest throughput in its class" (15 Oct) |
| NeMo Switchyard | routes each agent step to a different model |
| Nemotron 3 Diarization | who-spoke-when, including overlapping speech |
| NeMo Relay | traces Hermes tool calls and retries to expose wasted work |
| Holoscan 5.0 | rebuilt runtime, **HoloMQ** zero-copy IPC with C++/Python/Rust/C# bindings, CUDA 13, Holoscan Coding Agent |
| Cosmos 3 | open world models; serving study is latency-vs-throughput on vLLM-Omni/Nebius |
| OSMO | open-sourced scheduler (per Marktechpost, 14 Sep) |
| GTC Berlin | 20-22 Oct 2026, keynote 21 Oct 11:00 CEST |

## Reproduce

    checkmail nvidia          # 48 hits / 30d, forum noise removed
    checkmail forums          # thread-collapsed view
    checkmail read <uid>      # one message, clean text

Harvest scripts: `/root/checkmail.py`; one-off readers under `/tmp/opencode/`
(`forum_phenomena.py`, `thread_pick.py`, `nvidia_location_extract.py`).
