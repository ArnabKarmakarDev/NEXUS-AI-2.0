import unittest,tempfile
from pathlib import Path
from core import Memory,validate,parse
class Tests(unittest.TestCase):
    def test_memory(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.db'; Memory(p).add('user','hello'); self.assertEqual(Memory(p).recent()[0]['content'],'hello'); Memory(p).clear(); self.assertEqual(Memory(p).recent(),[])
    def test_allow(self): self.assertEqual(validate({'tool':'open_app','arg':'notepad'})['arg'],'notepad')
    def test_deny(self):
        for a in [{'tool':'shell','arg':'anything'},{'tool':'open_app','arg':'cmd.exe'},{'tool':'press_key','arg':'win'}]:
            with self.assertRaises(ValueError):validate(a)
    def test_parse(self): self.assertEqual(parse('{"reply":"hi","actions":[]}'),('hi',[]))
    def test_invalid(self):
        with self.assertRaises(ValueError):parse('{"reply":"hi","actions":[{"tool":"shell"}]}')
if __name__=='__main__':unittest.main()
