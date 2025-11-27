"""
网约车订单系统
实现乘客下单和司机接单功能，考虑车型、价格、时间、路线等因素
"""
import math
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import uuid


class VehicleType(Enum):
    """车辆类型枚举"""
    ECONOMY = "economy"      # 经济型
    COMFORT = "comfort"      # 舒适型
    PREMIUM = "premium"      # 豪华型
    LUXURY = "luxury"        # 超豪华型


class OrderStatus(Enum):
    """订单状态枚举"""
    PENDING = "pending"          # 待接单
    ACCEPTED = "accepted"        # 已接单
    PICKED_UP = "picked_up"      # 已接客
    COMPLETED = "completed"      # 已完成
    CANCELLED = "cancelled"      # 已取消


@dataclass
class Location:
    """地理位置坐标"""
    lat: float
    lng: float

    def distance_to(self, other: 'Location') -> float:
        """计算两个位置之间的欧几里得距离（单位：公里）"""
        return math.sqrt((self.lat - other.lat) ** 2 + (self.lng - other.lng) ** 2) * 111  # 简化计算，1度约111公里


@dataclass
class Passenger:
    """乘客信息"""
    id: str
    name: str
    location: Location
    destination: Location
    passenger_count: int = 1

    def calculate_distance(self) -> float:
        """计算行程距离"""
        return self.location.distance_to(self.destination)


@dataclass
class Driver:
    """司机信息"""
    id: str
    name: str
    location: Location
    vehicle_type: VehicleType
    status: str = "available"  # 'available', 'busy', 'offline'
    rating: float = 5.0
    base_price_per_km: float = 2.0  # 基础单价（每公里）
    min_price: float = 8.0  # 起步价
    
    def calculate_price(self, distance: float) -> float:
        """根据距离计算价格"""
        vehicle_multiplier = {
            VehicleType.ECONOMY: 1.0,
            VehicleType.COMFORT: 1.3,
            VehicleType.PREMIUM: 1.6,
            VehicleType.LUXURY: 2.0
        }
        multiplier = vehicle_multiplier.get(self.vehicle_type, 1.0)
        price = max(self.min_price, distance * self.base_price_per_km * multiplier)
        return round(price, 2)
    
    def calculate_time_to_pickup(self, pickup_location: Location, avg_speed: float = 40.0) -> float:
        """计算到接客地点的时间（分钟）"""
        distance = self.location.distance_to(pickup_location)
        time_hours = distance / avg_speed
        return round(time_hours * 60, 1)  # 转换为分钟


