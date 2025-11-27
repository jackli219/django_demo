import math
import heapq
from typing import List, Dict, Tuple
from dataclasses import dataclass
from datetime import datetime
import threading
import time


# class Location:
    # def __init__(self, lat: float, lng: float):
    #     self.lat = lat
    #     self.lng = lng
    
    # def __repr__(self):
    #     return f"Location(lat={self.lat}, lng={self.lng})"
    
    # def __eq__(self, other):
    #     if not isinstance(other, Location):
    #         return False
    #     return self.lat == other.lat and self.lng == other.lng


@dataclass
class Location:
    """地理位置坐标"""
    lat: float
    lng: float

    def distance_to(self, other: 'Location') -> float:
        """计算两个位置之间的欧几里得距离（简化版）"""
        return math.sqrt((self.lat - other.lat) ** 2 + (self.lng - other.lng) ** 2)


@dataclass
class Driver:
    """司机信息"""
    id: str
    location: Location
    status: str  # 'available', 'busy', 'offline'
    vehicle_type: str  # 'economy', 'comfort', 'premium'
    rating: float
    capacity: int
    online_time: datetime


@dataclass
class Passenger:
    """乘客信息"""
    id: str
    location: Location
    destination: Location
    passenger_count: int
    preferred_vehicle_type: str
    max_wait_time: int  # 最大等待时间（分钟）


@dataclass
class RideRequest:
    """乘车请求"""
    passenger: Passenger
    request_time: datetime
    priority: int  # 优先级（1-10，10最高）


class MatchingEngine:
    """司机乘客匹配引擎"""

    def __init__(self):
        self.available_drivers: Dict[str, Driver] = {}
        self.pending_requests: List[RideRequest] = []
        self.matching_lock = threading.Lock()
        self.matching_interval = 5  # 匹配间隔（秒）

    def add_driver(self, driver: Driver):
        """添加可用司机"""
        with self.matching_lock:
            self.available_drivers[driver.id] = driver

    def remove_driver(self, driver_id: str):
        """移除司机"""
        with self.matching_lock:
            self.available_drivers.pop(driver_id, None)

    def submit_ride_request(self, request: RideRequest):
        """提交乘车请求"""
        with self.matching_lock:
            self.pending_requests.append(request)

    def start_matching_loop(self):
        """启动匹配循环"""

        def matching_worker():
            while True:
                self.run_matching_cycle()
                time.sleep(self.matching_interval)

        thread = threading.Thread(target=matching_worker, daemon=True)
        thread.start()