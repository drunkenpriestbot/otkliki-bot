"""
Для облачного Джарвиса Стаса (29.11.2026): ВСЕ свежие сообщения из каналов — до
classify.py — копятся в all_recent.json (последние 400). Стас прогоняет их через
своё личное сито у себя в облаке.

В работу бота НЕ вмешивается: только читает tg_candidates.json и пишет отдельный
файл. В workflow вызывается с `|| true` — если упадёт, пайплайн идёт дальше как раньше.
"""
import json
import sys
from pathlib import Path

OUT = Path(__file__).parent / "all_recent.json"
KEEP = 400
MIN_LEN = 40  # короче — реплики из чатов, не вакансии
# 30.11: в чатах монтажёров (extra) вакансии бывают в одну строку: «Ищу монтажера рилсов, отпишитесь в лс».
# Там отсекаем ответы в ветках («я!», «+», советы) — по выгрузке за 2 недели вакансий среди них нет.
MIN_LEN_EXTRA = 10


def keep(c: dict) -> bool:
    if c.get("extra"):
        return not c.get("reply") and len(c.get("description", "")) >= MIN_LEN_EXTRA
    return len(c.get("description", "")) >= MIN_LEN


def main(*paths: str) -> None:
    new = []
    for path in paths:
        try:
            new += json.loads(Path(path).read_text(encoding="utf-8"))
        except Exception as e:
            print(f"dump_all: нечего читать в {path} ({e})", file=sys.stderr)
    if not new:
        return
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
    have = {x["id"] for x in old}
    add = [{"id": c["id"], "description": c.get("description", ""), "url": c.get("url", "")}
           for c in new
           if c.get("id") and c["id"] not in have and keep(c)]
    OUT.write_text(json.dumps((old + add)[-KEEP:], ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"dump_all: +{len(add)}", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:])
