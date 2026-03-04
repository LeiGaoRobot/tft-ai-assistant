import sys
import os
sys.path.insert(0, os.path.abspath("backend"))

from tests.test_tracker import test_tracker_initial_update, test_tracker_ignore_hp_increase, test_tracker_board_occlusion

def run_all():
    print("Running tracker tests...")
    test_tracker_initial_update()
    test_tracker_ignore_hp_increase()
    test_tracker_board_occlusion()
    print("All tests passed successfully!")

if __name__ == "__main__":
    run_all()
