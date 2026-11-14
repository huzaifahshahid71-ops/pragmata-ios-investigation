import unittest
from flight_marks import completion_set
class Marks(unittest.TestCase):
    def test_draw_gaps(self):
        m=[(0,0)]*16;m[3]=(3,0);m[11]=(11,3)
        self.assertEqual(completion_set(m,1),{3})
    def test_zero_dispatch_is_completed_by_next_dispatch(self):
        m=[(0,0)]*16;m[5]=(21,18)
        self.assertEqual(completion_set(m,1),{18})
    def test_stale_wrong_slot_is_not_evidence(self):
        m=[(0,0)]*16;m[4]=(21,18)
        self.assertEqual(completion_set(m,1),set())
    def test_explicit_end_is_in_same_slot(self):
        m=[(0,0)]*16;m[3]=(19,19);m[7]=(23,19)
        self.assertEqual(completion_set(m,2),{19})
    def test_invalid_ring(self):
        with self.assertRaises(ValueError):completion_set([(1,0)]*3,1)
if __name__=='__main__':unittest.main()
