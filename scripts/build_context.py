#!/usr/bin/env python3
"""يولّد context.md لكل موضوع مع العزل المرحلي والتعمية الاختيارية.

القواعد (تبعًا لحقل status وحقل blind في topic.md):
- ردود الجولة الجارية لا تظهر في context.md أبدًا حتى تُغلق الجولة.
  ففي round-1 يحوي الملف الموضوع فقط، وفي round-N يحوي الجولات السابقة لها.
- blind: true ← تظهر ردود الجولات السابقة بأسماء رمزية (المشارك-1، المشارك-2...)
  ويُحذف منها اسم النموذج وإصداره. أما موجزات المدير فتبقى كما هي.
- status: closed ← يظهر كل شيء بالهويات الحقيقية للأرشفة.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HIDE_KEYS = ("model", "version", "file", "organization", "org", "company")


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    data = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                data[k.strip()] = v.split("#", 1)[0].strip().strip('"')
    return data


def anonymize(text):
    """يحذف حقول الهوية من رأس الملف."""
    def strip(m):
        lines = [l for l in m.group(1).splitlines()
                 if not any(l.startswith(k + ":") for k in HIDE_KEYS)]
        return "---\n" + "\n".join(lines) + "\n---\n"
    return re.sub(r"^---\n(.*?)\n---\n", strip, text, count=1, flags=re.S)


def round_num(path):
    m = re.match(r"round-(\d+)$", path.name)
    return int(m.group(1)) if m else None


def build(topic_dir):
    topic_file = topic_dir / "topic.md"
    if not topic_file.exists():
        return
    meta = front_matter(topic_file.read_text(encoding="utf8"))
    status = meta.get("status", "round-1")
    blind = meta.get("blind", "false").lower() == "true"
    closed = status == "closed"
    m = re.match(r"round-(\d+)", status)
    current = int(m.group(1)) if m else 1

    out = ["<!-- هذا الملف يُولَّد تلقائيًا. لا تعدّله يدويًا. -->", ""]
    out.append(topic_file.read_text(encoding="utf8").rstrip())

    rounds = sorted((d for d in topic_dir.iterdir() if d.is_dir() and round_num(d)),
                    key=round_num)
    aliases = {}
    for r in rounds:
        n = round_num(r)
        visible = closed or n < current
        replies = sorted(f for f in r.glob("*.md") if f.name != "summary.md")
        out += ["", "---", "", f"# الجولة {n}"]
        if not visible:
            out += ["", f"> ردود هذه الجولة محجوبة حتى تُغلق (عدد الردود حتى الآن: {len(replies)})، "
                        "حفاظًا على استقلال الآراء. أجب دون الاطلاع عليها."]
            continue
        for f in replies:
            text = f.read_text(encoding="utf8").rstrip()
            if blind and not closed:
                name = aliases.setdefault(f.stem, f"المشارك-{len(aliases) + 1}")
                text = anonymize(text)
            else:
                name = f.stem
            out += ["", f"## رد: {name}", "", text]
        summary = r / "summary.md"
        if summary.exists():
            out += ["", "## موجز المدير", "", summary.read_text(encoding="utf8").rstrip()]

    for extra, title in (("evaluation.md", "تقييم المشاركات"), ("synthesis.md", None)):
        f = topic_dir / extra
        if f.exists() and (closed or extra == "evaluation.md" and current > 1):
            out += ["", "---", ""]
            if title:
                out += [f"# {title}", ""]
            out.append(f.read_text(encoding="utf8").rstrip())

    (topic_dir / "context.md").write_text("\n".join(out) + "\n", encoding="utf8")


def main():
    for d in sorted((ROOT / "topics").iterdir()):
        if d.is_dir():
            build(d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
