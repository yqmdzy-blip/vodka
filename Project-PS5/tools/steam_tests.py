import sys, unittest
from unittest.mock import patch, MagicMock
sys.path.insert(0,'src')
import steam_session as ss
from runtime import Process
class SteamTests(unittest.TestCase):
 def setUp(self):
  self.t=50;self.live=False;self.match=None
  for m in [patch.object(ss.os,'startfile'),patch.object(ss.time,'monotonic',lambda:self.t),patch.object(ss,'reg_running',lambda _:self.live),patch.object(ss.SteamSession,'find',lambda _:self.match)]:
   m.start();self.addCleanup(m.stop)
  self.p=Process();self.p.start({'id':'steam12345','install':'tools'})
 def tick(self,delta=.4):
  self.t+=delta;return self.p.poll()
 def test_prompt_not_game(self):
  self.p.child.client_foreground=lambda:True
  self.assertEqual(self.tick(13),'client');self.assertFalse(self.p.ready)
  self.assertEqual(self.tick(90),'cancel');self.assertIsNone(self.p.child)
 def test_launchers(self):
  session=self.p.child;session.valid=lambda:True
  self.live=True;self.assertEqual(self.tick(),'')
  self.match=(16,1234);session.known[1234]=MagicMock()
  self.assertEqual(self.tick(),'')
  self.match=None;self.assertEqual(self.tick(),'')
  self.match=(20,2345);session.known[2345]=MagicMock()
  self.assertEqual(self.tick(),'')
  self.assertEqual(self.tick(1.2),'ready')
  self.assertEqual(self.p.hwnd,20)
  self.match=None;self.live=False;session.known.clear()
  self.assertEqual(self.tick(),'');self.assertEqual(self.tick(.6),'exit')
  self.assertFalse(self.p.child)
 def test_unrelated_process(self):
  self.assertFalse(self.p.child.owned(ss.os.getpid()))
 def test_cancel(self):
  self.live=True;self.tick();self.live=False;self.tick()
  self.assertEqual(self.tick(3.5),'cancel')
if __name__=='__main__':unittest.main(verbosity=2)

