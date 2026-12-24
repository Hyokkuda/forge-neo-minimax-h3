"""Local MP4 generation information. No decoders, network access or workflow execution."""
import json
from pathlib import Path
import re
import struct

from . import __version__

LIMIT = 2 * 1024 * 1024
SCHEMA = "forge-neo-minimax-h3/1"


def _name(path):
    return str(path).replace(chr(92), "/").rsplit("/", 1)[-1]


def generation_info(p, request, generation, audio):
    """Explicit allowlist. Never serialize Forge options, input media or writer context."""
    if not getattr(p, "studio_embed", True):
        return None
    info = dict(schema=SCHEMA, version=__version__, studio_mode=p.studio_mode,
                prompt=p.studio_prompt, render_prompt=p.studio_render_prompt,
                auto_format=p.studio_format, target_seconds=p.studio_seconds,
                aspect=p.studio_aspect, short_edge=p.studio_short,
                seed=int(generation.seed), steps=p.steps,
                sampler=p.sampler_name, scheduler=p.scheduler, cfg=p.cfg_scale,
                video_shift=p.distilled_cfg_scale, audio_shift=request.audio_shift,
                base_width=request.width, base_height=request.height,
                first_frame=request.first_frame, last_frame=request.last_frame,
                references=request.references, reference_videos=request.reference_videos,
                reference_audios=request.reference_audios, include_audio=audio is not None,
                checkpoint=_name(p.studio_checkpoint.filename),
                modules=[_name(x) for x in p.studio_modules],
                sparse_attention=bool(p.studio_sparse), memory_saver=p.studio_reserve,
                enhanced_refinement=p.studio_report or None)
    if getattr(generation, "studio_latent", None):
        model, chunked = generation.studio_latent
        info.update(latent_upscaler=_name(model), latent_scale=2, temporal_chunking=chunked)
    return info


