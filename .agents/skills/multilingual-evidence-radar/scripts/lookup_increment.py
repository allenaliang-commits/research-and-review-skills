"""Read a topic index and look up candidate identities without opening originals."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
from urllib.parse import unquote_plus, urlsplit, urlunsplit


def canonical_url(url):
    if not url:
        return ""
    parts = urlsplit(url.strip())
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password:
        raise ValueError("Expected a public HTTP(S) source address")
    kept = []
    for component in parts.query.split("&") if parts.query else ():
        key = unquote_plus(component.partition("=")[0]).casefold()
        if not key.startswith("utm_") and key not in {"gclid", "fbclid"}:
            kept.append(component)
    fragment = "" if re.fullmatch(r"page=\d+", parts.fragment) else parts.fragment
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path, "&".join(kept), fragment))


def normalize(value):
    return " ".join(value.casefold().split())


def local_path(root, relative, suffix):
    relative_path = Path(relative)
    if relative_path.is_absolute() or ".." in relative_path.parts or relative_path.suffix.lower() != suffix:
        raise ValueError(f"Invalid path within the topic root: {relative}")
    full_path = (root / relative_path).resolve(strict=True)
    if not full_path.is_relative_to(root) or not full_path.is_file():
        raise ValueError(f"Path leaves the topic root: {relative}")
    return full_path


def load_text(path, trace):
    data = path.read_bytes()
    trace.append({"path": str(path), "bytes": len(data)})
    return data.decode("utf-8-sig")


def index_fields(text):
    first, opening, rest = text.partition("\n")
    header, closing, _ = rest.partition("\n---")
    if first.rstrip("\r") != "---" or not opening or not closing:
        raise ValueError("Topic index needs frontmatter")
    required = {"radar_topic", "radar_baseline", "radar_registry"}
    result = {}
    for line in header.splitlines():
        key, _, value = line.partition(":")
        if key in required:
            value = value.strip()
            result[key] = json.loads(value) if value.startswith('"') else value
    if result.keys() != required or not all(isinstance(v, str) and v for v in result.values()):
        raise ValueError("Missing topic, baseline or registry in topic index")
    return result


def build_indexes(registry):
    assets = {a["id"]: a for a in registry["assets"]}
    if len(assets) != len(registry["assets"]):
        raise ValueError("Duplicate asset IDs in the registry")
    by_alias = defaultdict(set)
    by_key = defaultdict(set)
    owners = defaultdict(set)
    by_url = defaultdict(set)
    for asset in assets.values():
        for alias in [asset["id"], *asset.get("aliases", [])]:
            by_alias[normalize(alias)].add(asset["id"])
        for key in asset.get("keys", []):
            by_key[normalize(key)].add(asset["id"])
        for source in asset["sources"]:
            if source not in registry["sources"]:
                raise ValueError(f"Unknown source {source} for {asset['id']}")
            owners[source].add(asset["id"])
    for key, source in registry["sources"].items():
        by_url[canonical_url(source["url"])].add(key)
    return assets, by_alias, by_key, owners, by_url


def decision(candidate, registry, indexes):
    assets, by_alias, by_key, owners, by_url = indexes
    alias = normalize(candidate.get("asset_id", ""))
    key = normalize(candidate.get("identity_key", ""))
    identity = by_alias.get(alias, set()) | by_key.get(key, set())
    url = candidate.get("url", "")
    matches = by_url.get(canonical_url(url), set()) if url else set()
    result = {"label": candidate["label"]}
    if len(identity) > 1 or (alias and not by_alias.get(alias)):
        result.update(action="核对对象身份", possible_assets=sorted(identity))
    elif identity:
        asset = assets[next(iter(identity))]
        known = matches.intersection(asset["sources"])
        result.update(asset_id=asset["id"], origin=asset["origin"])
        if known:
            result["sources"] = sorted(known)
            revision = candidate.get("revision")
            same_revision = not revision or any(
                revision == registry["sources"][s].get("revision") for s in known
            )
            result["action"] = "已登记" if same_revision and not candidate.get("review") else "复核旧资产"
        else:
            result["action"] = "补证待核" if url else "已定位资产"
    elif matches:
        result.update(action="同源待核对象", possible_assets=sorted(set().union(*(owners[s] for s in matches))),
                      sources=sorted(matches))
    else:
        result.update(action="独立对象待核")
    if url and result["action"] != "已登记":
        result["read_next"] = {"url": url, "locator": candidate.get("locator", "待定位")}
    return result


def lookup(root, index, candidates):
    trace = []
    root = Path(root).resolve(strict=True)
    topic_index = local_path(root, index, ".md")
    fields = index_fields(load_text(topic_index, trace))
    register_path = local_path(root, fields["radar_registry"], ".json")
    registry = json.loads(load_text(register_path, trace))
    if (registry["topic"], registry["baseline"]) != (fields["radar_topic"], fields["radar_baseline"]):
        raise ValueError("Topic index and registry differ on the topic or baseline")
    indexes = build_indexes(registry)
    batch = json.loads(load_text(Path(candidates).resolve(strict=True), trace))
    if batch["topic"] != registry["topic"]:
        raise ValueError("Candidate batch belongs to a different topic")
    return {"topic": registry["topic"], "baseline": registry["baseline"],
            "decisions": [decision(item, registry, indexes) for item in batch["candidates"]],
            "files_read": trace}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Allowed project or vault root")
    parser.add_argument("--index", required=True, help="Topic index path relative to the root")
    parser.add_argument("--candidates", required=True, help="Candidate JSON path")
    args = parser.parse_args()
    print(json.dumps(lookup(args.root, args.index, args.candidates), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
