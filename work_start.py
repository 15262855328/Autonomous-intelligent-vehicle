#!/usr/bin/python
# -*- coding: utf-8 -*-
import time
from car_wb import Car, logger

import cv2
import numpy as np

car = Car()


def first():
    # 前进到左侧检测到东西
    car.lane_advance(0.25, value_h=0.9, times=1)
    # car.lane_time(0.2, 0.1)
    car.move([0, 0.2, 0], time_hold=0.3)
    car.move([0, 0.15, 0], time_hold=0.35)
    
    car.delay(0.15)
    car.move([0, -0.1, 0], time_hold =0.45)
    car.delay(1)
    car.move([0, -0.2, 0], time_hold =0.4)
    car.lane_time(0.2, 1)
    # return
    # 前进到左侧检测到食物

    # 夹黄色
    car.lane_advance(0.2, value_h=1.1)
    car.arm.release()
    car.arm.set_xyz(0, -0.14, 0.04, 0.3)
    car.arm.set_xyz(0, -0.15, 0, 0.3)
    for j in range(3):
        i = car.select_color()
        if i == 2:  # 黄色
            car.move([0, -0.2, 0], time_hold=0.4)
            car.delay(0.5)
            car.arm.catch_box(0, -0.178, -0.05)
            car.move([0, 0.2, 0], time_hold=0.4)
            car.arm.do_motion_file("left_down2.json")
            break
        else:
            car.lane_advance(0.2, value_h=1.1)
            
            car.delay(0.3)
            continue

    # 夹红色
    car.lane_cross(0.3)
    car.lane_advance(-0.3, value_h=1.1)
    car.lane_advance(-0.3, value_h=1.1)
    car.lane_time(-0.2, 0.7)
    car.lane_advance(0.2, value_h=1.1)
    
    car.arm.release()
    car.arm.set_xyz(0, -0.14, 0.04, 0.3)
    car.arm.set_xyz(0, -0.15, 0, 0.3)
    for j in range(2):
        i = car.select_color()
        if i == 1:  # 红色
            car.move([0, -0.2, 0], time_hold=0.4)
            car.delay(0.5)
            car.arm.catch_box(0, -0.178, -0.05)
            car.move([0, 0.2, 0], time_hold=0.4)
            car.arm.do_motion_file("right_down2.json")
            break
        else:
            car.lane_advance(0.2, value_h=1.1)
            
            car.delay(0.3)
            continue

    # 夹蓝色
    car.lane_time(0.3, 3)
    car.lane_advance(-0.3, value_h=1.1)
    car.lane_time(-0.2, 1)
    car.lane_advance(0.2, value_h=1.1)
    
    car.move([0, -0.2, 0], time_hold=0.4)
    car.delay(0.5)
    car.arm.release()
    car.arm.set_xyz(0, -0.14, 0.04, 0.3)
    car.arm.set_xyz(0, -0.15, 0, 0.3)
    car.arm.catch_box(0, -0.15, -0.05)
    car.move([0, 0.2, 0], time_hold=0.4)
    car.delay(0.5)


    #货架1放第一个食物
    car.lane_cross(0.3)
    car.crossing(0.3)

    car.lane_advance(0.25, value_h=0.9)
    car.delay(0.5)

    # car.arm.do_motion_file("get_right.json")
    # car.arm.set_xyz(0, -0.13, 0.04, 0.3)

    car.arm.set_xyz(-0.03, -0.18, 0.04, 0.3)
    car.arm.set_xyz(-0.05, -0.18, 0.0, 0.3)
    car.delay(0.2)
    car.arm.release()
    car.arm.arm_init()

    # # 放下一个球
    # car.arm.set_dis_xy(0.1, 0.06, 40)
    # car.delay(0.5)
    # car.arm.do_motion_file("get_ball1.json")
    # car.arm.set_xyz(0.02, -0.13, 0.03, 0.3)
    # car.arm.set_xyz(0.02, -0.18, 0.03, 0.3)
    # car.arm.set_xyz(0, -0.18, -0.02, 0.2)
    # car.delay(0.2)
    # car.arm.set_grab(-5, 40)
    # car.delay(0.3)
    # car.arm.set_dis_xy_offset(-0.02, 0, 0.4)
    # car.delay(0.4)
    # car.arm.arm_init()

