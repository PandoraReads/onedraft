#!/usr/bin/env python3
"""从粗剪转写生成按词和句子断开的字幕，和工作台共用断句逻辑。"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"engine"))
from caption_flow import generate


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path else {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--max",type=int,default=14)
    parser.add_argument("--fix",default="{}")
    parser.add_argument("--vocab",type=Path)
    parser.add_argument("--script",type=Path)
    args = parser.parse_args()
    if not 1<=args.max<=200:
        parser.error("请检查字幕宽度")
    fixes = {**read(args.vocab).get("fixes",{}),**json.loads(args.fix)}
    if not all(key.strip() and isinstance(value,str) for key,value in fixes.items()):
        parser.error("请检查纠错词表")
    caps = generate(read(args.transcript),read(args.script).get("lines",[]),args.max,fixes)
    args.out.write_text(json.dumps({"captions":caps},ensure_ascii=False,indent=1),encoding="utf-8")
    for row in caps:
        print(f'{row["start"]:6.2f}–{row["end"]:6.2f}  {row["text"]}')


if __name__=="__main__":
    main()