@dataclass
class Order:
    """订单信息"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    passenger: Passenger = None
    driver: Optional[Driver] = None
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    accepted_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # 乘客需求
    preferred_vehicle_types: List[VehicleType] = field(default_factory=list)
    max_price: Optional[float] = None  # 最高价格
    min_price: Optional[float] = None  # 最低价格
    max_wait_time: float = 10.0  # 最大等待时间（分钟）
    prefer_fast: bool = True  # 是否优先快速
    
    # 订单信息
    distance: float = 0.0  # 行程距离
    estimated_price: float = 0.0  # 预估价格
    estimated_time: float = 0.0  # 预估时间（分钟）
    actual_price: Optional[float] = None  # 实际价格
    
    def __post_init__(self):
        """初始化后计算订单信息"""
        if self.passenger:
            self.distance = self.passenger.calculate_distance()
            # 使用经济型车的价格作为基准估算
            base_driver = Driver(
                id="temp", 
                name="temp", 
                location=self.passenger.location, 
                vehicle_type=VehicleType.ECONOMY
            )
            self.estimated_price = base_driver.calculate_price(self.distance)
            self.estimated_time = self.distance / 40.0 * 60  # 假设平均速度40km/h


class RideBookingSystem:
    """网约车预订系统"""
    
    def __init__(self):
        self.orders: Dict[str, Order] = {}
        self.drivers: Dict[str, Driver] = {}
        self.pending_orders: List[Order] = []
    
    def register_driver(self, driver: Driver):
        """注册司机"""
        self.drivers[driver.id] = driver
        print(f"✅ 司机 {driver.name}({driver.id}) 已注册")
    
    def place_order(self, passenger: Passenger, 
                   preferred_vehicle_types: Optional[List[VehicleType]] = None,
                   max_price: Optional[float] = None,
                   min_price: Optional[float] = None,
                   max_wait_time: float = 10.0,
                   prefer_fast: bool = True) -> Order:
        """
        乘客下单
        
        Args:
            passenger: 乘客信息
            preferred_vehicle_types: 偏好的车型列表（None表示不限制）
            max_price: 最高价格限制
            min_price: 最低价格限制
            max_wait_time: 最大等待时间（分钟）
            prefer_fast: 是否优先快速接单
        """
        order = Order(
            passenger=passenger,
            preferred_vehicle_types=preferred_vehicle_types or [],
            max_price=max_price,
            min_price=min_price,
            max_wait_time=max_wait_time,
            prefer_fast=prefer_fast
        )
        
        self.orders[order.id] = order
        self.pending_orders.append(order)
        
        print(f"\n📱 乘客 {passenger.name} 下单成功！")
        print(f"   订单ID: {order.id}")
        print(f"   起点: ({passenger.location.lat:.4f}, {passenger.location.lng:.4f})")
        print(f"   终点: ({passenger.destination.lat:.4f}, {passenger.destination.lng:.4f})")
        print(f"   距离: {order.distance:.2f} 公里")
        print(f"   预估价格: {order.estimated_price:.2f} 元")
        print(f"   预估时间: {order.estimated_time:.1f} 分钟")
        if preferred_vehicle_types:
            print(f"   偏好车型: {[vt.value for vt in preferred_vehicle_types]}")
        if max_price:
            print(f"   价格上限: {max_price} 元")
        
        return order
    
    def find_suitable_drivers(self, order: Order) -> List[Tuple[Driver, Dict[str, float]]]:
        """
        为订单寻找合适的司机
        
        Returns:
            List[Tuple[Driver, Dict]]: (司机, 匹配信息) 的列表
        """
        suitable_drivers = []
        
        for driver in self.drivers.values():
            # 检查司机状态
            if driver.status != "available":
                continue
            
            # 检查车型匹配
            if order.preferred_vehicle_types:
                if driver.vehicle_type not in order.preferred_vehicle_types:
                    continue
            
            # 计算到接客地点的时间
            time_to_pickup = driver.calculate_time_to_pickup(order.passenger.location)
            
            # 检查等待时间
            if time_to_pickup > order.max_wait_time:
                continue
            
            # 计算价格
            price = driver.calculate_price(order.distance)
            
            # 检查价格范围
            if order.max_price and price > order.max_price:
                continue
            if order.min_price and price < order.min_price:
                continue
            
            # 计算总时间（接客时间 + 行程时间）
            total_time = time_to_pickup + order.estimated_time
            
            # 计算匹配得分
            match_info = {
                "price": price,
                "time_to_pickup": time_to_pickup,
                "total_time": total_time,
                "distance_to_pickup": driver.location.distance_to(order.passenger.location),
                "rating": driver.rating
            }
            
            suitable_drivers.append((driver, match_info))
        
        # 根据偏好排序
        if order.prefer_fast:
            # 优先快速：先按总时间，再按价格
            suitable_drivers.sort(key=lambda x: (x[1]["total_time"], x[1]["price"]))
        else:
            # 优先便宜：先按价格，再按总时间
            suitable_drivers.sort(key=lambda x: (x[1]["price"], x[1]["total_time"]))
        
        return suitable_drivers
    
    def driver_accept_order(self, driver_id: str, order_id: str) -> bool:
        """
        司机接单
        
        Args:
            driver_id: 司机ID
            order_id: 订单ID
            
        Returns:
            bool: 是否接单成功
        """
        if driver_id not in self.drivers:
            print(f"❌ 司机 {driver_id} 不存在")
            return False
        
        if order_id not in self.orders:
            print(f"❌ 订单 {order_id} 不存在")
            return False
        
        driver = self.drivers[driver_id]
        order = self.orders[order_id]
        
        # 检查订单状态
        if order.status != OrderStatus.PENDING:
            print(f"❌ 订单 {order_id} 状态为 {order.status.value}，无法接单")
            return False
        
        # 检查司机状态
        if driver.status != "available":
            print(f"❌ 司机 {driver.name} 当前状态为 {driver.status}，无法接单")
            return False
        
        # 检查是否在合适的司机列表中
        suitable_drivers = self.find_suitable_drivers(order)
        driver_ids = [d.id for d, _ in suitable_drivers]
        
        if driver_id not in driver_ids:
            print(f"❌ 司机 {driver.name} 不符合订单要求（车型/价格/时间等）")
            return False
        
        # 接单成功
        order.driver = driver
        order.status = OrderStatus.ACCEPTED
        order.accepted_at = datetime.now()
        driver.status = "busy"
        order.actual_price = driver.calculate_price(order.distance)
        
        # 从待接单列表中移除
        if order in self.pending_orders:
            self.pending_orders.remove(order)
        
        print(f"\n🚗 司机 {driver.name}({driver.vehicle_type.value}) 接单成功！")
        print(f"   订单ID: {order_id}")
        print(f"   乘客: {order.passenger.name}")
        print(f"   价格: {order.actual_price:.2f} 元")
        
        # 显示匹配信息
        for d, info in suitable_drivers:
            if d.id == driver_id:
                print(f"   接客时间: {info['time_to_pickup']:.1f} 分钟")
                print(f"   总行程时间: {info['total_time']:.1f} 分钟")
                break
        
        return True
    
    def complete_order(self, order_id: str):
        """完成订单"""
        if order_id not in self.orders:
            print(f"❌ 订单 {order_id} 不存在")
            return
        
        order = self.orders[order_id]
        if order.status != OrderStatus.ACCEPTED:
            print(f"❌ 订单 {order_id} 状态不正确，无法完成")
            return
        
        order.status = OrderStatus.COMPLETED
        order.completed_at = datetime.now()
        
        if order.driver:
            order.driver.status = "available"
        
        print(f"\n✅ 订单 {order_id} 已完成")
        print(f"   实际价格: {order.actual_price:.2f} 元")
    
    def get_order_info(self, order_id: str) -> Optional[Order]:
        """获取订单信息"""
        return self.orders.get(order_id)
    
    def list_pending_orders(self) -> List[Order]:
        """列出所有待接单的订单"""
        return [o for o in self.pending_orders if o.status == OrderStatus.PENDING]


def run_tests():
    """运行测试用例"""
    print("=" * 60)
    print("网约车系统测试用例")
    print("=" * 60)
    
    # 创建系统实例
    system = RideBookingSystem()
    
    # 注册司机
    print("\n【步骤1】注册司机")
    print("-" * 60)
    drivers = [
        Driver(
            id="d001",
            name="张师傅",
            location=Location(39.9042, 116.4074),  # 北京天安门附近
            vehicle_type=VehicleType.ECONOMY,
            rating=4.8,
            base_price_per_km=2.0,
            min_price=8.0
        ),
        Driver(
            id="d002",
            name="李师傅",
            location=Location(39.9142, 116.4174),  # 距离稍远
            vehicle_type=VehicleType.COMFORT,
            rating=4.9,
            base_price_per_km=2.0,
            min_price=8.0
        ),
        Driver(
            id="d003",
            name="王师傅",
            location=Location(39.9042, 116.4074),  # 就在附近
            vehicle_type=VehicleType.PREMIUM,
            rating=5.0,
            base_price_per_km=2.0,
            min_price=8.0
        ),
        Driver(
            id="d004",
            name="赵师傅",
            location=Location(39.8842, 116.3974),  # 距离较近
            vehicle_type=VehicleType.ECONOMY,
            rating=4.7,
            base_price_per_km=1.8,
            min_price=7.0
        ),
    ]
    
    for driver in drivers:
        system.register_driver(driver)
    
    # 测试用例1：基础下单（不限制车型和价格）
    print("\n\n【测试用例1】基础下单 - 不限制车型和价格")
    print("-" * 60)
    passenger1 = Passenger(
        id="p001",
        name="小王",
        location=Location(39.9042, 116.4074),
        destination=Location(39.9142, 116.4174),  # 约1.4公里
        passenger_count=1
    )
    order1 = system.place_order(
        passenger1,
        prefer_fast=True
    )
    
    print("\n可接单的司机：")
    suitable = system.find_suitable_drivers(order1)
    for driver, info in suitable[:3]:  # 显示前3个
        print(f"  - {driver.name}({driver.vehicle_type.value}): "
              f"价格{info['price']:.2f}元, "
              f"接客{info['time_to_pickup']:.1f}分钟, "
              f"总时间{info['total_time']:.1f}分钟, "
              f"评分{info['rating']:.1f}")
    
    # 测试用例2：指定车型偏好
    print("\n\n【测试用例2】指定车型偏好 - 只要舒适型")
    print("-" * 60)
    passenger2 = Passenger(
        id="p002",
        name="小李",
        location=Location(39.9042, 116.4074),
        destination=Location(39.9242, 116.4274),
        passenger_count=2
    )
    order2 = system.place_order(
        passenger2,
        preferred_vehicle_types=[VehicleType.COMFORT],
        prefer_fast=True
    )
    
    print("\n可接单的司机：")
    suitable = system.find_suitable_drivers(order2)
    if suitable:
        for driver, info in suitable:
            print(f"  - {driver.name}({driver.vehicle_type.value}): "
                  f"价格{info['price']:.2f}元, "
                  f"接客{info['time_to_pickup']:.1f}分钟")
    else:
        print("  暂无符合条件的司机")
    
    # 测试用例3：价格限制
    print("\n\n【测试用例3】价格限制 - 最高20元")
    print("-" * 60)
    passenger3 = Passenger(
        id="p003",
        name="小张",
        location=Location(39.9042, 116.4074),
        destination=Location(39.9142, 116.4174),
        passenger_count=1
    )
    order3 = system.place_order(
        passenger3,
        max_price=20.0,
        prefer_fast=False  # 优先便宜
    )
    
    print("\n可接单的司机（按价格排序）：")
    suitable = system.find_suitable_drivers(order3)
    for driver, info in suitable:
        print(f"  - {driver.name}({driver.vehicle_type.value}): "
              f"价格{info['price']:.2f}元, "
              f"接客{info['time_to_pickup']:.1f}分钟")
    
    # 测试用例4：快速接单优先
    print("\n\n【测试用例4】快速接单优先")
    print("-" * 60)
    passenger4 = Passenger(
        id="p004",
        name="小刘",
        location=Location(39.9042, 116.4074),
        destination=Location(39.9242, 116.4274),
        passenger_count=1
    )
    order4 = system.place_order(
        passenger4,
        preferred_vehicle_types=[VehicleType.ECONOMY, VehicleType.COMFORT],
        max_wait_time=5.0,  # 最多等5分钟
        prefer_fast=True
    )
    
    print("\n可接单的司机（按时间排序）：")
    suitable = system.find_suitable_drivers(order4)
    for driver, info in suitable:
        print(f"  - {driver.name}({driver.vehicle_type.value}): "
              f"价格{info['price']:.2f}元, "
              f"接客{info['time_to_pickup']:.1f}分钟, "
              f"总时间{info['total_time']:.1f}分钟")
    
    # 测试用例5：司机接单
    print("\n\n【测试用例5】司机接单流程")
    print("-" * 60)
    
    # 司机接单
    print(f"\n司机尝试接单 order1 ({order1.id})...")
    system.driver_accept_order("d001", order1.id)
    
    # 查看订单状态
    order_info = system.get_order_info(order1.id)
    if order_info:
        print(f"\n订单状态: {order_info.status.value}")
        print(f"接单司机: {order_info.driver.name if order_info.driver else '无'}")
        print(f"实际价格: {order_info.actual_price} 元" if order_info.actual_price else "")
    
    # 测试用例6：尝试接已被接的订单
    print("\n\n【测试用例6】尝试接已被接的订单")
    print("-" * 60)
    system.driver_accept_order("d002", order1.id)  # 应该失败
    
    # 测试用例7：完成订单
    print("\n\n【测试用例7】完成订单")
    print("-" * 60)
    system.complete_order(order1.id)
    order_info = system.get_order_info(order1.id)
    if order_info:
        print(f"订单状态: {order_info.status.value}")
        print(f"完成时间: {order_info.completed_at}")
        print(f"司机状态: {order_info.driver.status if order_info.driver else 'N/A'}")
    
    # 测试用例8：司机接另一个订单
    print("\n\n【测试用例8】司机接另一个订单")
    print("-" * 60)
    system.driver_accept_order("d004", order4.id)
    
    print("\n" + "=" * 60)
    print("所有测试用例执行完成！")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()