def second():
    # car.lane_turn(1.2, -1)
    # car.lane_cross(0.3)
    # car.crossing(0.3, dis_offset=0.03)
    # car.run2(-0.2, 0.2)
    # car.delay(1.2)
    # car.delay(0.2)
    # car.lane_cross(0.3)
    car.run2(0.3, -0.3)
    car.delay(1.8)

    car.lane_advance(speed=0.3, value_h=0.9)
    car.arm.do_motion_file("save_peo2.json")
    car.arm.arm_init()

    car.lane_cross(0.3)
    car.crossing(0.3)
    car.run2(0.3, -0.3)
    car.delay(0.9)
    car.lane_advance(0.25, value_h=0.9)
    car.delay(0.5)

    car.arm.do_motion_file("get_right.json")
    car.arm.set_xyz(0, -0.13, 0.04, 0.3) 

    car.arm.set_xyz(-0.03, -0.18, 0.04, 0.3)
    car.arm.set_xyz(-0.05, -0.18, 0.0, 0.3)
    car.delay(0.2)
    car.arm.release()

    # 放下一个球
    car.arm.set_dis_xy(0.1, 0.06, 40)
    car.delay(0.5)
    car.arm.do_motion_file("get_ball1.json")
    car.arm.set_xyz(0.02, -0.13, 0.03, 0.3)
    car.arm.set_xyz(0.02, -0.18, 0.03, 0.3)
    car.arm.set_xyz(0, -0.18, -0.02, 0.2)
    car.delay(0.2)
    car.arm.set_grab(-5, 40)
    car.delay(0.3)
    car.arm.set_dis_xy_offset(-0.02, 0, 0.4)
    car.delay(0.4)
    car.arm.arm_init()

    car.run2(0.3, -0.3)
    car.delay(1.8)

    car.lane_cross(0.3)
    car.crossing(0.3)
    car.run2(-0.3, 0.3)
    car.delay(0.9)

    car.lane_cross(0.3)
    car.crossing(0.3)



    # car.lane_advance(speed=0.3, value_h=0.9)
    # # car.move([0, 0.2, 0], time_hold=0.1)
    # car.arm.do_motion_file("save_peo2.json")
    # car.lane_cross(0.3)
    # car.run2(-0.3, 0.3)
    # car.delay(1.8)

    # # car.move([0, -0.2, 0], time_hold=0.25)
    # car.lane_cross(0.3)
    # car.arm.set_rotate_angle(50, 1)  # 方向转过去，准备后续任务

    # car.delay(0.5)
    # car.crossing(0.3)

    # car.lane_advance(0.3, value_h=0.9)  # 感应到左侧的建筑
    # car.move([0, -0.2, 0], time_hold=0.2)
    # car.delay(0.5)
    # car.arm.set_xyz(-0.04, -0.12, 0.0, 1)
    # car.arm.set_xyz(-0.03, -0.1, -0.05, 1)
    # car.arm.release()
    # car.delay(0.5)
    # car.arm.set_dis_xy(0.10, 0.1, 40)
    # car.move([0, 0.2, 0], time_hold=0.2)


    # car.lane_advance(0.3, value_h=0.9)  # 感应到左侧的建筑
    # car.lane_time(0.3, 0.3)
    # car.delay(0.5)
    # car.move([0, -0.2, 0], time_hold=0.2)
    # car.delay(0.5)
    # car.arm.set_dis_xy(0.12, 0.06, 40)
    # car.delay(0.4)
    # car.arm.set_dis_xy(0.08, -0.02, 40)
    # car.delay(0.6)
    # car.arm.release()
    # car.delay(0.5)
    # car.arm.set_dis_xy(0.10, 0.1, 40)
    # car.move([0, 0.2, 0], time_hold=0.2)

    # car.arm.do_motion_file("save_peo2.json")
    

