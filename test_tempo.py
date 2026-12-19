import unittest,tempfile
from engine import *
from timeline import *

class TestTempo(unittest.TestCase):
    def test_compact(self):
        parts=cut_ranges([(0,8)],2,6,False)
        self.assertEqual(duration(parts),4)
        self.assertEqual(locate(parts,2),(6,8))
        self.assertEqual(cut_ranges(parts,1,3,True),[(1,2),(6,7)])
        self.assertEqual(cut_ranges(parts,1,3,False),[(0,1),(7,8)])
    def test_cut_and_speed(self):
        with tempfile.TemporaryDirectory() as temp:
            src=Path(temp)/'source.mp4'
            dest=Path(temp)/'edit.mp4'
            subprocess.run([binary('ffmpeg'),'-v','error','-f','lavfi','-i',
                'color=blue:s=160x90:r=24:d=2[one];color=red:s=160x90:r=24:d=4[two];color=green:s=160x90:r=24:d=2[three];[one][two][three]concat=n=3:v=1:a=0',
                '-f','lavfi','-i','sine=d=8','-c:v','libx264','-c:a','aac',str(src)],check=True)
            export(src,dest,[(0,2),(6,8)],1,3,[.5]*5,720,60,True,True,lambda p:None,threading.Event())
            self.assertAlmostEqual(probe(dest)[0],6,places=2)
            self.assertTrue(probe(dest)[2])
            pixels=subprocess.check_output([binary('ffmpeg'),'-v','error','-i',str(dest),'-an','-vf','scale=1:1','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
            self.assertEqual(len(pixels),360*3)
            self.assertLess(max(pixels[::3]),40)
            self.assertGreater(pixels[2],180)
            self.assertGreater(pixels[-2],80)
if __name__=='__main__': unittest.main()
