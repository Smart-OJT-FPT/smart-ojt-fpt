#!/usr/bin/env python3
"""Đồng bộ tasks.csv lên GitHub Issues + GitHub Project bằng `gh` CLI.

Chạy:  python3 -I sync_github_project.py [--dry-run] [--only T-001,T-002]
Chạy lại an toàn: Issue được nhận diện qua tiêu đề "[T-xxx] ...", không tạo trùng.
"""
import csv, json, subprocess, sys, time, tempfile, os, argparse

ORG, PROJECT_NO, REPO = "Smart-OJT-FPT", 1, "Smart-OJT-FPT/smart-ojt-fpt"
HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "tasks.csv")
STATE = os.path.join(HERE, "sync_state.json")
PRIO = ["P0 Critical", "P1 High", "P2 Medium", "P3 Low"]
MILESTONES = {
    "D1": ("D1 – 02/12 · SRS + Thiết kế + Nền tảng", "2026-12-02T16:59:59Z"),
    "D2": ("D2 – 03/12 · Build + Test + Deploy", "2026-12-03T16:59:59Z"),
    "D3": ("D3 – 04/12 · Present", "2026-12-04T16:59:59Z"),
}
LABEL_COLORS = {"phase": "1d76db", "area": "5319e7", "prio": "d93f0b", "day": "0e8a16"}

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--only", default="")
args = ap.parse_args()
DRY = args.dry_run


def gh(*a, inp=None, check=True):
    for attempt in range(4):
        r = subprocess.run(["gh", *a], capture_output=True, text=True, input=inp)
        if r.returncode == 0 or not check:
            return r.stdout
        if "rate limit" in r.stderr.lower() or "secondary" in r.stderr.lower():
            time.sleep(20 * (attempt + 1))
            continue
        raise SystemExit(f"gh {' '.join(a[:4])} lỗi: {r.stderr.strip()}")
    raise SystemExit("gh bị rate limit liên tục")


def gjson(*a):
    return json.loads(gh(*a))


ALL = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
tasks = list(ALL)
if args.only:
    keep = set(args.only.split(","))
    tasks = [t for t in tasks if t["id"] in keep]
state = json.load(open(STATE)) if os.path.exists(STATE) else {}

# ---- 1. Project + fields
proj = gjson("project", "view", str(PROJECT_NO), "--owner", ORG, "--format", "json")
PID = proj["id"]


def fields():
    return {f["name"]: f for f in gjson("project", "field-list", str(PROJECT_NO), "--owner", ORG, "--format", "json")["fields"]}


F = fields()
want = {
    "Phase": ("SINGLE_SELECT", sorted({t["phase"] for t in ALL})),
    "Area": ("SINGLE_SELECT", sorted({t["area"] for t in ALL})),
    "Day": ("SINGLE_SELECT", ["D1", "D2", "D3"]),
    "Task ID": ("TEXT", None),
    "Depends on": ("TEXT", None),
}
for name, (typ, opts) in want.items():
    if name in F:
        continue
    print(f"[field] tạo {name}")
    if DRY:
        continue
    cmd = ["project", "field-create", str(PROJECT_NO), "--owner", ORG, "--name", name, "--data-type", typ]
    if opts:
        cmd += ["--single-select-options", ",".join(opts)]
    gh(*cmd)
if not DRY:
    F = fields()

# ---- 2. Labels + milestones
labels = {}
for t in tasks:
    labels[f"phase:{t['phase'].split()[0]}"] = "phase"
    labels[f"area:{t['area']}"] = "area"
    labels[f"prio:{t['priority'].split()[0]}"] = "prio"
    labels[f"day:{t['day']}"] = "day"
for name, kind in labels.items():
    print(f"[label] {name}")
    if not DRY:
        gh("label", "create", name, "-R", REPO, "--color", LABEL_COLORS[kind], "--force")

ms_num = {}
if not DRY:
    existing = {m["title"]: m["number"] for m in json.loads(gh("api", f"repos/{REPO}/milestones?state=all&per_page=100"))}
else:
    existing = {}
for d, (title, due) in MILESTONES.items():
    if title in existing:
        ms_num[d] = existing[title]
        continue
    print(f"[milestone] tạo {title}")
    if not DRY:
        out = json.loads(gh("api", f"repos/{REPO}/milestones", "-f", f"title={title}", "-f", f"due_on={due}",
                            "-f", "description=Mốc theo plan/7. Github Project CLI"))
        ms_num[d] = out["number"]


# ---- 3. Issues + project items
def body(t):
    def lst(s, fmt):
        return "\n".join(fmt(i, x.strip()) for i, x in enumerate(filter(None, s.split(" | ")), 1))
    dep = ", ".join(f"`{d}`" for d in t["depends"].split(";") if d) or "Không"
    parts = [
        f"**Task ID:** `{t['id']}` · **Phase:** {t['phase']} · **Area:** {t['area']} · **Ngày:** {t['day']} ({t['target_date']})",
        f"**Ưu tiên:** {t['priority']} · **Size:** {t['size']}",
        f"## Mô tả\n{t['description']}",
        f"## Các bước thực hiện\n{lst(t['steps'], lambda i, x: f'{i}. {x}')}",
        f"## Tiêu chí nghiệm thu (Definition of Done)\n{lst(t['acceptance'], lambda i, x: f'- [ ] {x}')}",
        f"## Phụ thuộc\n{dep} (phải `Done` trước khi bắt đầu)",
    ]
    if t["refs"]:
        parts.append(f"## Tham chiếu nghiệp vụ\n`{t['refs'].replace(';', '`, `')}`")
    if t["deliverable"]:
        parts.append(f"## Sản phẩm đầu ra\n`{t['deliverable']}`")
    if t["skill"]:
        parts.append("## Skill gợi ý (`.agent/skills`)\n" + ", ".join(f"`{s}`" for s in t["skill"].split(";")))
    parts.append("---\nQuy tắc: nhánh `<type>/<issue>-<slug>`, PR ghi `Closes #<issue>`, comment trạng thái theo mẫu "
                 "`Progress/Summary/Evidence/Branch/PR/Next/Blocker`. Xem `plan/7. Github Project CLI/README.md`.")
    return "\n\n".join(parts)