def third():
    # 越过路口准备后续任务
    car.lane_cross(0.3)
    car.crossing(0.3)

    car.lane_advance(0.3, value_h=0.9)
    car.lane_time(0.3, 0.1)
    car.arm.do_motion_file("water_door.json")



def fourth():
    # 货架2夹取物块
    car.lane_turn(1.2, -1)
    car.lane_time(-0.2, 1)
    car.arm.do_motion_file("get_left.json")
    car.arm.set_xyz(0.1, 0, 0.04, 0.6)
    car.arm.set_xyz(0.17, -0.02, 0, 0.3)
    car.arm.release()
    car.arm.arm_init()
    # 放下一个球
    car.arm.set_dis_xy(0.1, 0.06, 40)
    car.delay(0.5)
    car.arm.set_rotate_angle(48, 0.3)
    car.delay(0.6)
    car.arm.do_motion_file("get_ball2.json")
    car.arm.set_rotate_angle(0, 0.7)
    car.delay(0.6)

    car.arm.set_xyz(0.1, 0.02, 0.04, 0.6)
    car.arm.set_xyz(0.15, 0.04, -0.02, 0.5)
    car.delay(0.4)
    car.arm.release1()
    car.delay(0.5)
    car.arm.arm_init()


def fifth():
    # 穿过路右转
    car.lane_cross(0.3)
    car.crossing(0.3)
    car.lane_turn(1.2, -1)
    # 穿过路右转
    car.lane_cross(0.3)
    car.crossing(0.3)

    car.lane_turn(1.2, -1)
    car.lane_time(0.3, 1.3)

     # 感应到旁边有人
    car.lane_advance(0.3, value_h=0.9)
    # car.move([0, -0.1, 0], time_hold =0.45)
    # 在坐标处搜索人
    x, y, z = car.find_peo(0, -0.15, 0.05, 0.7)
    
    # 去拿取救生圈
    car.arm.arm_init()
    car.delay(0.3)
    car.arm.set_rotate_angle(-48, 0.3)
    car.delay(0.6)
    car.arm.do_motion_file("get_lifebelt1.json")
    car.arm.set_xyz(0, 0.15, 0.05 ,0.5)
    # 到位置附近
    car.arm.set_rotate_angle(48, 0.5)
    car.delay(1)
    # 根据刚才的位置继续找人的位置
    x, y, z = car.find_peo(x, y, z, 0.7)
    car.arm.set_xyz(x+0.015, y+0.018, z-0.05, 0.7)
    car.delay(0.5)
    # 放下救生圈
    car.arm.release()
    car.delay(0.4)
    # 初始化动作
    car.arm.arm_init()

def sixth():
    # car.lane_cross(0.3)
    # car.run2(0.3, 0.15)
    # car.delay(1)
    # car.lane_time(0.3, 2.4)
    # car.run2(0.3, -0.3)
    # car.delay(2)
    # # car.lane_advance(0.3, value_h=0.9, dy_offset=0.02)
    # car.lane_advance(0.3, value_h=1, dy_offset=0.02)
    # # car.lane_time(0.3, 0.7)
    # # car.move([0, -0.2, 0], time_hold =0.4)
    # car.arm.do_motion_file("set_flag3.json")
    # car.delay(0.5)




    car.lane_cross(0.3)
    car.crossing(0.3)
    car.lane_turn(1.2, -1)
    car.lane_advance(0.3, value_h=0.9, dy_offset=0.02)
    car.lane_advance(0.3, value_h=1, dy_offset=0.02)
    car.arm.do_motion_file("set_flag3.json")
    car.delay(0.5)
    # car.arm.do_motion_file("set_flag2.json")
    car.arm.arm_init()

