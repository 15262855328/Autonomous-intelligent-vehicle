import cv2
import numpy as np
from car_wb import Car

car = Car()

car.arm.set_xyz(0, -0.14, 0.04, 0.3)
car.arm.set_xyz(0, -0.15, 0.0, 0.3)
car.select_color()

# 显示结果
# cv2.imshow('Image', image)
# cv2.imshow('Red Mask', mask_red)
# cv2.imshow('Yellow Mask', mask_yellow)
# cv2.waitKey(0)
# cv2.destroyAllWindows()


