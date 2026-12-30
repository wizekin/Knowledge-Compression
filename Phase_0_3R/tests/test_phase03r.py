import inspect
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from Phase_0_3Q.phase03q_analyse_pixels import make_p4
from Phase_0_3R.phase03r_detect_lines import detect_lines, foreground_points

def raster(width,height,coordinates):
    pixels=bytearray(width*height)
    for x,y in coordinates:
        pixels[y*width+x]=1
    return make_p4(width,height,pixels)

class Phase03RTests(unittest.TestCase):
    def test_horizontal_line_detected(self):
        pbm=raster(64,64,[(x,30) for x in range(8,56)])
        result=detect_lines(pbm,min_votes=20,max_peaks=20,min_length=30)
        self.assertGreater(result["detected_line_count"],0)
        self.assertTrue(any(x["line_orientation_degrees"] in (0,179)
                            for x in result["line_segments"]))

    def test_vertical_line_detected(self):
        pbm=raster(64,64,[(30,y) for y in range(8,56)])
        result=detect_lines(pbm,min_votes=20,max_peaks=20,min_length=30)
        self.assertTrue(any(x["line_orientation_degrees"]==90
                            for x in result["line_segments"]))

    def test_diagonal_line_detected(self):
        pbm=raster(64,64,[(x,x) for x in range(8,56)])
        result=detect_lines(pbm,min_votes=20,max_peaks=20,min_length=30)
        angles=[x["line_orientation_degrees"] for x in result["line_segments"]]
        self.assertTrue(any(abs(a-45)<=1 for a in angles),angles)

    def test_segment_reports_support_and_endpoints(self):
        pbm=raster(64,64,[(x,24) for x in range(10,50)])
        result=detect_lines(pbm,min_votes=20,max_peaks=10,min_length=20)
        segment=result["line_segments"][0]["segments"][0]
        self.assertGreaterEqual(segment["supporting_foreground_pixels"],35)
        self.assertEqual(len(segment["start_xy"]),2)
        self.assertEqual(len(segment["end_xy"]),2)

    def test_gap_splits_segments(self):
        points=[(x,20) for x in range(5,25)]+[(x,20) for x in range(35,55)]
        pbm=raster(64,48,points)
        result=detect_lines(pbm,min_votes=15,max_peaks=10,max_gap=3,min_length=10)
        horizontal=[x for x in result["line_segments"] if x["line_orientation_degrees"]==0]
        self.assertTrue(horizontal)
        self.assertGreaterEqual(len(horizontal[0]["segments"]),2)

    def test_empty_raster_returns_no_lines(self):
        result=detect_lines(make_p4(20,20,bytearray(400)))
        self.assertEqual(result["foreground_pixels"],0)
        self.assertEqual(result["detected_line_count"],0)

    def test_malformed_pbm_rejected(self):
        with self.assertRaises(ValueError):
            detect_lines(b"P4\nbad\n")

    def test_invalid_detector_parameters_rejected(self):
        pbm=raster(32,32,[(x,10) for x in range(2,30)])
        with self.assertRaisesRegex(ValueError,"max_peaks"):
            detect_lines(pbm,max_peaks=0)
        with self.assertRaisesRegex(ValueError,"min_votes"):
            detect_lines(pbm,min_votes=0)

    def test_pixel_detector_does_not_accept_sidecar(self):
        self.assertEqual(len(inspect.signature(detect_lines).parameters),5)


    def test_peak_cap_is_reported(self):
        points=[(x,12) for x in range(4,44)]+[(12,y) for y in range(4,44)]
        pbm=raster(48,48,points)
        result=detect_lines(pbm,min_votes=15,max_peaks=1,min_length=10)
        self.assertEqual(result["hough_peak_count"],1)
        self.assertTrue(result["peak_limit_reached"])

    def test_repeat_execution_is_deterministic(self):
        pbm=raster(48,48,[(x,12) for x in range(4,44)])
        first=detect_lines(pbm,min_votes=15,max_peaks=10)
        second=detect_lines(pbm,min_votes=15,max_peaks=10)
        self.assertEqual(first,second)

if __name__=="__main__":
    unittest.main()
