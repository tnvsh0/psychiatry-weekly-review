"""Run the multimodal QC judge through the Antigravity CLI (`agy`).

Why this exists: the judge used to call the paid Gemini API. `agy` runs the
same class of model on the account's own consumer subscription, so the judge
costs nothing. Everything below is the accumulated result of getting that to
work headlessly on the VM -- each rule here was a failure first.

    1. ATTACHMENTS MUST BE ABSOLUTE PATHS. agy's shell cwd is its own scratch
       directory, never the directory you launched it from. Hand it a relative
       `@name.mp3` and it does not fail -- it goes looking, first with
       find_by_name, then `Get-ChildItem -Path C:\\ -Recurse`, i.e. a scan of
       the whole disk. Headless mode auto-denies that command and you get an
       empty response with no error worth reading.

    2. THE PROMPT MUST BE INLINE, NOT `@prompt.txt`. Referencing a text file
       makes agy reach for a file-read tool that needs the same denied
       permission. Inlining 20-30 KB works.

    3. agy STILL NEEDS `read_file(<dir>)` ALLOWED for the attachment directory.
       That is the one permission this requires; see vm/setup_agy.sh.

    4. ONLY A PRO-CLASS MODEL SURVIVES THE FULL PROMPT. Measured 2026-09-07 on
       six episodes: gemini-3.1-pro-high attaches the audio and returns a clean
       verdict, while 3.8/3.7/3.6-flash all abandon the attachment and try to
       shell out (`powershell`, `Get-ChildItem`, `python -c`) once the prompt
       is this long. The flash models CAN hear audio -- they transcribe a short
       probe correctly -- they just lose the thread on a 20 KB instruction.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

# Pro-class is not a preference here, it is the only tier that works; see (4).
#
# Was "gemini-3.1-pro-high" until agy updated itself and dropped that model:
# from about 2026-10-13 every judge call failed with "invalid model selection",
# which agy reports as an empty response with status=ERROR — the same line as
# every other failure — so for a week nothing said the judge was gone. agy
# 1.4.3 offers Gemini 4 Argon as its Pro-class model. If the model disappears
# again, _model_missing() below now names it, and the owner gets one alert.
DEFAULT_AGY_MODEL = os.environ.get("AGY_JUDGE_MODEL", "gemini-4-neon-high")

# agy renames its models every few weeks (gemini-3.1-pro → Gemini 4 Argon in
# October, Argon → Neon/Carbon/Hydrogen in December), and each time the judge
# stopped dead until someone noticed. Instead of one name, the judge takes the
# first of these that agy currently offers. Neon was verified on 2026-12-17 to
# hear a Hebrew episode through read_file. Flash-class models are deliberately
# absent: they cannot follow the judge prompt; see (4).
JUDGE_MODEL_PREFERENCE = [
    DEFAULT_AGY_MODEL,
    "gemini-4-neon-high", "gemini-4-neon-xhigh",
    "gemini-4-carbon-high", "gemini-4-hydrogen-high",
    "gemini-4-argon-high",
]


def _available_judge_model(exe: str) -> str:
    """The first preferred judge model that agy offers right now."""
    try:
        out = subprocess.run([exe, "models"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=120).stdout
    except Exception:
        return DEFAULT_AGY_MODEL
    offered = {ln.split()[0] for ln in out.splitlines() if ln.strip() and "\t" in ln}
    for m in JUDGE_MODEL_PREFERENCE:
        if m in offered:
            return m
    return DEFAULT_AGY_MODEL

# A judge call runs 5-10 minutes: it listens to a 25-45 minute episode and
# reads a chapter. agy's own default is 5 minutes, which cuts off mid-verdict.
AGY_TIMEOUT = os.environ.get("AGY_PRINT_TIMEOUT", "25m")

# Belt and braces: --print-timeout should end the run, but a wedged agy would
# otherwise hang the nightly job forever.
_SUBPROCESS_TIMEOUT_S = 2400


def agy_available() -> bool:
    """True when the agy binary exists and is signed in."""
    return _agy_exe() is not None


def _agy_exe() -> str | None:
    exe = shutil.which("agy")
    if exe:
        return exe
    # The installer puts it here and appends PATH to ~/.bashrc, which a cron
    # job never sources.
    #
    # exists() is wrapped because it can RAISE, not just return False: with
    # `sudo -u User -E` the process runs as User while HOME stays /root, so
    # Path.home() resolves to /root/.local/bin/agy and stat() gives
    # PermissionError. That crashed the whole retroactive QC run on
    # 2026-09-14 before it judged a single episode.
    for cand in (Path.home() / ".local/bin/agy",
                 Path("/home/User/.local/bin/agy")):
        try:
            if cand.exists():
                return str(cand)
        except OSError:
            continue
    return None


def _extract_verdict(text: str) -> dict | None:
    """Pull the JSON verdict out of agy's reply.

    gemini-3.1-pro-high sometimes wraps the object in a ```json fence and
    sometimes does not, so both have to work.
    """
    text = (text or "").strip()
    if not text:
        return None
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text).strip()
    start = text.find("{")
    if start == -1:
        return None
    try:
        return json.loads(text[start:text.rfind("}") + 1])
    except json.JSONDecodeError:
        return None


# agy reads an attachment natively most of the time, but it is an agent: now
# and then it decides the file is something to PROCESS rather than something it
# already has, and reaches for a shell. On 2026-09-13/14 it tried
#   cat "…/030 - 26 Youth Suicide.pdf" | pdftotext - -
# on four episodes out of roughly twenty-five. Headless mode auto-denies the
# `command` permission, so the reply came back empty and those episodes went
# unjudged. Allowing pdftotext would only move the problem to the next tool it
# thinks of, so the fix is to tell it plainly that the files are already here.
_NO_TOOLS = (
    "The files above are ATTACHED and already available to you directly: read "
    "the PDF and listen to the audio as attachments. Do NOT run any command, "
    "shell pipeline or tool to open, convert, extract or transcribe them — no "
    "cat, no pdftotext, no ffmpeg. Any such call is denied and you will "
    "produce nothing.\n\n"
)

# agy 1.5 (December 2026) stopped turning `@/path` in a -p prompt into an
# attachment: the reference stays plain text, and every model answered "no audio
# was attached". Media now reaches the model through agy's own read_file tool,
# which returns audio and PDF as media rather than text. So the judge asks for
# exactly that tool on exactly these files, and nothing else. read_file needs
# the allow rules vm/setup_agy.sh writes for the two repositories.
_READ_FILES = (
    "First use the read_file tool on each of these files, which are ATTACHED "
    "media: {paths}. read_file returns the audio itself — listen to it in full. "
    "Use read_file only for these files, and no other tool: no shell, no "
    "commands, no conversion.\n\n"
)

# Retries, because every way this fails is intermittent rather than a broken
# setup, and the same call usually comes back clean on the next attempt.
#
# Two distinct failures need them. agy sometimes reaches for a shell to
# "process" an attachment and gets denied; and sometimes it simply answers
# without loading the media at all. The second is visible in its own
# conversation store: a run that ingested the audio records five steps and a
# ~56 MB database, one that skipped it records two steps and ~200 KB. No error
# is raised either way — it just answers, confidently, on the text alone.
#
# Three attempts because on 2026-09-15 it happened on two of eight calls; at
# that rate two attempts still leave a few per cent that reach the gate with no
# verdict, and each of those costs a held episode.
_ATTEMPTS = 3


def ask_agy(system: str, user: str, model: str | None = None,
            attempts: int = 2) -> str | None:
    """A plain text completion through agy. Returns the reply, or None.

    Much simpler than the judge: no attachment means no file to find, no
    read permission, and none of the failure modes in the notes above. Used
    for the digests and the QC-trends proposal, which are text in, text out —
    both of which stopped working when the Gemini API key was deleted on
    2026-09-14, for no better reason than that nothing had moved them across.

    The prompt goes in on STDIN, not as `-p`. On 2026-09-20 the clinical-
    questions digest, which quotes 121 articles, died with
    `OSError: [Errno 7] Argument list too long` before agy was even started:
    Linux caps a single argv entry at 128 KB. agy reads a piped prompt the same
    way it reads `-p`, with no such limit. (The judge still uses `-p`: its
    prompt is ~25 KB and its `@path` handling is the fragile part — see (1).)
    """
    exe = _agy_exe()
    if not exe:
        return None
    for _ in range(max(1, attempts)):
        try:
            proc = subprocess.run(
                [exe,
                 "--model", model or DEFAULT_AGY_MODEL,
                 "--print-timeout", AGY_TIMEOUT,
                 "--output-format", "json"],
                input=f"{system}\n\n{user}",
                capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=_SUBPROCESS_TIMEOUT_S)
            quota = _quota_exhausted(proc.stdout, proc.stderr)
            if quota:
                print(f"  {quota}")
                return None
            reply = (json.loads(proc.stdout or "{}").get("response") or "").strip()
            if reply:
                return reply
        except (subprocess.TimeoutExpired, json.JSONDecodeError):
            continue
    return None


_QUOTA_MARKERS = ("RESOURCE_EXHAUSTED", "Individual quota reached")


def _quota_exhausted(stdout: str | None, stderr: str | None) -> str | None:
    """The subscription's daily allowance, or None if that is not the problem.

    agy answers a quota refusal with `status: ERROR` and an empty response, which
    is indistinguishable from its other failures unless the error text is read.
    On 2026-09-25 and 09-26 that cost nine episodes: every judge call failed,
    every episode was held (correctly), and the logs said only "empty response",
    so nothing explained that the account had simply run out until someone ran
    agy by hand. The allowance had gone on a large re-judging campaign two days
    earlier.

    Retrying is pointless here — the reset is hours or days away — so the caller
    stops immediately, and the message carries the reset time agy reports.
    """
    # A reply that succeeded is never a refusal, whatever its text says. This
    # used to search the whole output for markers that included a bare "429",
    # so any answer containing those digits -- a sample size, a token count, a
    # PMID, and PubMed's IDs reached 429xxxxx in autumn 2026 -- was thrown away
    # as "quota exhausted", with an alert saying it resets in "?". It cost
    # judge verdicts and most of the weekly digests.
    try:
        if json.loads(stdout or "{}").get("status") == "SUCCESS":
            return None
    except (json.JSONDecodeError, AttributeError):
        pass
    blob = f"{stdout or ''}\n{stderr or ''}"
    if not any(m in blob for m in _QUOTA_MARKERS):
        return None
    when = re.search(r"Resets in ([0-9hms]+)", blob)
    msg = ("agy's subscription quota is exhausted"
           + (f" — resets in {when.group(1)}" if when else "")
           + ". No verdict is possible until then, so episodes will be held. "
             "Judge them afterwards with qc_drafts.py / --judge-only.")
    _remember_quota(when.group(1) if when else "")
    _notify_quota_once(when.group(1) if when else "?")
    return msg


# Where the reset time is remembered, so other parts of the pipeline can ask
# "is the judge blind right now?" without spending a call to find out. In the
# cache directory rather than /tmp: the VM reboots for every scheduled run, and
# a marker that disappears on reboot would be forgotten exactly when it matters.
_QUOTA_MARKER = Path("/home/User/.cache/agy-quota-until")


def _parse_reset(resets_in: str) -> float:
    """'82h6m1s' -> seconds."""
    total = 0.0
    for value, unit in re.findall(r"(\d+)([hms])", resets_in or ""):
        total += int(value) * {"h": 3600, "m": 60, "s": 1}[unit]
    return total


def quota_blocked_for() -> float:
    """Seconds until agy's quota resets, or 0 when it is not known to be out.

    Callers use it to skip work that cannot possibly succeed — regenerating a
    held episode while no judge exists produces a second unjudged episode and
    nothing else.
    """
    try:
        until = float(_QUOTA_MARKER.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return 0.0
    return max(0.0, until - time.time())


def _remember_quota(resets_in: str) -> None:
    secs = _parse_reset(resets_in)
    if not secs:
        return
    try:
        _QUOTA_MARKER.parent.mkdir(parents=True, exist_ok=True)
        _QUOTA_MARKER.write_text(str(time.time() + secs), encoding="utf-8")
    except OSError:
        pass


def _notify_quota_once(resets_in: str) -> None:
    """One ntfy message per exhaustion, not one per episode.

    Without this the only signal is a held episode, which looks exactly like a
    bad episode. The owner needs to know the difference: one is the gate working,
    the other is the gate blind.

    "Once" is kept by a timestamp, not by the message text. The first version
    keyed the marker on agy's countdown ("81h59m12s"), which is different on
    every single call — so a run of 21 episodes sent 21 identical alerts on
    2026-09-30. The marker now holds the reset time itself: while that is still
    in the future, the owner has already been told.
    """
    topic = (os.environ.get("NTFY_TOPIC") or "").strip()
    if not topic:
        return
    marker = _QUOTA_MARKER.with_name("agy-quota-notified")
    try:
        if float(marker.read_text(encoding="utf-8").strip()) > time.time():
            return
    except (OSError, ValueError):
        pass
    try:
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(str(time.time() + (_parse_reset(resets_in) or 3600)),
                          encoding="utf-8")
    except OSError:
        pass
    body = (f"מכסת agy נגמרה ומתאפסת בעוד {resets_in}.\n\n"
            f"עד אז אין שופט, וכל פרק ייעצר ולא יתפרסם. "
            f"אחרי האיפוס אפשר לשפוט את מה שנעצר ולפרסם את מה שעובר.")
    req = urllib.request.Request(
        f"https://ntfy.sh/{topic}", data=body.encode("utf-8"),
        headers={"Title": "agy: quota exhausted", "Priority": "high"})
    try:
        urllib.request.urlopen(req, timeout=15).read()
    except Exception:
        pass


def _model_missing(stdout: str | None, stderr: str | None,
                   model: str) -> str | None:
    """The judge's model has been removed from agy, or None.

    agy updates itself, and an update can drop a model: on 2026-10-13 or so
    gemini-3.1-pro-high vanished, and every judge call since answered
    "invalid model selection … not recognized as a known model". Without this
    the log said only "empty response (status=ERROR)" for a week, while ten
    backfilled episodes slipped out unjudged and thirty-nine waited as drafts.
    """
    blob = f"{stdout or ''}\n{stderr or ''}"
    if "invalid model selection" not in blob and "not recognized as a known model" not in blob:
        return None
    offered = re.findall(r"^\s{2,}(\S.*)$", blob, flags=re.M)[:8]
    msg = (f"agy no longer offers the judge's model '{model}'"
           + (f" — it offers: {', '.join(offered)}" if offered else "")
           + ". Set AGY_JUDGE_MODEL (or DEFAULT_AGY_MODEL) to a Pro-class "
             "model; Flash cannot follow the judge prompt.")
    _alert_once("agy-model-missing",
                "agy: judge model gone",
                f"המודל של השופט ({model}) כבר לא קיים ב-agy אחרי עדכון. "
                f"עד שיוחלף אין שופט וכל פרק נעצר.")
    return msg


def _alert_once(key: str, title: str, body: str, hours: float = 24) -> None:
    """One ntfy alert per `key` per `hours` — never one per episode."""
    topic = (os.environ.get("NTFY_TOPIC") or "").strip()
    if not topic:
        return
    marker = _QUOTA_MARKER.with_name(f"alert-{key}")
    try:
        if float(marker.read_text(encoding="utf-8").strip()) > time.time():
            return
    except (OSError, ValueError):
        pass
    try:
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(str(time.time() + hours * 3600), encoding="utf-8")
    except OSError:
        pass
    req = urllib.request.Request(
        f"https://ntfy.sh/{topic}", data=body.encode("utf-8"),
        headers={"Title": title, "Priority": "high"})
    try:
        urllib.request.urlopen(req, timeout=15).read()
    except Exception:
        pass


# agy's read_file hands back nothing it can hear for (a) audio over roughly
# 20 MB and (b) AAC/M4A, even under an .mp3 name. On 2026-12-20 an 18.7 MB
# episode came back "audio content could not be read" and went unjudged, and
# NotebookLM's new Immersive format downloads as stereo M4A of ~25 MB. Both
# reached the judge only as a regular-sized MP3. So the judge gets a mono
# 64 kbps MP3 copy beside the original (same folder, which read_file is allowed
# to open) whenever the original is large or not MP3; the copy is removed
# afterwards. Speech loses nothing the judge needs at that rate.
_JUDGE_MAX_BYTES = 14 * 1024 * 1024


def _audio_codec(p: Path) -> str:
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "a:0",
             "-show_entries", "stream=codec_name", "-of", "csv=p=0", str(p)],
            capture_output=True, text=True, timeout=60)
        return out.stdout.strip().lower()
    except Exception:
        return ""


def _judgeable(p: Path) -> tuple[Path, bool]:
    """(path to give the judge, whether it is a temporary copy)."""
    p = Path(p)
    if p.suffix.lower() not in _AUDIO_SUFFIXES or not shutil.which("ffmpeg"):
        return p, False
    try:
        big = p.stat().st_size > _JUDGE_MAX_BYTES
    except OSError:
        return p, False
    if not big and _audio_codec(p) in ("mp3", ""):
        return p, False
    out = p.with_name(p.stem + ".judge.mp3")
    r = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-i", str(p), "-ac", "1",
         "-codec:a", "libmp3lame", "-b:a", "64k", str(out)],
        capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not out.exists():
        return p, False
    return out, True


def judge_with_agy(prompt: str, attachments: list[Path],
                   model: str | None = None) -> tuple[dict | None, str]:
    """One judge call. Returns (verdict, diagnostic) -- verdict is None on
    failure and the diagnostic always says which of the ways it failed, so a
    silent empty reply can never be mistaken for a clean pass."""
    exe = _agy_exe()
    if not exe:
        return None, "agy binary not found (install it, or set PATH)"

    missing = [str(a) for a in attachments if not Path(a).exists()]
    if missing:
        return None, f"attachment missing: {missing}"

    shrunk = [_judgeable(Path(a)) for a in attachments]
    try:
        return _judge(exe, prompt, [a for a, _ in shrunk], model)
    finally:
        for a, temp in shrunk:
            if temp:
                a.unlink(missing_ok=True)


def _judge(exe: str, prompt: str, attachments: list[Path],
           model: str | None) -> tuple[dict | None, str]:
    # See (1): absolute, resolved, no symlinks left to guess at.
    refs = _READ_FILES.format(
        paths=", ".join(str(Path(a).resolve()) for a in attachments))
    model = model or _available_judge_model(exe)
    last = "no attempt made"
    for attempt in range(1, _ATTEMPTS + 1):
        verdict, last = _one_call(exe, refs, prompt, model, attachments)
        if verdict is not None:
            return verdict, (last if attempt == 1
                             else f"{last} (on attempt {attempt})")
        # Retries help with the intermittent failures; they cannot conjure
        # quota or a model that no longer exists. Stop, so a whole run's worth
        # of episodes does not spend three attempts each rediscovering it.
        if last.startswith(("agy's subscription quota", "agy no longer offers")):
            return None, last
    return None, last


def _one_call(exe: str, refs: str, prompt: str, model: str | None,
              attachment_paths: list[Path]) -> tuple[dict | None, str]:
    try:
        proc = subprocess.run(
            [exe, "-p", f"{refs}{prompt}",  # see (2): inline prompt; _READ_FILES
             "--model", model or DEFAULT_AGY_MODEL,
             "--print-timeout", AGY_TIMEOUT,
             "--output-format", "json"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=_SUBPROCESS_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return None, f"agy did not return within {_SUBPROCESS_TIMEOUT_S}s"

    quota = _quota_exhausted(proc.stdout, proc.stderr)
    if quota:
        return None, quota
    missing = _model_missing(proc.stdout, proc.stderr, model or DEFAULT_AGY_MODEL)
    if missing:
        return None, missing

    try:
        env = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError:
        return None, (f"agy did not return JSON (rc={proc.returncode}): "
                      f"{(proc.stdout or proc.stderr or '')[:200]}")

    # Whatever happens below, the copies agy keeps of this call go away before
    # we return. See _discard_conversation for why that matters.
    cid = env.get("conversation_id")
    try:
        denied = env.get("denied_actions") or []
        reply = (env.get("response") or "").strip()
        if not reply:
            if denied:
                acts = ", ".join(a.get("action", "?") for a in denied)
                return None, (f"agy produced no output; it was denied [{acts}] — "
                              f"it tried to process an attachment with a tool "
                              f"instead of reading it directly.")
            return None, f"agy returned an empty response (status={env.get('status')})"

        verdict = _extract_verdict(reply)
        if verdict is None or verdict.get("accuracy") is None:
            return None, f"could not parse a verdict from: {reply[:200]}"

        took = env.get("duration_seconds") or 0
        usage = env.get("usage") or {}
        seen = usage.get("input_tokens") or 0

        # DID IT ACTUALLY LISTEN? agy sometimes answers confidently having
        # ingested only the text: on 2026-09-15 dulcan-030 was scored 5/5/5 with
        # no discrepancies in 49 seconds on 14,744 input tokens, and published on
        # the strength of it. A verdict reached without hearing the episode is
        # worse than no verdict at all, because nothing downstream can tell the
        # difference.
        audio_bytes = _audio_bytes(attachment_paths)
        if audio_bytes:
            # The evidence is the token count, NET of what the text costs by
            # itself. Until December 2026 the primary evidence was the size of
            # agy's conversation store, into which the media used to be copied;
            # agy 1.5 stores media as separate artifacts instead, so a judge
            # that genuinely heard the episode now leaves a store of a few
            # hundred KB, and that check would discard every honest verdict.
            #
            # The token check must subtract the text: the prompt and a chapter
            # PDF cost ~14.7K tokens with no audio at all, which is how a
            # 45.9 MB regeneration of dulcan-030 once passed unheard at 14,711
            # tokens. A 25-minute episode adds ~48K tokens of audio, far above
            # the 30% of it required here.
            text = _text_tokens_estimate(prompt, attachment_paths)
            expected = _expected_audio_tokens(attachment_paths)
            if seen < text + expected * 0.3:
                return None, (f"agy answered on {seen:,} input tokens; the "
                              f"text alone is ~{text:,} and the audio should "
                              f"add ~{expected:,} — it did not listen. "
                              f"Verdict discarded.")

        return verdict, f"ok in {took:.0f}s, {seen} input tokens"
    finally:
        _discard_conversation(cid)


def _audio_bytes(paths: list[Path]) -> int:
    total = 0
    for p in paths:
        try:
            if Path(p).suffix.lower() in _AUDIO_SUFFIXES:
                total += Path(p).stat().st_size
        except OSError:
            continue
    return total


def _conversation_bytes(conversation_id: str | None) -> int | None:
    """Size of agy's store for this conversation, or None if it is not found."""
    if not conversation_id:
        return None
    for home in (Path.home(), Path("/home/User")):
        db = home / ".gemini/antigravity-cli/conversations" / f"{conversation_id}.db"
        try:
            if db.exists():
                return db.stat().st_size
        except OSError:
            continue
    return None


# How long a conversation agy left behind is allowed to sit before the next
# judge call sweeps it up. Long enough to still be there when a run is being
# investigated the next morning, short enough that a few days of episodes
# cannot fill the disk.
_STALE_CONVERSATION_DAYS = 2


def _discard_conversation(conversation_id: str | None) -> None:
    """Delete agy's copy of one judge call, and any stale ones left behind.

    agy keeps the whole call on disk — the episode's audio and the chapter PDF —
    under conversations/<id>.db and brain/<id>/. At 20-90 MB per episode that
    reached 8.6 GB by 2026-09-17 and filled the VM's 20 GB disk, which broke the
    next judge call (agy returned an empty response), Chrome Remote Desktop, and
    anything else that needed a temporary file. The verdict itself is already in
    the repository, so once the listen check above has read the size, the copy
    has served its purpose.
    """
    for home in (Path.home(), Path("/home/User")):
        root = home / ".gemini/antigravity-cli"
        convs, brains = root / "conversations", root / "brain"
        try:
            if not convs.is_dir():
                continue
        except OSError:
            continue
        if conversation_id:
            _rm(convs / f"{conversation_id}.db")
            _rm(brains / conversation_id)
        # A crash, a timeout or an older build leaves stores nothing will ever
        # delete, so sweep those too rather than trusting every path to clean up
        # after itself.
        cutoff = time.time() - _STALE_CONVERSATION_DAYS * 86400
        for parent in (convs, brains):
            try:
                entries = list(parent.iterdir())
            except OSError:
                continue
            for entry in entries:
                try:
                    if entry.stat().st_mtime < cutoff:
                        _rm(entry)
                except OSError:
                    continue
        return


def _rm(path: Path) -> None:
    try:
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
        else:
            path.unlink(missing_ok=True)
    except OSError:
        pass


def _text_tokens_estimate(prompt: str, paths: list[Path]) -> int:
    """Deliberately generous guess at what the non-audio input costs, so the
    fallback errs toward discarding a doubtful verdict. ~3 characters per token
    for the Hebrew/English prompt; ~18 bytes per token for a chapter PDF, which
    is what put the book project's text-only calls at ~14.7K."""
    total = len(prompt) // 3
    for p in paths:
        try:
            if Path(p).suffix.lower() not in _AUDIO_SUFFIXES:
                total += Path(p).stat().st_size // 18
        except OSError:
            continue
    return total


_AUDIO_SUFFIXES = (".mp3", ".m4a", ".wav", ".aac", ".ogg", ".flac")
# Measured across both projects: NotebookLM audio runs a near-constant
# 1.84 MB/minute, which makes file size a usable proxy for duration.
_MB_PER_MINUTE = 1.84
_TOKENS_PER_AUDIO_SECOND = 32


def _expected_audio_tokens(paths: list[Path]) -> int:
    """Roughly what the attached audio alone should cost in input tokens."""
    total = 0
    for p in paths:
        try:
            if Path(p).suffix.lower() not in _AUDIO_SUFFIXES:
                continue
            minutes = Path(p).stat().st_size / (_MB_PER_MINUTE * 1024 * 1024)
            total += int(minutes * 60 * _TOKENS_PER_AUDIO_SECOND)
        except OSError:
            continue
    return total
