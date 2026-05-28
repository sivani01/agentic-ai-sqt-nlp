# src/agent/entity_extractor.py
from pathlib import Path
import json
from rapidfuzz import process, fuzz
from typing import Dict, List
from src.agent.schema import introspect_schema, get_db_conn

CACHE = Path(".cache") / "entities.json"
# thresholds
FUZZY_THRESHOLD = 70  # tuneable: 70 is reasonably permissive

def build_canonical_entities(refresh: bool = False) -> Dict[str, List[str]]:
    """
    Inspect DB and return canonical lists:
      - client_names
      - city_names (extracted as last part after comma in address_line)
      - address_fragments (the part before the last comma)
      - full_address_lines (exact)
    Caches to .cache/entities.json
    """
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    if CACHE.exists() and not refresh:
        try:
            return json.loads(CACHE.read_text())
        except Exception:
            pass

    schema = introspect_schema(refresh=False)
    # We'll extract actual data from the address table for canonical lists
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("SELECT client_name, address_line FROM address;")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    client_names = set()
    city_names = set()
    address_fragments = set()
    full_addresses = set()

    for client_name, address_line in rows:
        if client_name:
            client_names.add(str(client_name).strip())
        if address_line:
            full = str(address_line).strip()
            full_addresses.add(full)
            parts = [p.strip() for p in full.split(",")]
            if len(parts) >= 1:
                # everything before final comma is fragment (street + locality)
                frag = ", ".join(parts[:-1]).strip() if len(parts) > 1 else parts[0]
                address_fragments.add(frag)
            if len(parts) >= 1:
                # last part try treat as city
                city = parts[-1].strip()
                if city:
                    city_names.add(city)

    # Lower/Normalize canonical lists for comparison but keep original forms too
    def unique_sorted(s):
        return sorted(list(s))

    entities = {
        "client_names": unique_sorted(client_names),
        "city_names": unique_sorted(city_names),
        "address_fragments": unique_sorted(address_fragments),
        "full_addresses": unique_sorted(full_addresses)
    }
    CACHE.write_text(json.dumps(entities, ensure_ascii=False))
    return entities


def fuzzy_match_candidate(value: str, candidates: List[str], limit: int = 1, score_cutoff: int = FUZZY_THRESHOLD):
    """
    Use RapidFuzz.process.extract to find the best match and score.
    Returns (best_match, score) or (None, 0).
    """
    if not value or not candidates:
        return None, 0
    res = process.extract(value, candidates, scorer=fuzz.WRatio, limit=limit)
    if not res:
        return None, 0
    candidate, score, _ = res[0]
    if score >= score_cutoff:
        return candidate, int(score)
    return None, int(score)


def normalize_param_value(value: str, entities: Dict[str, List[str]]):
    """
    Given a param value (free text), try to find a canonical mapping.
    Returns (normalized_value, mapping_info) where mapping_info contains what matched.
    """
    mapping = {"original": value, "normalized": value, "matches": {}}
    v = (value or "").strip()
    if not v:
        return v, mapping

    # 1) try exact case-insensitive matches first
    for kind in ("client_names", "city_names", "address_fragments", "full_addresses"):
        for cand in entities.get(kind, []):
            if cand.lower() == v.lower():
                mapping["normalized"] = cand
                mapping["matches"][kind] = {"candidate": cand, "score": 100}
                return cand, mapping

    # 2) fuzzy match across entity lists (aggressive). Keep best among kinds
    best_overall = {"kind": None, "candidate": None, "score": 0}
    for kind in ("client_names", "city_names", "address_fragments", "full_addresses"):
        cand, score = fuzzy_match_candidate(v, entities.get(kind, []), limit=1)
        if cand and score > best_overall["score"]:
            best_overall.update({"kind": kind, "candidate": cand, "score": score})
    if best_overall["candidate"]:
        mapping["normalized"] = best_overall["candidate"]
        mapping["matches"][best_overall["kind"]] = {"candidate": best_overall["candidate"], "score": best_overall["score"]}
        return best_overall["candidate"], mapping

    # 3) no match -> return original
    return v, mapping


def normalize_params_dict(params: dict, entities: Dict[str, List[str]]):
    """
    Normalize each param value in params (in-place non-destructive).
    Returns (normalized_params, mappings)
    mappings is a dict param_name -> mapping_info
    """
    normalized = {}
    mappings = {}
    for k, v in (params or {}).items():
        if v is None:
            normalized[k] = v
            mappings[k] = {"original": v, "normalized": v, "matches": {}}
            continue
        # handle patterns like "%Delhi%" -> strip percent for normalization, we'll reapply later
        stripped = str(v)
        wrapped_prefix = False
        wrapped_suffix = False
        if stripped.startswith("%") and stripped.endswith("%"):
            wrapped_prefix = wrapped_suffix = True
            core = stripped.strip("%")
        else:
            core = stripped
        core = core.strip().strip("'").strip()
        norm_value, mapping = normalize_param_value(core, entities)
        # reapply original wildcard pattern
        if wrapped_prefix or wrapped_suffix:
            # if normalized is non-null and not 'NULL'
            if norm_value is None or norm_value == "NULL":
                normalized_val = f"%{core}%"
            else:
                normalized_val = f"%{norm_value}%"
        else:
            normalized_val = norm_value
        normalized[k] = normalized_val
        mappings[k] = mapping
    return normalized, mappings