def seventh():
    car.lane_time(0.3, 1.2)
    car.run2(-0.3, 0.3)
    car.delay(1.8)
    car.lane_advance(0.3, value_h=0.9)
    # 在坐标处搜索人,返回人的坐标
    x, y, z = car.find_peo(0.02, -0.17, 0.05, 0.7)
    # 去拿取救生圈
    car.arm.do_motion_file("get_lifebelt2.json")
    car.arm.set_xyz(-0.05, 0.15, 0.05 ,0.5)
    # 根据刚才的位置继续找人的位置
    x, y, z = car.find_peo(x, y, z, 0.7)
    car.arm.set_xyz(x+0.015, y+0.02, z-0.05, 0.7)
    car.delay(0.5)
    # 放下救生圈
    car.arm.release()
    car.delay(0.4)
    # 初始化动作
    car.arm.arm_init()
    car.move([0, 0.2, 0], time_hold=0.4)
    car.delay(0.1)
    car.lane_turn(1.2, 1)
    car.move([0, 0.2, 0], time_hold=0.4)
    car.delay(0.1)
    

def eighth():
    car.crossing(0.3, speed_omage=0.44)
    # car.run2(0.15, 0.3)
    # car.delay(1.5)
    # car.stop()
    # car.run2(0.2, -0.2)
    # car.delay(1.2)
    # car.delay(0.2)
    # car.stop()
    # car.lane_time(0.2, 1.8)
    # car.move([0.2, 0, 0], time_hold=0.4)
    # # car.lane_turn(1.2, 1)
    # car.run2(0.2, -0.2)
    # car.delay(3)
    # car.stop()
    # car.delay(0.5)

    
    # car.arm.set_xyz(0.1, 0, 0.04, 0.6)
    # car.arm.set_xyz(0.17, -0.02, 0, 0.3)
    # car.arm.release()
    # car.arm.arm_init()
    # # 放下一个球
    # car.arm.set_dis_xy(0.1, 0.06, 40)
    # car.delay(0.5)
    # car.arm.set_rotate_angle(48, 0.3)
    # car.delay(0.6)
    # car.arm.do_motion_file("get_ball2.json")
    # car.arm.set_rotate_angle(0, 0.3)
    # car.delay(0.6)

    # car.arm.set_xyz(0.1, 0.02, 0.04, 0.6)
    # car.arm.set_xyz(0.15, 0.03, -0.01, 0.4)
    # car.arm.release1()
    # car.delay(0.5)
    # car.arm.arm_init()

    
def ninth():
    # car.run2(0.3, 0.3)
    # car.delay(1.2)
    # car.stop()
    # # car.lane_cross(0.3)
    # # car.crossing(0.3, dis_offset=-0.02)
    # car.lane_turn(1.2, -1)
    # car.lane_cross(0.3,dy_offset=0.02)
    car.crossing(0.3, speed_omage=0.44)
    car.lane_advance(0.3, value_h=1)
    car.move([0, -0.2, 0], time_hold =0.3)
    # 在坐标处搜索人,返回人的坐标
    x, y, z = car.find_peo(0, -0.15, 0.05, 0.7)
    # 去拿取救生圈
    car.arm.do_motion_file("get_lifebelt3.json")
    car.arm.set_xyz(0, 0.15, 0.05 ,0.5)
    # 根据刚才的位置继续找人的位置
    x, y, z = car.find_peo(x+0.01, y, z, 0.7)
    car.arm.set_xyz(x+0.01, y+0.005, z-0.05, 0.7)
    # 放下救生圈
    car.arm.release()
    car.delay(0.4)
    # 初始化动作
    car.arm.arm_init()
    car.run2(-0.2, -0.2)
    car.delay(0.7)
    car.lane_turn(1.2, -1)
    # car.arm.set_rotate_angle(0, 0.3)
    # car.delay(0.6)
    # logger.info("x:{}, y:{}, z:{}".format(x, y, z))
    # x, y, z = car.find_peo(x, y, z, 0.7)
    # car.arm.set_dis_xy_offset(-0.005, 0, 0.1)
    # car.arm.delay(0.3)
    # car.arm.release()
    # car.delay(0.5)
    # car.arm.arm_init()
    car.lane_end(0.25)
    car.move([0.25, 0, 0],time_hold=0.9)
    car.move([0.25, 0, 0.44], time_hold=1.1)
    # car.arm.arm_init()