IF_PRIORITY, IF_START, IF_TARGET = "IFSS_kgDOAwX_ng", "IFD_kgDOAwX_nw", "IFD_kgDOAwX_oA"
PRIO_OPT = {"P0": "IFSSO_kgDOBUtVdQ", "P1": "IFSSO_kgDOBUtVdg", "P2": "IFSSO_kgDOBUtVdw", "P3": "IFSSO_kgDOBUtVeA"}  # Urgent/High/Medium/Low
found = {}
if not DRY:
    for i in json.loads(gh("issue", "list", "-R", REPO, "--state", "all", "--limit", "1000", "--json", "number,title,id")):
        if i["title"].startswith("[T-"):
            found[i["title"].split("]")[0][1:]] = i


def opt_id(field, value):
    for o in F[field].get("options", []):
        if o["name"] == value:
            return o["id"]
    raise SystemExit(f"Field {field} thiếu lựa chọn {value}")


def sel(alias, item, field, value):
    return (f'{alias}: updateProjectV2ItemFieldValue(input:{{projectId:"{PID}",itemId:"{item}",fieldId:"{F[field]["id"]}",'
            f'value:{{singleSelectOptionId:"{opt_id(field, value)}"}}}}){{clientMutationId}}')


def txt(alias, item, field, value):
    return (f'{alias}: updateProjectV2ItemFieldValue(input:{{projectId:"{PID}",itemId:"{item}",fieldId:"{F[field]["id"]}",'
            f'value:{{text:{json.dumps(value)}}}}}){{clientMutationId}}')


def date(alias, item, field, value):
    return (f'{alias}: updateProjectV2ItemFieldValue(input:{{projectId:"{PID}",itemId:"{item}",fieldId:"{F[field]["id"]}",'
            f'value:{{date:"{value}"}}}}){{clientMutationId}}')


for t in tasks:
    tid = t["id"]
    title = f"[{tid}] {t['title']}"
    lbls = [f"phase:{t['phase'].split()[0]}", f"area:{t['area']}", f"prio:{t['priority'].split()[0]}", f"day:{t['day']}"]
    if DRY:
        print(f"[issue] {title}  ({t['day']}, {t['priority']}, {t['size']})")
        continue
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(body(t))
        bf = f.name
    st = state.get(tid, {})
    if tid in found:
        num, node = found[tid]["number"], found[tid]["id"]
        gh("issue", "edit", str(num), "-R", REPO, "--title", title, "--body-file", bf,
           "--add-label", ",".join(lbls), "--milestone", MILESTONES[t["day"]][0])
        print(f"[update] #{num} {title}")
    else:
        url = gh("issue", "create", "-R", REPO, "--title", title, "--body-file", bf, "--label", ",".join(lbls),
                 "--milestone", MILESTONES[t["day"]][0]).strip()
        num = int(url.rsplit("/", 1)[1])
        node = json.loads(gh("issue", "view", str(num), "-R", REPO, "--json", "id"))["id"]
        print(f"[create] #{num} {title}")
        time.sleep(0.6)
    os.unlink(bf)
    if "item" not in st:
        item = json.loads(gh("project", "item-add", str(PROJECT_NO), "--owner", ORG,
                             "--url", f"https://github.com/{REPO}/issues/{num}", "--format", "json"))["id"]
    else:
        item = st["item"]
    state[tid] = {"issue": num, "item": item}
    m = [
        sel("a", item, "Status", "Todo"), sel("b", item, "Size", t["size"]),
        sel("d", item, "Phase", t["phase"]), sel("e", item, "Area", t["area"]), sel("f", item, "Day", t["day"]),
        txt("g", item, "Task ID", tid), txt("h", item, "Depends on", t["depends"].replace(";", ", ")),
    ]
    gh("api", "graphql", "-f", "query=mutation{" + " ".join(m) + "}")
    # Priority, Start date, Target date là "issue field" của org: cập nhật bằng updateIssueFieldValue
    def ifv(alias, field, val):
        return (f'{alias}: updateIssueFieldValue(input:{{issueId:"{node}",issueField:{{fieldId:"{field}",{val}}}}})'
                f'{{clientMutationId}}')
    im = [ifv("p", IF_PRIORITY, f'singleSelectOptionId:"{PRIO_OPT[t["priority"].split()[0]]}"'),
          ifv("s", IF_START, f'dateValue:"{t["start_date"]}"'), ifv("e", IF_TARGET, f'dateValue:"{t["target_date"]}"')]
    gh("api", "graphql", "-f", "query=mutation{" + " ".join(im) + "}")
    json.dump(state, open(STATE, "w"), indent=1, ensure_ascii=False)

print(f"Xong {len(tasks)} task{' (dry-run)' if DRY else ''}.")
