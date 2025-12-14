            #!/usr/bin/python
# -*- coding: utf-8 -*-


import time
import threading
import os
import platform
import signal
from simple_pid import PID
import numpy as np
import cv2

from camera import Camera
from log_info import logger
from tools import KalmanFilter, save_yaml, get_yaml, CountRecord
from vehicle import MecanumBase, NixieTube, Key4Btn, AnalogInput
from arm import RobotArm
from reco_machine import Lane, ColorDetect, LaneInfo, CrossInfo

def get_path_relative(*args):
    # 获取当前文件所在目录的绝对路径
    local_dir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(local_dir, *args)

class PidCal2():
    def __init__(self, pid_y=None, pid_angle=None):
        self.pid_y = PID(**pid_y)
        self.pid_angle = PID(**pid_angle)
    
    def get_out(self, error_y, error_angle):
        pid_y_out = self.pid_y(error_y)
        pid_angle_out = self.pid_angle(error_angle)
        return pid_y_out, pid_angle_out

class PidCal3():
    def __init__(self, pid_x=None, pid_y=None, pid_angle=None):
        self.pid_x = PID(**pid_x)
        self.pid_y = PID(**pid_y)
        self.pid_angle = PID(**pid_angle)
    
    def get_out(self, error_x, error_y, error_angle):
        pid_x_out = self.pid_x(error_x)
        pid_y_out = self.pid_y(error_y)
        pid_angle_out = self.pid_angle(error_angle)
        return pid_x_out, pid_y_out, pid_angle_out

