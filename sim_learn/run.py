import os
import sys
from pathlib import Path
from time import sleep

# 【关键】在导入 VeighNa 模块之前，设置工作目录和创建 .vntrader 文件夹
# 这样 VeighNa 就会使用项目目录作为 trader 目录
script_dir = Path(__file__).parent.absolute()
project_root = script_dir.parent  # 项目根目录

# 切换到项目根目录
os.chdir(project_root)

# 在项目根目录创建 .vntrader 文件夹（如果不存在）
vntrader_dir = project_root / ".vntrader"
vntrader_dir.mkdir(exist_ok=True)

# 现在导入 VeighNa 模块（此时 TRADER_DIR 会使用项目根目录）
from vnpy.event import EventEngine, Event
from vnpy.trader.engine import MainEngine
from vnpy.trader.ui import MainWindow, create_qapp
from vnpy.trader.object import ContractData
from vnpy.trader.constant import Exchange, Product
from vnpy.trader.event import EVENT_CONTRACT
from vnpy.trader.utility import TRADER_DIR
from vnpy.trader.setting import SETTINGS

# 导入核心模块
from vnpy_ctp import CtpGateway            # CTP 接口
from vnpy_ctastrategy import CtaStrategyApp # CTA 策略
from vnpy_ctabacktester import CtaBacktesterApp # 回测
from vnpy_datamanager import DataManagerApp     # 数据管理
from vnpy_datarecorder import DataRecorderApp   # 数据录制

def main():
    # 0. 【数据存储配置】
    # 数据将保存在项目根目录下的 .vntrader/database.db
    # 使用绝对路径确保路径正确
    database_path = str(vntrader_dir.absolute() / "database.db")
    SETTINGS["database.database"] = database_path
    
    print("-" * 50)
    print(">>> VeighNa 数据存储配置")
    print(f">>> 项目根目录: {project_root.absolute()}")
    print(f">>> 数据库文件: {database_path}")
    print(f">>> 提示: 录制的数据会自动保存，未来回测时会自动调用")
    print("-" * 50)
    
    # 1. 创建 Qt 应用
    qapp = create_qapp()

    # 2. 创建事件引擎和主引擎
    event_engine = EventEngine()
    main_engine = MainEngine(event_engine)

    # 3. 添加网关 (CTP)
    main_engine.add_gateway(CtpGateway)

    # 4. 添加应用模块
    main_engine.add_app(CtaStrategyApp)
    main_engine.add_app(CtaBacktesterApp)
    main_engine.add_app(DataManagerApp)
    recorder_engine = main_engine.add_app(DataRecorderApp)
    
    # ---------------------------------------------------------
    # 5. 【关键修改】配置自动录制范围 (适配今晚 21:00 测试)
    # ---------------------------------------------------------
    recording_exchanges = [
        # Exchange.CFFEX,  # 中金所（股指/国债）：晚上不开盘，今晚测试时保持注释！
        Exchange.SHFE,     # 上期所（螺纹钢、白银、黄金）：晚上 21:00 开盘
        Exchange.DCE,      # 大商所（铁矿石、豆粕）：晚上 21:00 开盘
        Exchange.CZCE,     # 郑商所（棉花、甲醇）：晚上 21:00 开盘
        Exchange.INE,      # 能源中心（原油）：晚上 21:00 开盘
    ]
    
    recording_products = [
        Product.FUTURES,   # 只录制期货
    ]
    
    # 定义自动录制逻辑
    contract_count = {"total": 0, "recorded": 0}
    
    def auto_record_data(event: Event) -> None:
        """收到合约信息推送时，自动筛选并添加录制任务"""
        contract: ContractData = event.data
        contract_count["total"] += 1
        
        if (contract.exchange in recording_exchanges and 
            contract.product in recording_products):
            
            # 录制 Tick (实盘最重要的数据) 和 K线
            recorder_engine.add_tick_recording(contract.vt_symbol)
            recorder_engine.add_bar_recording(contract.vt_symbol)
            
            contract_count["recorded"] += 1
            # 为了防止刷屏，每添加10个打印一次，或者打印特定品种
            if contract_count["recorded"] % 10 == 0:
                print(f"✓ 已累计添加 {contract_count['recorded']} 个录制任务 (最新: {contract.vt_symbol})")

    # 注册事件监听
    event_engine.register(EVENT_CONTRACT, auto_record_data)

    # ---------------------------------------------------------
    # 6. 【关键修改】CTP 连接配置 (SimNow 第一套环境)
    # ---------------------------------------------------------
    ctp_setting = {
        "用户名": "251022",             # 您的账号
        "密码": "Zxcvbnm3141!",         # 您的密码
        "经纪商代码": "9999",           # SimNow 固定
        "交易服务器": "182.254.243.31:30001", # 第一套环境 (交易日开放)
        "行情服务器": "182.254.243.31:30011", # 第一套环境 (交易日开放)
        "产品名称": "simnow_client_test",
        "授权编码": "0000000000000000"
    }

    # 7. 执行连接
    print("-" * 50)
    print(">>> 正在启动 VeighNa Trader...")
    print(f">>> 当前配置录制的交易所: {[ex.value for ex in recording_exchanges]}")
    print(">>> 注意：请确保在 交易时间 (09:00-15:00 或 21:00-02:30) 运行")
    print("-" * 50)

    # 连接 CTP
    main_engine.connect(ctp_setting, "CTP")

    # 8. 启动 UI
    main_window = MainWindow(main_engine, event_engine)
    main_window.showMaximized()
    
    qapp.exec()

if __name__ == "__main__":
    main()