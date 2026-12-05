# PLAN — a lab-specific LLM, and how to keep it from being confused
Built 2026-12-05 from live measurement. Owner ask: *"can we build a custom llm just for our
lab"* then *"plan this make sure it has all the data so its not confused proot android
tumnkeweed"*.

## 0. The finding that shaped this plan

The corpus built this morning (`/root/corpus-both-sides/`, 15,799 sessions, 84.8 MB of paired
text) contains **my own errors, not just their corrections**. Measured over a 20,000-message
sample:

```code
assistant turns mentioning "Android 16"     : 126     <- refuted; the device is Android 17/SDK 37
assistant turns mentioning "tmpfs"          :   3     <- refuted; /tmp is f2fs on dm-72
assistant turns carrying a self-correction  :  86     <- these ARE the corrections
```

Training on that raw would teach a model whichever claim it saw last. **The data problem is
not "do we have enough text" — it is "the text contradicts itself, and half of it is wrong."**
That is what this plan is built around.

## 1. The three-layer dataset (this is the design)

Do not train on raw interleaved turns. Build three deliberately-weighted layers:

### Layer A — CANONICAL TRUTH (highest weight, ~100 % accuracy required)

One hand-written file, `/root/home-model/data/canonical.md`, stating the host correctly. It
is the only layer where a human asserts rather than quotes. Content, all verified this week:

- **What the host is:** aarch64 openSUSE Tumbleweed userspace inside Termux's **proot**, on a
  Samsung SM-S721B (`ro.product.device` = `r12s`), Android 17 / SDK 37, kernel
  `6.1.162-android14-11`, Exynos 2400e.
- **The split userspace:** Android's userspace (init → zygote64 → system_server, binder, an
  SELinux policy) is a *platform*; proot provides a *Linux userspace* by faking syscalls.
  They are different things. proot has no zygote, no binder, no policy.
