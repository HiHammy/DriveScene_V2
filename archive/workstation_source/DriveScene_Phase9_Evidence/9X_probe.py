import sys,importlib.util
print(sys.executable)
for x in ['torch','cv2','ultralytics','pyquaternion','numpy','scipy']:
 print(x, bool(importlib.util.find_spec(x)))
