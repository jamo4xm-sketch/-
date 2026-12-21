"""Flatten a PrusaSlicer vendor bundle (profiles/PrusaResearch.ini) into one config.ini for the CLI."""
import configparser, re, sys

def load_bundle(path):
    sec, cur = {}, None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = re.match(r"^\[(\w+):(.+)\]\s*$", line)
        if m:
            cur = (m.group(1), m.group(2)); sec[cur] = {}
            continue
        if cur and " = " in line and not line.startswith("#"):
            k, v = line.split(" = ", 1); sec[cur][k.strip()] = v
        elif cur and line.endswith(" =") :
            sec[cur][line[:-2].strip()] = ""
    return sec

def resolve(sec, kind, name, seen=()):
    d = sec[(kind, name)]
    out = {}
    for parent in [p.strip() for p in d.get("inherits", "").split(";") if p.strip()]:
        out.update(resolve(sec, kind, parent, seen + (name,)))
    out.update({k: v for k, v in d.items() if k != "inherits"})
    return out

def config(bundle, printer, print_, filament, overrides=None):
    sec = load_bundle(bundle)
    cfg = {}
    for kind, name in (("printer", printer), ("print", print_), ("filament", filament)):
        r = resolve(sec, kind, name)
        for k in ("compatible_printers", "compatible_printers_condition", "compatible_prints", "compatible_prints_condition",
                  "renamed_from", "alias", "printer_model", "printer_variant", "default_print_profile", "default_filament_profile"):
            if k in r and kind != "printer":
                r.pop(k, None)
        cfg.update(r)
    cfg.update(overrides or {})
    return cfg

def write(cfg, path):
    with open(path, "w") as f:
        for k, v in cfg.items():
            f.write(f"{k} = {v}\n")
