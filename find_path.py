import cv2
import os

# Get the directory where the cv2 library is installed
cv2_base_dir = os.path.dirname(os.path.abspath(cv2.__file__))

# Construct the path to the 'data' folder where the models are
haar_data_path = os.path.join(cv2_base_dir, 'data')

print("COPY THIS FULL PATH:")
print(haar_data_path)