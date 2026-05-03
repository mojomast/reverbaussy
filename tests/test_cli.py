import json
from pathlib import Path
from reverba.cli import main

def test_cli_sample(capsys):
    assert main(['--sample']) == 0
    data=json.loads(capsys.readouterr().out); assert len(data)==3

def test_cli_json_file(tmp_path, capsys):
    p=tmp_path/'room.json'; p.write_text(json.dumps({'name':'File room','length_m':4,'width_m':4,'height_m':3,'surfaces':[], 'symptoms':[]}))
    assert main(['--json-file', str(p)]) == 0
    data=json.loads(capsys.readouterr().out); assert data['room']=='File room'

def test_cli_help(capsys):
    assert main([]) == 0
    assert 'Reverba' in capsys.readouterr().out or 'reverba' in capsys.readouterr().out.lower()