def tenth():
    # car.lane_cross(0.3)
    # car.crossing(0.3)
    # car.lane_turn(1.2, 1)
    # car.lane_cross(0.3)
    # car.run2(0.3, 0.15)
    # car.delay(1)


    # 前进到左侧检测到东西
    car.lane_advance(0.25, value_h=0.9, times=1)
    # car.lane_time(0.2, 0.1)
    car.move([0, 0.2, 0], time_hold=0.3)
    car.move([0, 0.15, 0], time_hold=0.35)
    
    car.delay(0.15)
    car.move([0, -0.1, 0], time_hold =0.45)
    car.delay(1)
    car.move([0, -0.2, 0], time_hold =0.4)
    car.lane_time(0.2, 1)
    # return
    # 前进到左侧检测到食物

    # 夹黄色
    car.lane_advance(0.2, value_h=1.1)
    car.arm.release()
    car.arm.set_xyz(0, -0.14, 0.04, 0.3)
    car.arm.set_xyz(0, -0.15, 0, 0.3)
    for j in range(3):
        i = car.select_color()
        if i == 2:  # 黄色
            car.move([0, -0.2, 0], time_hold=0.4)
            car.delay(0.5)
            car.arm.catch_box(0, -0.178, -0.05)
            car.move([0, 0.2, 0], time_hold=0.4)
            car.arm.do_motion_file("left_down2.json")
            break
        else:
            car.lane_advance(0.2, value_h=1.1)
            
            car.delay(0.3)
            continue

    # 夹红色
    car.lane_cross(0.3)
    car.lane_advance(-0.3, value_h=1.1)
    car.lane_advance(-0.3, value_h=1.1)
    car.lane_time(-0.2, 0.7)
    car.lane_advance(0.2, value_h=1.1)
    
    car.arm.release()
    car.arm.set_xyz(0, -0.14, 0.04, 0.3)
    car.arm.set_xyz(0, -0.15, 0, 0.3)
    for j in range(2):
        i = car.select_color()
        if i == 1:  # 红色
            car.move([0, -0.2, 0], time_hold=0.4)
            car.delay(0.5)
            car.arm.catch_box(0, -0.178, -0.05)
            car.move([0, 0.2, 0], time_hold=0.4)
            car.arm.do_motion_file("right_down2.json")
            break
        else:
            car.lane_advance(0.2, value_h=1.1)
            
            car.delay(0.3)
            continue

    # 夹蓝色
    car.lane_time(0.3, 3)
    car.lane_advance(-0.3, value_h=1.1)
    car.lane_time(-0.2, 1)
    car.lane_advance(0.2, value_h=1.1)
    
    car.move([0, -0.2, 0], time_hold=0.4)
    car.delay(0.5)
    car.arm.release()
    car.arm.set_xyz(0, -0.14, 0.04, 0.3)
    car.arm.set_xyz(0, -0.15, 0, 0.3)
    car.arm.catch_box(0, -0.15, -0.05)
    car.move([0, 0.2, 0], time_hold=0.4)
    car.delay(0.5)





    # car.lane_cross(0.3)
    # car.run2(0.3, 0.15)
    # car.delay(1)
    # car.lane_time(0.3, 2.4)
    # car.run2(0.3, -0.3)
    # car.delay(2)
    # # car.lane_advance(0.3, value_h=0.9, dy_offset=0.02)
    # car.lane_advance(0.3, value_h=1, dy_offset=0.02)
    # # car.lane_time(0.3, 0.7)
    # # car.move([0, -0.2, 0], time_hold =0.4)
    # car.arm.do_motion_file("set_flag3.json")
    # car.delay(0.5)





    # # 前进到左侧检测到东西
    # car.lane_advance(0.25, value_h=0.9, times=1)
    # car.lane_time(-0.2, 0.1)
    # car.move([0, 0.2, 0], time_hold=0.3)
    # car.move([0, 0.15, 0], time_hold=0.35)
    
    # car.delay(0.15)
    # car.move([0, -0.1, 0], time_hold =0.45)
    # car.delay(1)
    # car.move([0, -0.2, 0], time_hold =0.4)
    # car.lane_time(0.2, 1)




    # car.lane_advance(speed=0.3, value_h=0.9)
    # car.arm.do_motion_file("save_peo2.json")
    # car.lane_cross(0.3)
    # car.lane_turn(1.2, 1)
    #
    # # car.move([0, -0.2, 0], time_hold=0.25)
    # car.lane_cross(0.3)
    # car.arm.set_rotate_angle(50, 1)  # 方向转过去，准备后续任务
    #
    # car.delay(0.5)
    # car.crossing(0.3)
    # car.lane_advance(0.3, value_h=0.9)  # 感应到左侧的建筑
    # car.move([0, -0.2, 0], time_hold=0.2)
    # car.delay(0.5)
    # car.arm.set_xyz(-0.04, -0.12, 0.0, 1)
    # car.arm.set_xyz(-0.03, -0.1, -0.05, 1)
    # car.arm.release()
    # car.delay(0.5)
    # car.arm.set_dis_xy(0.10, 0.1, 40)
    # car.move([0, 0.2, 0], time_hold=0.2)
    #
    # # car.lane_time(0.3, 0.3)
    # # car.delay(0.5)
    # # car.arm.set_dis_xy(0.12, 0.06, 40)
    # # car.delay(0.4)
    # # car.arm.set_dis_xy(0.08, -0.02, 40)
    # # car.delay(0.6)
    # # car.arm.release()
    # # car.delay(0.5)
    # # car.arm.set_dis_xy(0.10, 0.1, 40)
    # # car.move([0, 0.2, 0], time_hold=0.2)
    # 