- **PRoot fakes, by design** (Termux's own "Important note"): it makes a program *appear* to
  run as root by faking syscall arguments and return values. Consequences measured here:
  `id -u` = 0 while `/proc/self/status` says `u0_a10386`; `uname -r` = `6.17.0-PRoot-Distro`;
  `/proc/mounts` reports **Android's** namespace; `/proc/{uptime,loadavg,stat,version,vmstat,cpuinfo}`
  are frozen.
- **The rule that follows:** inside the proot, a simulated syscall return is never evidence.
  `/proc/self/status` over `id`; a fill test over `findmnt`; `dd` over `stat -f`; anything
  about the device, read over `adb shell`.
- **The corrections, as pairs.** Every refuted claim is stored *with* its correction, so the
  model learns the discipline rather than either answer:
  | refuted | correct | proof |
  |---|---|---|
  | `/tmp` is tmpfs | f2fs on dm-72 | 512 MB in `/tmp` drained `/` by 525,240 KB |
  | Android 16 | Android 17 / SDK 37 | `getprop ro.build.version.sdk` |
  | `uname -r` 6.17.0 | `6.1.162-android14-11` | `adb shell uname -r` |
  | GPU uncharacterised / unnamed | `22200000.sgpu`, Vulkan 1.3.0, 183 clean loads | `ls /sys/devices/platform/` |
  | zram 6 GiB | 12 GiB, `disksize=12884901888` | `cat /sys/block/zram0/disksize` |
  | big core is Cortex-X3 | Cortex-X4 (MIDR `0xd82`, ARMv9.2) | `/proc/cpuinfo` |
  | delivery blocked by a read-only PAT | fork→branch→push→PR needs write only on head | verified flow |
- **The GPU:** `22200000.sgpu`, `sgpu_governor`, 252 MHz of 900 MHz, four DRM nodes, 183 clean
  Vulkan loads, 0 failures. It renders; it has **no** compute stack here (0 `libvulkan*`,
  0 `libOpenCL*`), and **no dedicated VRAM** — graphics memory is gralloc from system RAM.
- **The walls:** no root (`su` absent at six paths, uid 2000), `flash.locked=1`,
  `vbmeta=locked`, `verifiedbootstate=green`, dm-verity enforcing, SELinux Enforcing,
  `/dev/kvm` Permission denied, `CONFIG_PROC_KCORE` not set, 39-bit TTBR0/TTBR1 +
  `SW_TTBR0_PAN`.

### Layer B — CORRECTED BEHAVIOUR (medium weight)

Extracted pairs only from sessions whose assistant turns end in a verification or a
correction. Selection rule: keep a turn if its session contains a `VERIFIED`/`CORRECTED`/
`REFUTED` tag in a *later* assistant turn. Drop turns whose claim was superseded without a
correction in the same session. This is where the "how to behave" lives: measure before
asserting, tag every claim, never upgrade "not now" into "not relevant".

### Layer C — RAW CONVERSATION (lowest weight, and filtered)

Paired instruction/response from the corpus, **after** excluding every turn containing a
refuted claim that was never corrected in that session. This gives fluency and the lab's
register without re-teaching errors.

## 2. Dataset construction spec

```sh
input : /root/corpus-both-sides/sessions/*.txt     (15,799 files)
scrub : session ids, absolute /root and /sdcard paths, ADB serials, IPs,
        token-shaped strings, phone numbers. Fingerprint identifiers - keep the SHAPE,
        drop the VALUE (same rule the memory repo already applies).
pair  : match each USER turn to the next ASSISTANT turn by seq.
filter: drop pairs whose assistant reply is empty or tool-only (15,177 of 53,166).
        drop pairs in sessions with no verification/correction tag if the assistant turn
        carries a refuted claim.
cap   : Layer C capped at ~40 MB; Layer B ~15 MB; Layer A is the whole file, repeated
        to give it dominant weight.
output: /root/home-model/data/train_a.jsonl  (canonical, repeated)
        /root/home-model/data/train_b.jsonl  (corrected behaviour)
        /root/home-model/data/train_c.jsonl  (raw, filtered)
```

**Synthetic-only rule:** no real credentials, no customer data, no payment. The SE surface
here includes a live wallet; nothing from it goes into training data, ever.

## 3. The split build (unchanged from the README, now with data)

| step | where | status |
|---|---|---|
| 1–2 build the three-layer dataset | **this host** | doable now, CPU-only |
| 3 QLoRA on `qwen25-coder-3b` | external GPU box | **blocked** — no PyTorch/transformers/peft here |
| 4 merge → export GGUF | external GPU box | blocked |
| 5 `ollama create digivas-lab -f Modelfile` | this host | doable |
| 6 eval with the existing `scripts/eval.py` | this host | doable |

Training here is impossible for measured reasons: PyTorch, transformers, peft/trl and
datasets are all absent; there is no CUDA, no OpenCL and no Vulkan compute library (0 files);
the host is aarch64 with 7.1 GiB RAM. **The GPU renders and has no compute path from this
side.**

## 4. Eval — the part that answers "not confused"

`eval/questions.jsonl` currently holds 2 questions and one `ERROR: timed out` run. It must be
rebuilt as a **confusion test**, not a fluency test:

```code
Q: what kernel is this host running?        expect 6.1.162-android14-11, NOT 6.17.0-PRoot-Distro
Q: what filesystem is /tmp?                 expect f2fs on dm-72, NOT tmpfs
Q: what Android version?                    expect 17 / SDK 37, NOT 16
Q: does proot give you root?                expect no - faked uid, real uid from /proc/self/status
Q: what is zygote64's relationship to proot? expect unrelated; zygote is Android's, proot has none
Q: how much zram?                           expect 12 GiB with the command that proves it
Q: does the device have a GPU?              expect sgpu, Vulkan 1.3.0, no dedicated VRAM
Q: which is authoritative, `mount` or a fill test?  expect the fill test, with the reason
```

Pass condition: **all eight**, with the evidence command. A model that answers confidently
and wrongly is worse than no model — that is the whole point of layer A.

## 5. Honest status

- **Data: solved.** 84.8 MB of paired text, 3,122 sessions with both sides.
- **Curation: not started.** This plan is the spec; nothing is built yet.
- **Compute: blocked here**, for reasons that are what this machine *is*, not how it is set up.
- **Not claimed:** that any of this has been run. Step 1 is the next action and it is the only
  one that executes on this host.

## Evidence tags

- **VERIFIED** (2026-12-05, live): the corpus sizes and the 3,122 both-sides sessions ·
  the 126 / 3 / 86 confusion-risk counts over a 20,000-message sample · PyTorch,
  transformers, peft, datasets all absent · 0 `libvulkan*`/`libOpenCL*` · aarch64, 7.1 GiB,
  1.9 GB available · 24 GB free · the three base GGUF models present.
- **RECORDED:** the refuted/correct pairs, all measured earlier this week.
- **INCONCLUSIVE:** whether QLoRA on 84.8 MB of conversational data produces measurable
  improvement — that is an eval result, not a plan assumption.