def metadata_args(directory, info, index):
    """Pass UTF-8 via a temporary FFmetadata input, outside Windows command-line limits."""
    if info is None:
        return ["-map_metadata", "-1"]
    raw = json.dumps(info, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    if len(raw.encode("utf-8")) > LIMIT:
        raise ValueError("Video Info exceeds 2 MiB. Shorten the prompt or turn off embedding.")
    file = Path(directory) / "tags.ffmeta"
    escaped = re.sub(r"([\\=;#])", lambda m: chr(92) + m[0], raw)
    file.write_bytes((";FFMETADATA1\ncomment=" + escaped + "\n").encode("utf-8"))
    return ["-f", "ffmetadata", "-i", str(file), "-map_metadata", str(index)]


def mp4_tags(path, track=None):
    """Read bounded UTF-8 text from iTunes and mdta tags. Seek over video payloads."""
    tags = {}
    remaining = LIMIT
    budget = 16000
    with Path(path).open("rb") as stream:
        def read(pos, size):
            stream.seek(pos)
            data = stream.read(size)
            if len(data) != size:
                raise ValueError("Truncated MP4")
            return data

        def boxes(start, end):
            nonlocal budget
            while start + 8 <= end:
                budget -= 1
                if budget < 0:
                    raise ValueError("Too many MP4 boxes")
                size, name = struct.unpack(">I4s", read(start, 8))
                body = start + 8
                if size == 1:
                    size, = struct.unpack(">Q", read(body, 8))
                    body += 8
                elif size == 0:
                    size = end - start
                if not body <= start + size <= end:
                    raise ValueError("Invalid MP4 box length")
                yield name, body, start + size
                start += size

        def metadata(start, end):
            nonlocal remaining
            names = {b"\xa9cmt": "comment", b"desc": "description", b"ldes": "description"}
            entries = []
            for name, a, b in boxes(start + 4, end):
                if name == b"keys":
                    for i, (kind, x, y) in enumerate(boxes(a + 8, b), 1):
                        if kind == b"mdta" and y - x <= 64:
                            names[struct.pack(">I", i)] = read(x, y-x).decode("utf-8", "replace").lower()
                elif name == b"ilst":
                    entries.append((a,b))
            for a,b in entries:
                for tag, x,y in boxes(a,b):
                    key = names.get(tag)
                    if key not in ("comment", "description", "prompt", "workflow", "parameters"):
                        continue
                    for kind, u,v in boxes(x,y):
                        if kind != b"data" or v-u < 8:
                            continue
                        size = v-u-8
                        if size > remaining:
                            raise ValueError("Too much metadata")
                        remaining -= size
                        tags[key] = read(u+8, size).decode("utf-8", "replace").rstrip("\0")

        found = False
        for kind, a,b in boxes(0, stream.seek(0, 2)):
            if kind != b"moov":
                continue
            found = True
            for item, x,y in boxes(a,b):
                if item == b"trak" and track is not None and not track:
                    from .legacy import video_track
                    try:
                        track.update(video_track(x,y,boxes,read))
                    except (ValueError,struct.error):
                        pass  # Unsupported track layout should not hide valid tags.
                if item == b"meta":
                    metadata(x,y)
                if item == b"udta":
                    for atom, u,v in boxes(x,y):
                        if atom == b"meta":
                            metadata(u,v)
        if not found:
            raise ValueError("No MP4 movie header")
    return tags


def _pretty(value):
    if isinstance(value, str):
        return value
    # Avoid expanding deeply nested third-party JSON into megabytes of indentation.
    raw = json.dumps(value, ensure_ascii=True, separators=(",", ":"))
    if len(raw) > 256000 or raw.count("[")+raw.count("{") > 256:
        return raw
    return json.dumps(value, indent=2, ensure_ascii=False)


def inspect_video(file):
    """Return inert text. Consumers must escape it before HTML display."""
    if not file:
        return "Drop an MP4 or an older H3 JSON file here.", "", ""
    try:
        path = Path(file)
        if path.suffix.lower() == ".json":
            with path.open("rb") as stream:
                raw = stream.read(LIMIT+1)
            if len(raw) > LIMIT:
                raise ValueError("Too large")
            data = json.loads(raw.decode("utf-8-sig"))
            if not isinstance(data, dict):
                raise ValueError("Invalid sidecar")
            origin = "Imported JSON"
        elif path.suffix.lower() == ".mp4":
            track = {}
            tags = mp4_tags(path,track)
            if not any(tags.values()):
                return "No embedded generation details found. For older H3 clips, try the matching JSON file.", "", ""
            data = {}
            for field in ("comment", "description"):
                try:
                    decoded = json.loads(tags.get(field, ""))
                except json.JSONDecodeError:
                    continue
                if isinstance(decoded, dict):
                    data = decoded
                    break
            if data.get("schema") != SCHEMA:
                from .legacy import read
                old = read(tags,track)
                if old:
                    return "Legacy Forge H3",old.pop("prompt"),_pretty(old)
                return ("Other MP4 metadata · read only", tags.get("parameters") or tags.get("prompt")
                        or tags.get("comment") or tags.get("description", ""), _pretty(tags))
            origin = "MiniMax H3 " + str(data.get("version", ""))
        else:
            raise ValueError("Wrong format")
        summary = [origin, data.get("studio_mode")]
        if "width" in data and "height" in data:
            summary.append(f"{data['width']} × {data['height']}")
        for key, label in (("frames", " frames"), ("fps", " FPS")):
            if key in data:
                summary.append(str(data[key])+label)
        if "seed" in data:
            summary.append("Seed " + str(data["seed"]))
        if isinstance(data.get("checkpoint"), str):
            summary.append(data["checkpoint"])
        prompt = data.pop("prompt", "")
        return " · ".join(str(s)[:100] for s in summary if s), _pretty(prompt), _pretty(data)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError, struct.error):
        return "Could not read this file. Choose an intact MP4 or H3 JSON with up to 2 MiB of metadata.", "", ""
