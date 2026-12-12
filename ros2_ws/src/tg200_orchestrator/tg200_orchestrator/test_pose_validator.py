
from types import SimpleNamespace

from pose_validator import PoseValidator


def make_detection(object_id, confidence, valid=True, x=0.3):
    pose = SimpleNamespace(
        position=SimpleNamespace(x=x, y=0.2, z=0.5),
        orientation=SimpleNamespace(x=0.0, y=0.0, z=0.0, w=1.0),
    )

    return SimpleNamespace(
        object_id=object_id,
        confidence=confidence,
        valid=valid,
        pose=pose,
    )


validator = PoseValidator(min_confidence=0.70)

# Test 1: Good detection
result, message = validator.validate_detections([
    make_detection("object_001", 0.95)
])
assert result is not None
print("TEST 1 PASSED:", message)

# Test 2: Low confidence
result, message = validator.validate_detections([
    make_detection("object_002", 0.25)
])
assert result is None
print("TEST 2 PASSED:", message)

# Test 3: Invalid detection
result, message = validator.validate_detections([
    make_detection("object_003", 0.95, valid=False)
])
assert result is None
print("TEST 3 PASSED:", message)

# Test 4: Missing detections
result, message = validator.validate_detections([])
assert result is None
print("TEST 4 PASSED:", message)

# Test 5: Multiple detections
result, message = validator.validate_detections([
    make_detection("object_004", 0.80),
    make_detection("object_005", 0.95),
    make_detection("object_006", 0.40),
])
assert result is not None
assert result.object_id == "object_005"
print("TEST 5 PASSED:", message)

# Test 6: Invalid numerical pose
result, message = validator.validate_detections([
    make_detection("object_007", 0.95, x=float("nan"))
])
assert result is None
print("TEST 6 PASSED:", message)

print("\nALL POSE VALIDATOR TESTS PASSED")
