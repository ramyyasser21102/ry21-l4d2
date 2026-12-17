import glob, re, sys
from pathlib import Path

root, game = Path(sys.argv[1]), Path(sys.argv[2])
errors, binds, aliases, names = [], {}, {}, set()
CUSTOM_FILE = "ry21/custom.cfg"

def tokens(line):
    line = re.sub(r"""^((?:[^"]|"[^"]*")*?)//.*$""", r"\1", line)
    return [q if q else w for q, w in re.findall(r'"([^"]*)"|([^\s"]+)', line)]

def commands(text):
    return [c.split() for c in text.split(";") if c.strip()]

def load(rel):
    path = root / rel
    if not path.is_file():
        errors.append(f"missing file {rel}")
        return
    for number, line in enumerate(path.read_text(encoding="ascii").splitlines(), 1):
        if not tokens(line):
            continue
        if re.sub(r"""^((?:[^"]|"[^"]*")*?)//.*$""", r"\1", line).count('"') % 2:
            errors.append(f"{rel}:{number} unbalanced quotes")
        t = tokens(line)
        if t[0] == "exec":
            load(t[1])
        elif t[0] == "bind":
            key = t[1].lower()
            if len(t) != 3:
                errors.append(f"{rel}:{number} malformed bind")
            if key in binds and rel != CUSTOM_FILE:
                errors.append(f"{rel}:{number} key bound twice: {key}")
            binds[key] = t[2]
        elif t[0] == "alias":
            if t[1] in aliases and rel != CUSTOM_FILE:
                errors.append(f"{rel}:{number} alias defined twice: {t[1]}")
            aliases[t[1]] = t[2] if len(t) > 2 else ""
        else:
            names.add(t[0])

load("autoexec.cfg")

wanted = [x for x in re.findall(r'^"([^"]+)"', (Path(sys.argv[3]).parent / "kb_act.lst").read_text(), re.M) if x != "blank"]
bodies = list(binds.values()) + list(aliases.values())
bodies += [" ".join(c[2:]) for b in list(bodies) for c in commands(b) if c[0] == "alias" and len(c) > 3]
menus = set(re.findall(r'\n\t"(\w+),Survivor,Alive"', Path(sys.argv[3]).read_text(encoding="latin1")))
for b in bodies:
    for c in commands(b):
        if c[0] == "+mouse_menu" and c[1] not in menus:
            errors.append(f"menu does not exist: {c[1]}")
for action in wanted:
    if not any(action == b or [action] in commands(b) or action.split() in commands(b) for b in bodies):
        errors.append(f"action not bound: {action}")

runtime = {c[1] for b in bodies for c in commands(b) if c[0] == "alias"}
for body in bodies:
    for c in commands(body):
        if c[0] == "alias":
            if len(c) > 2 and c[2] not in aliases and c[2] not in runtime and not c[2].startswith(("+", "-")):
                errors.append(f"undefined alias target: {c[2]}")
        else:
            names.add(c[0])

dlls = b"\0".join(Path(p).read_bytes() for pattern in ("bin/*.dll", "left4dead2*/bin/*.dll") for p in glob.glob(str(game / pattern)))
live = {l.split()[0] for l in (game / "left4dead2/cfg/config.cfg").read_text().splitlines() if l.split()}
server_side = re.compile(r"sm_\w+$")
vocalizer = re.compile(r"[+-]ch[1-9]$")
for n in sorted(names):
    known = n in aliases or n in runtime or n in live or server_side.match(n) or vocalizer.match(n) or n in ("askconnect_accept",)
    variants = {n, "+" + n[1:]} if n[0] in "+-" else {n}
    if not known and not any(b"\0" + v.encode() + b"\0" in dlls for v in variants):
        errors.append(f"unknown command: {n}")

print(f"{len(wanted)} actions, {len(binds)} binds, {len(aliases)} aliases, {len(names)} commands")
print("\n".join(errors) or "OK")
sys.exit(bool(errors))