def eleven():
    time.sleep(1.5)
    programs = [first, second, third, fourth, fifth, sixth, seventh, ninth]
    for prog in programs:
        prog()

def twelve():
    # 穿过路右转
    car.lane_cross(0.3)
    car.crossing(0.3)
    car.lane_turn(1.2, 1)
    car.lane_time(0.3, 1.5)
    car.run2(0.3, -0.3)
    car.delay(1.8)
    car.lane_advance(0.3, value_h=1)
    # 在坐标处搜索人,返回人的坐标
    x, y, z = car.find_peo(0.01, -0.14, 0.05, 0.7)
    # 去拿取救生圈
    car.arm.do_motion_file("get_lifebelt3.json")
    car.arm.set_xyz(0, 0.15, 0.05 ,0.5)
    # 根据刚才的位置继续找人的位置
    x, y, z = car.find_peo(x+0.01, y, z, 0.7)
    car.arm.set_xyz(x+0.01, y+0.005, z-0.05, 0.7)
    # 放下救生圈
    car.arm.release()
    car.delay(0.4)
    # 初始化动作
    car.arm.arm_init()
    car.lane_cross(0.3)
    car.crossing(0.3)
    car.lane_turn(1.2, -1)
    car.lane_cross(0.3)
    car.run2(0.3, -0.3)
    car.delay(1.8)
    car.lane_advance(0.3, value_h=1)
    car.lane_time(0.3, 0.1)
    car.arm.do_motion_file("water_door.json")
    sixth()


def debug():
    car.debug()

if __name__ == '__main__':
    program_list = [debug, first, second, third, fourth, fifth, sixth, seventh, eighth, ninth, tenth, eleven, twelve]
    car.manage(program_list)