#!/usr/bin/python
# -*- coding: utf-8 -*-
import time
from car_wb import Car

car = Car()


def first():
    car.lane_cross(0.4)
    car.crossing(0.4)
    car.lane_cross(0.4)
    car.crossing(0.4)

    car.lane_cross(0.4)
    car.crossing(0.4)
    car.lane_turn(1.2, 1)

    car.lane_cross(0.4)
    car.crossing(0.4)
    car.lane_turn(1.2, -1)

    car.lane_cross(0.4)
    car.crossing(0.4)
    car.lane_turn(1.2, 1)

    car.lane_cross(0.3, dy_offset=-0.02)
    car.crossing(0.3, 0, -0.4, dis_offset=-0.02)
    car.lane_turn(1.2, 1)
    car.lane_time(0.4, 1)
    car.move(0.5, speed_omage=0.55, time_hold=0.9)
    car.lane_turn(1.2, 1)


def second():
    car.lane_cross(0.4)
    car.crossing(0.4)
    car.lane_turn(1.2, -1)
    car.lane_cross(0.4, dy_offset=0.02)
    car.crossing(0.3, 0, 0.6, dis_offset=-0.02)
    car.lane_turn(1.2, -1)

    car.lane_cross(0.4)
    car.crossing(0.4)
    car.lane_turn(1.2, -1)

    car.lane_cross(0.4)
    car.crossing(0.4)
    car.lane_turn(1.2, -1)

    car.lane_time(0.4, 4.1)
    car.move(0.4, time_hold=1)



def debug():
    car.debug()



if __name__ == '__main__':
    program_list = [debug, first, second]
    car.manage(program_list)
    car.close()