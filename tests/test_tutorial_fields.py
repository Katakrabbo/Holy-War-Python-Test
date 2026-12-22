"""Exercise the actual scenarios and victory predicates shipped with the web client."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from holywar.web import WebGameSession


def run_js(body, data=None):
    if not shutil.which("node"):
        pytest.skip("Node is required for the tutorial objectives")
    source = "const fieldLessons = require('node:vm').runInNewContext(require('node:fs').readFileSync('web_concept/workshops.js','utf8')+'\\nfieldLessons');"
    return json.loads(subprocess.check_output(
        ["node", "-e", source+"\n"+body], input=json.dumps(data).encode()
    ))


moves = {
    0:"a1 p direct",3:"a1",4:"a1 a2",5:"a2 d2",6:"hit",7:"r1 b",8:"p",
    9:"a1 p",10:"hit",11:"p A1",12:"p",13:"p",14:"r1",15:"A1",16:"p",
    17:"R1",18:"p p p B",19:"p",20:"p",21:"p",22:"p",23:"p",24:"p",25:"a1",26:"B",
    27:"hit",28:"direct",29:"hit hit2 direct3"
}


def test_all_field_lessons():
    lessons = run_js("console.log(JSON.stringify(fieldLessons()))")
    assert set(moves) == {i for i, lesson in enumerate(lessons) if lesson}
    states = {}
    for i, seq in moves.items():
        s = WebGameSession(Path("holywar/data/cards.json"), autoload=False)
        r = s.start_test_game(dict(mode="ai", initial_draw=False, players=lessons[i]["players"]))
        initial = r["game"]
        for step in seq.split():
            player = r["game"]["players"][0]
            if step.startswith(("hit", "direct")):
                action = dict(type="attack", source="a"+(step[-1] if step[-1].isdigit() else "1"),
                              target="a1" if step.startswith("hit") else None)
            else:
                active = step.isupper()
                action = (dict(type="activate", source=step.lower()) if active else
                          dict(type="play", uid=player["hand"][0]["uid"]))
                opts = (s.activation_options if active else s.play_options)(action)
                choices = []
                for st in opts.get("steps", []):
                    ids = [o["value"] for o in st["candidates"]]
                    if i == 8:
                        ids = [player["defense"][0]["uid"]]
                    choices.append(str(st["action_index"])+"="+",".join(ids[:st["maximum"]]))
                target = choices[0].split("=")[1] if len(choices)==1 else "seq:"+";;".join(choices) if choices else ""
                if not active and step != "p":
                    target = step+("|effect:"+target if target else "")
                action.update(target=target)
            r = s.action(action)
            for _ in range(10):
                assert r["ok"], (i, action, r["message"])
                d = r["game"]["decision"]
                if not d:
                    break
                ids = [o["value"] for o in d["options"]]
                if i == 20:
                    ids = [player["hand"][1]["uid"]]
                answer = ids[:max(1,d["minimum"])] if d["maximum"]>1 else ids[0]
                r = s.resolve_decision({"id":d["id"], "answer":answer})
            assert not r["game"]["decision"]
        states[i] = [initial, r["game"]]
    failed = run_js("""
        const states=JSON.parse(require('fs').readFileSync(0,'utf8'));
        const lessons=fieldLessons();
        console.log(JSON.stringify(Object.keys(states).filter(i=>{
          const [before,after]=states[i];
          return lessons[i].goal(...before.players,before) || !lessons[i].goal(...after.players,after);
        })));
    """, states)
    assert not failed