class Car(MecanumBase):
    STOP_PARAM = True

    def __init__(self):
        # self.kill_other_python()
        super().__init__()
        self.buzzer.rings()
        # 根据配置设置参数
        params_cfg = self.get_cfg()
        self.pid_init(**params_cfg["pid"])
        self.camera_init(**params_cfg["camera"])
        self.sensor_io_init(**params_cfg["io"])

        # logger.info("end init")
        self.var_init()

    def pid_init(self, lane_pid, loc_lane_pid):
        self.lane_pid = PidCal2(**lane_pid)
        self.loc_lane_pid = PidCal3(**loc_lane_pid)
        # self.cross_pid = PidCal2(**params_cfg["cross_pid"])

    def camera_init(self, front_port=2, grap_port=4):
        # 打开摄像头
        logger.info("open camera")
        self.front_camera = Camera(front_port, 320, 240)
        logger.info("front camera success")
        self.grap_cam = Camera(grap_port, 320, 240)
        logger.info("grap camera success")

    def sensor_io_init(self, key_port, tube_port, left_sensor, right_sensor):
        self.button_all = Key4Btn(key_port)  # 按钮P2
        self.tube = NixieTube(tube_port)  # 数码管P3

        self.infrared_sensor_l = AnalogInput(left_sensor)  # 左侧红外P1
        self.infrared_sensor_r = AnalogInput(right_sensor)  # 右侧红外P6

    def get_cfg(self):
        cfg_path = get_path_relative("car_cfg.yaml")
        cfg_params = get_yaml(cfg_path)
        return cfg_params

    def var_init(self):
        # 初始化道路分割信息
        self.lane = Lane()
        self.peo_det = ColorDetect()
        # 初始化机械手
        self.arm = RobotArm()

        # 停止标志
        self._stop_flag = False
        # 按钮后台运行
        self.btn_thread = threading.Thread(target=self.button_update, args=())
        # 开启deamon模式，主线程结束，子线程也结束
        self.btn_thread.daemon = True
        self.btn_thread.start()
        
        # 结束标志
        self.end_flag = False
        
        # 距离人行道0.1m后沿着人行道前进
        self.dis_along_cross = 0.1
        # 卡尔曼滤波, 未启用
        self.filter_t = KalmanFilter()
    
    # 关闭其他正在运行的python3脚本
    @staticmethod
    def kill_other_python():
        pid_me = os.getpid()
        # 关闭python3正在运行的脚本
        import psutil
        python_processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            if 'python' in proc.info['name'].lower() and len(proc.info['cmdline']) > 1 and len(proc.info['cmdline'][1]) < 30:
                python_processes.append(proc.info) 
                # print(proc)
        for process in python_processes:
            # logger.info(f"PID: {process['pid']}, Name: {process['name']}, Cmdline: {process['cmdline']}")
            # logger.info("this", process['pid'], type(process['pid']))
            if int(process['pid']) != pid_me:
                os.kill(int(process['pid']), signal.SIGKILL)
                time.sleep(0.3)
            

    def get_stop_flag(self):
        return self._stop_flag

    def button_update(self):
        while True:
            button_value = self.button_all.read()
            if button_value == 1:
                self._stop_flag = True
                self.arm._stop_flag = True
            else:
                self._stop_flag = False
                self.arm._stop_flag = False
            if self.end_flag:
                break
            time.sleep(0.1)

    # 延时函数
    def delay(self, time_hold):
        start_time = time.time()
        while True:
            if time.time() - start_time > time_hold:
                break
            if self._stop_flag:
                return
            
    @staticmethod
    def limit(value, value_range):
        return max(min(value, value_range), 0-value_range)

    
    def select_color(self):
        self.arm.release()
        image = self.grap_cam.read()
        cv2.imwrite('1.jpg', image)
        image_path = '1.jpg'
        # 读取图像，这儿是从本地读取，实际要从相机读取
        image = cv2.imread(image_path)

        # 将图像从BGR转换为HSV
        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # 定义红色和黄色的HSV颜色范围
        # 红色的HSV范围
        lower_red1 = np.array([0, 150, 150])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 150, 150])
        upper_red2 = np.array([180, 255, 255])

        # 黄色的HSV范围
        lower_yellow1 = np.array([20, 130, 130])
        upper_yellow1 = np.array([30, 255, 255])
        lower_yellow2 = np.array([30, 130, 130])
        upper_yellow2 = np.array([35, 255, 255])


        lower_sky_blue1 = np.array([90, 100, 100])
        upper_sky_blue1 = np.array([100, 255, 255])
        lower_sky_blue2 = np.array([100, 100, 100])
        upper_sky_blue2 = np.array([130, 255, 255])


        # 创建红色和黄色的掩码
        mask_red1 = cv2.inRange(hsv_image, lower_red1, upper_red1)
        mask_red2 = cv2.inRange(hsv_image, lower_red2, upper_red2)
        mask_red = cv2.bitwise_or(mask_red1, mask_red2)
        mask_yellow1 = cv2.inRange(hsv_image, lower_yellow1, upper_yellow1)
        mask_yellow2 = cv2.inRange(hsv_image, lower_yellow2, upper_yellow2)
        mask_yellow = cv2.bitwise_or(mask_yellow1, mask_yellow2)

        mask_sky_blue1 = cv2.inRange(hsv_image, lower_sky_blue1, upper_sky_blue1)
        mask_sky_blue2 = cv2.inRange(hsv_image, lower_sky_blue2, upper_sky_blue2)
        mask_sky_blue = cv2.bitwise_or(mask_sky_blue1, mask_sky_blue2)

        # 计算红色和黄色的面积
        red_area = cv2.countNonZero(mask_red)
        yellow_area = cv2.countNonZero(mask_yellow)
        sky_blue_area = cv2.countNonZero(mask_sky_blue)

        # 判断物块颜色
        i = 0
        # 判断物块颜色
        if red_area > yellow_area and red_area > sky_blue_area:
            i = 1
            print("红色")
            return i
        elif yellow_area > red_area and yellow_area > sky_blue_area:
            i = 2
            print("黄色")
            return i
        elif sky_blue_area > red_area and sky_blue_area > yellow_area:
            i = 3
            print("浅蓝色")
            return i
        else:
            i = 4
            return i
        

    def lane_base(self, speed, end_fuction, dy_offset=0, stop=STOP_PARAM):
        while True:
            if self._stop_flag:
                return
            image = self.front_camera.read()
            lane_res, cross_res = self.lane.get_lane_result(image)
            lane_y, lane_angle, lane_side = lane_res.result()
            # 位置信息转为偏差值
            err_y, err_angle = lane_y + dy_offset, lane_angle
            # 如果看到人行道
            if len(cross_res.result()) != 0:
                cross_x, cross_y, cross_angle, cross_line = cross_res.result()[0]
                # 人行道距离近的时候
                if cross_x < self.dis_along_cross:
                    err_y = cross_y
                    # 左右偏转值特殊处理
                    err_y = 0
                    err_angle = cross_angle
            y_speed, angle_speed = self.lane_pid.get_out(err_y, err_angle)
            # speed_dy, angle_speed = process(image)
            self.mecanum_wheel(speed, y_speed, angle_speed)
            if end_fuction(lane_res, cross_res):
                break
        if stop:
            self.stop()

    def cross_base(self, speed_x, speed_y, speed_angle, end_fuction, dy_offset=0, stop=STOP_PARAM):
        speed_y_out = speed_y
        speed_angle_out = speed_angle
        while True:
            if self._stop_flag:
                return
            image = self.front_camera.read()
            lane_res, cross_res = self.lane.get_lane_result(image)
            # logger.info()
            if cross_res.cross_num != 0:
                cross_x, cross_y, cross_angle, cross_line = cross_res.result()[0]
                if cross_x < self.dis_along_cross:
                    err_y = cross_y + dy_offset
                    err_angle = cross_angle
                    speed_y_out, speed_angle_out = self.lane_pid.get_out(err_y, err_angle)
                else:
                    speed_angle_out = speed_angle
                    speed_y_out = speed_y
                self.mecanum_wheel(speed_x, speed_y_out, speed_angle_out)
            else:
                self.mecanum_wheel(speed_x, speed_y, speed_angle)
            if end_fuction(lane_res, cross_res):
                break
        if stop:
            self.stop()


    # 按照给定速度沿着道路前进给定的时间
    def lane_time(self, speed, time_hold, dy_offset=0.0, stop=STOP_PARAM):
        start_time = time.time()
        def end_fuction(*args):
            if time.time() - start_time > time_hold:
                return True
            return False
        
        self.lane_base(speed, end_fuction, dy_offset=dy_offset, stop=stop)

    def lane_end(self, speed, dy_offset=0.0, stop=STOP_PARAM):
        end_count = CountRecord()
        def end_fuction(lane_res: LaneInfo, cross_res: CrossInfo):
            if end_count(lane_res.lane_side != 3):
                return True
            return False
        
        self.lane_base(speed, end_fuction, dy_offset=dy_offset, stop=stop)

    # 按照给定的速度前进到人行道前dis个单位
    def lane_cross_advance(self, speed, dis, dy_offset=0.0, stop=STOP_PARAM):

        counter_near = CountRecord()
        start_time = time.time()
        last_time = time.time()
        dis_ration = 1.0
        stage_flag = 0
        dis_out = 0  # 检测距离超限定义
        logger.info("start lane_cross")
        

        def end_functions(lane_res: LaneInfo, cross_res: CrossInfo):
            nonlocal stage_flag, counter_near, start_time, last_time, dis_out
            # 看到人行道
            if cross_res.cross_num != 0:
                # 第一个人行道
                cross_1 = cross_res.result()[0]
                err_x, err_y, err_angle, lines_num = cross_1
                # 达到停止位置结束
                if err_x < dis:
                    return True
                # 距离小于dis_along_cross
                elif err_x < self.dis_along_cross:
                    # 未靠近人行道时
                    if stage_flag == 0:
                        # 距离小于dis + dis_along_cross
                        if counter_near(err_x < (self.dis_along_cross + dis)):
                            dis_out = err_x - dis
                            stage_flag = 1
                            last_time = time.time()
                    else:
                        # 靠近人行道时，未检测到人行道行驶距离
                        dis_no_cross = (time.time() - last_time) * speed
                        # 如果距离大于dis_out
                        if dis_no_cross > dis_out*dis_ration:
                            logger.info("cross dis out")
                            return True
            return False
        
        self.lane_base(speed, end_functions, dy_offset=dy_offset, stop=stop)

    # 按照给定的速度前进到人行道前
    def lane_cross(self, speed, dy_offset=0.0, stop=STOP_PARAM):
        self.lane_time(speed, 0.5, dy_offset=dy_offset, stop=False)
        self.lane_cross_advance(speed, 0.02, dy_offset=dy_offset, stop=stop)

    # 按照给定的速度前进到sides(0左1右)侧传感器的值在value_l~value_l之间，times是重复的次数
    def lane_advance(self, speed, value_l=0, value_h=1.5, times=1, sides=1, dis_offset = 0, dy_offset=0.0, stop=STOP_PARAM):
        if sides == 1:
            _sensor = self.infrared_sensor_l
        else:
            _sensor = self.infrared_sensor_r
        stage = 0
 
        def end_fuction(*args):
            nonlocal stage, times
            dis = _sensor.read()
            # logger.warn(f"dis={dis}")
            if stage == 1:
                if value_l <= dis < value_h:
                    stage = 0
                    times = times - 1
                    # 循环次数为0时结束
                    if times == 0:
                        logger.info("advance ok")
                        return True
            elif dis < value_l or dis > value_h:
                stage = 1
                logger.info("pass{}".format(stage))
         
        self.lane_base(speed, end_fuction, dy_offset=dy_offset, stop=False)
 
        # 继续走一段距离
        dis_time_offset = dis_offset / speed
        if dis_time_offset > 0:
            self.lane_time(speed, dis_time_offset, dy_offset=dy_offset, stop=False)
        if stop:
            self.stop()


    def lane_turn(self, speed_omage, dir_tar):
        # 根据dir_tar选择左转或右转
        y_tar_min = -0.1
        y_tar_max = 0.02
        omage_z_tar_min = -1.0
        omage_z_tar_max = 0
        speed_tar = speed_omage* dir_tar
        if dir_tar == 1:
            logger.info("turn left")
        else:
            logger.info("turn right")

        self.mecanum_wheel(0, 0, speed_tar)
        time_out = 2
        time_in = 0.3
        start_time = time.time()

        y_flag_error_cout = 0
        y_flag_tar = 4

        y_flag_cout = 0
        y_last_error = 0
        y_stage_flag = 0

        omage_z_flag_error_cout = 0
        omage_z_flag_tar = 8
        omage_z_flag_cout = 0
        omage_z_last = 0
        omage_z_stage_flag = 0

        omage_z_cross_last = 0
        omage_z_cross_flag_cout = 0
        omage_z_cross_flag_tar = 3
        omage_z_cross_flag_error_cout = 0
        omage_z_cross_stage_flag = 0

        while True:
            self.mecanum_wheel(0, 0, speed_tar)
            if self._stop_flag:
                return
            # 短时间内不进行记录操作
            if time.time() - start_time < time_in:
                continue
            if time.time() - start_time > time_out:
                # logger.info("turn time out")
                break
            image = self.front_camera.read()
            lane_info, cross_info = self.lane.get_lane_result(image)
            if lane_info.lane_side != 0:
                lane_y, lane_angle, lane_line_num = lane_info.result()
                # 车道线y值变化处理
                # logger.info("y_error:{}, omage_z:{}".format(lane_y, lane_angle))
                if y_tar_max > lane_y*dir_tar > y_tar_min:
                    # 检测车道线连续变化一定次数，认为到达目标位置附件
                    if (lane_y - y_last_error) * dir_tar >= 1e-8:
                        y_flag_cout += 1
                        y_flag_error_cout = 0
                        if y_flag_cout > y_flag_tar:
                            y_stage_flag = 1
                    elif (lane_y - y_last_error) * dir_tar < -0.02:
                        y_flag_error_cout += 1
                        if y_flag_error_cout > 2:
                            y_flag_cout = 0
                else:
                    y_flag_cout = 0
                y_last_error = lane_y
                
                if y_stage_flag == 1:
                    # 转到一定范围停止
                    if lane_y*dir_tar > -0.01 or lane_angle*dir_tar > -0.01:
                        logger.info("lane pos ok")
                        break

                # 单边线检测到时
                # # 车道线angle值变化处理
                if omage_z_tar_max > lane_angle * dir_tar > omage_z_tar_min:
                    if (lane_angle - omage_z_last) * dir_tar >= 1e-8:
                        omage_z_flag_cout += 1
                        omage_z_flag_error_cout = 0
                    elif (lane_angle - omage_z_last) * dir_tar < -0.02:
                        omage_z_flag_error_cout += 1
                        if omage_z_flag_error_cout > 2:
                            omage_z_flag_cout = 0
                else:
                    omage_z_flag_cout = 0
                
                # logger.info("omage_z_error", omage_z)
                omage_z_last = lane_angle
                # logger.info(y_flag_plus)
                if omage_z_flag_cout > omage_z_flag_tar:
                    omage_z_stage_flag = 1

                if omage_z_stage_flag == 1:
                    if lane_angle*dir_tar > -0.05:
                        logger.info("lane angle ok")
                        break
                
            if cross_info.cross_num != 0:
                cross_x, cross_y, cross_angle, cross_line_num = cross_info.result()[0]
                # 人行道的angle值变化处理
                if omage_z_tar_max > cross_angle*dir_tar > omage_z_tar_min:
                    if (cross_angle - omage_z_cross_last) * dir_tar >= 1e-8:
                        omage_z_cross_flag_cout  += 1
                        omage_z_cross_flag_error_cout = 0
                    elif (cross_angle - omage_z_cross_last)*dir_tar < -0.05:
                        omage_z_cross_flag_error_cout += 1
                        if omage_z_cross_flag_error_cout > 2:
                            omage_z_cross_flag_cout = 0
                    omage_z_cross_last = cross_angle
                    # logger.info("omage_z_cross_error", cross_angle)
                    if omage_z_cross_flag_cout > omage_z_cross_flag_tar:
                        omage_z_cross_stage_flag = 1
                    if omage_z_cross_stage_flag == 1:
                        if cross_angle*dir_tar > -0.05:
                            logger.info("cross ok")
                            break
                    logger.info("omage cross cout", omage_z_cross_flag_cout)
        logger.info("turn ok")
        self.stop()


    def crossing_advance(self, speed_x, speed_y=0, speed_omage=0, dis_stop=0, dis_out=0, dis_l=0, dis_h=0.1, dy_offset=0, stop=STOP_PARAM):
        last_time = time.time()
        count_no_cross = CountRecord(3)
        run_dis = 0
        run_time = time.time()
        def end_fuction(lane_info:LaneInfo, cross_info:CrossInfo):
            # logger.info(cross_info)
            # 给定范围内检测到人行道，人行道距离范围， 记录停止计数器
            nonlocal last_time, dis_out, count_no_cross, run_dis, run_time
            run_dis += speed_x * (time.time() - run_time)
            run_time = time.time()
            # print(run_dis)
            # 行走距离过短，忽略
            if run_dis < dis_out*0.5:
                return False
            if cross_info.cross_num != 0:
                cross_x, cross_y, cross_angle, cross_line_num = cross_info.result()[0]
                # 达到指定位置进行退出
                if cross_x <= dis_stop:
                    return True
                # 靠近更新距离，时间
                elif dis_l <= cross_x < dis_h:
                    dis_out = cross_x
                    last_time = time.time()
            else:
                count_no_cross(True)
            
            # 根据上次记录的时间和距离，判断是否已经超过期望距离
            dis = (time.time() - last_time)* speed_x
            # logger.info("dis:{}, dis_out:{}".format(dis, dis_out))
            if dis > dis_out:
                return count_no_cross(True)
            return False
    
        self.cross_base(speed_x, speed_y, speed_omage, end_fuction, dy_offset=dy_offset, stop=False)
        if stop:
            self.stop()

    # 按照给定的速度x轴速度， y轴速度， z轴角速度。越过人行道， time_offset为校正的值
    def crossing(self, speed_x, speed_y=0, speed_omage=0, dis_offset=0, dy_offset=0, stop=STOP_PARAM):
        # 贴近人行道1
        self.crossing_advance(speed_x, speed_y, speed_omage, dis_stop=0, dis_out=0, dis_l=0, dis_h=0.1, dy_offset=dy_offset, stop=False)
        # 靠近人行道2，超距离停下来
        self.crossing_advance(speed_x, speed_y, speed_omage, dis_stop=0.02, dis_out=0.28+dis_offset, dis_l=0.01, dis_h=0.1, dy_offset=dy_offset, stop=stop)
        if stop:
            self.stop()


    def debug(self):
        self.arm.arm_init()
        # self.set_xyz_relative(0, 100, 60, 0.5)
        while True:
            if self._stop_flag:
                return
            image = self.front_camera.read()
            lane_info, cross_info = self.lane.get_lane_result(image)
            logger.info(lane_info)

            logger.info(cross_info)
            logger.info("infrared left:{}  right:{}".format(self.infrared_sensor_l.read(), self.infrared_sensor_r.read()))
            # cv2.imshow("test", image)
            # cv2.waitKey(1)
            self.delay(0.5)


    # 按照给定速度给定时间后停止
    def move(self, speeds=[0, 0, 0], time_hold=0.1, stop=STOP_PARAM):
        start_time = time.time()
        while True:
            if self._stop_flag:
                return
            self.mecanum_wheel(*speeds)
            if time.time() - start_time > time_hold:
                break
            time.sleep(0.02)
        if stop:
            self.stop()

    def walk_lane_test(self):
        def end_function():
            return True
        self.lane_base(0.2, end_function)


    def cross_loc(self, dis_loc):
        flag_cout = CountRecord(20)
        logger.info("cross location start")
        time_out = 5
        time_start = time.time()
        while True:
            if self._stop_flag:
                return
            if time.time() - time_start > time_out:
                logger.info("cross location time out")
                break
            image = self.front_camera.read()
            lane_info, cross_info = self.lane.get_lane_result(image)
            if cross_info.cross_num > 0:
                # 第一调人行道
                cross_dx, cross_dy, cross_angle, cross_line_num = cross_info.result()[0]
                error_x = dis_loc - cross_dx
                speed_x, speed_y, speed_omage = self.loc_lane_pid.get_out(error_x, cross_dy, cross_angle)
                # print("speed_x:", speed_x, "speed_y:", speed_y, "speed_omage:", speed_omage)
                self.mecanum_wheel(speed_x, speed_y, speed_omage)
                if abs(error_x) < 0.005 and abs(cross_dy) < 0.005 and abs(cross_angle) < 0.01:
                    if flag_cout(True):
                        break
                else:
                    flag_cout(False)
        self.stop()

    def find_peo(self, x, y, z, time_last):
        self.delay(0.1)
        # self.arm.release()
        self.arm.set_xyz(x, y, z, time_last)
        tar = [160, 140]
        x_tmp, y_tmp, z_tmp, dis_tmp = self.arm.update_xyz(self.arm.angle_now)
        angle_rotate = float(self.arm.angle_now[0])
        count = 0
        # print(self.arm.angle_now)
        time_out = 10
        start_time = time.time()
        while True:
            if self._stop_flag:
                return self.arm.coordinates_now[0], self.arm.coordinates_now[1], self.arm.coordinates_now[2]
            if time.time() - start_time > time_out:
                logger.info("find peo time out")
                return self.arm.coordinates_now[0], self.arm.coordinates_now[1], self.arm.coordinates_now[2]
            image = self.grap_cam.read()
            dets = self.peo_det.detect(image)
            x = 0
            y = 0
            logger.info("--------------")
            for det in dets:
                x = det[0] + det[1]/2
                y = det[1] + det[2]/2
                logger.info("x:{}, y:{}".format(x, y))
            if x != 0 and y != 0:
                if x > tar[0]+10:
                    d_angle = 0.1
                elif x < tar[0]-10:
                    d_angle = -0.1
                else:
                    d_angle = 0
                angle_rotate += d_angle

                if y> tar[1]+6:
                    d_dis_xy = -0.002
                elif y < tar[1]-6:
                    d_dis_xy = 0.002
                else:
                    d_dis_xy = 0
                dis_tmp += d_dis_xy 
                

                if d_dis_xy==0 and d_angle==0:
                    count += 1
                    logger.info(count)
                    if count > 5:
                        # pass
                        break
                else:
                    count = 0
                    logger.info(d_dis_xy)
                    logger.info("angle:{}".format(angle_rotate))
                    self.arm.set_rotate_angle(angle_rotate, 0.05)
                    self.arm.set_dis_xy(dis_tmp, z_tmp)
                    time.sleep(0.1)
            # x_tmp, y_tmp, z_tmp, dis_tmp = self.arm.update_xyz(self.arm.angle_now)

        return self.arm.coordinates_now[0], self.arm.coordinates_now[1], self.arm.coordinates_now[2]

    def manage(self, programs):
        order_num = 1
        self.tube.set_number(order_num)
        self.stop()
        program_num = len(programs)
        run_flag = False
        stop_flag = False
        while True:
            btn = self.button_all.read()
            if btn != 0:
                if btn == 2:
                    order_num = (order_num + program_num - 1) % program_num
                    self.tube.set_number(order_num)

                elif btn == 4:
                    order_num = (order_num + 1) % program_num
                    self.tube.set_number(order_num)
                elif btn == 3:
                    run_flag = True
                    programs[order_num]()
                elif btn == 7:
                    break
                self.delay(0.02)
            if self.get_stop_flag():
                stop_flag = True
            else:
                if stop_flag == True:
                    stop_flag = False
                    if run_flag:
                        run_flag = False
                        self.stop()
                        time.sleep(0.1)
                        self.arm.arm_init()
                        self.arm.release()
                        logger.info(self.arm.angle_now)

        for i in range(2):
            self.buzzer.rings()
            time.sleep(0.2)
        time.sleep(0.1)
        self.close()

    def close(self):
        self.end_flag = True
        self.btn_thread.join()
        self.front_camera.close()
        self.grap_cam.close()


def car_test(order):
    car = Car()
    if order == 0:
        car.kill_other_python()
        car.stop()
        car.debug()
        # def st(*args):
        #     return True
        # car.lane_base(0.2, st)
    elif order == 1:
        car.lane_time(0.3, 10)
        # time.sleep(3)
        # car.lane_time(-0.3, 3)
    elif order == 2:
        car.lane_cross(0.3)
        car.crossing(0.3, 0.1, 1 )
        # car.crossing(30, time_offset=5)
    elif order == 3:
        car.lane_cross_advance(0.3, 0.2)
        # 左转
        # car.lane_turn(1.2, 1)
    elif order == 4:
        # car.lane_cross(0.3)
        car.crossing(0.3)
        # car.lane_turn(1.2, -1)
        # car.lane_cross(0.3)
    elif order == 5:
        while True:
            car.lane_cross(0.3)
            car.crossing(0.3, dis_offset=0.0)
            car.lane_turn(1.2, 1)
            
            car.lane_cross(0.3)
            car.crossing(0.3, dis_offset=0.0)
            car.lane_turn(1.2, 1)

            car.lane_cross(0.3)
            car.crossing(0.3, dis_offset=0.0)
            car.lane_turn(1.2, 1)

    elif order == 6:
        car.find_peo(0.0, 0.15, 0.04, 0.5)

    elif order == 7:
        car.cross_loc(0.1)
        # car.lane_advance(0.3, value_h=20, times=2)
    elif order == 8:
        car.lane_cross(0.4)
        car.crossing(0.4)
        
        car.lane_turn(1.2, 1)

        car.lane_cross(0.3)
        car.crossing(0.3, 0, -0.55, dis_offset=-0.01)

    elif order == 9:
        for i in range(10):
            # car.lane_turn_right(1.5)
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
            car.move(0.4, speed_omage=0.55, time_hold=0.9)
            car.lane_turn(1.2, 1)
    car.close()


if __name__ == "__main__":
    import sys
    test_ord = 0
    if len(sys.argv) >= 2:
        test_ord = int(sys.argv[1])
    car_test(test_ord)
