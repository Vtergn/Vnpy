"""
数据录制脚本 - 免费获取历史数据

这个脚本通过CTP接口连接SimNow，自动录制实时行情数据到数据库。
录制一段时间后，就可以使用这些数据进行回测了。

使用方法：
1. 确保CTP接口可以正常连接
2. 运行此脚本：python record_data.py
3. 让程序运行一段时间（建议至少录制1-2天）
4. 录制完成后，就可以使用DataManager查看数据，或进行回测了
"""

from logging import INFO
from time import sleep
from vnpy.event import EventEngine, Event
from vnpy.trader.setting import SETTINGS
from vnpy.trader.engine import MainEngine, LogEngine
from vnpy.trader.object import ContractData
from vnpy.trader.constant import Exchange, Product
from vnpy.trader.event import EVENT_CONTRACT

# 导入CTP接口和数据录制模块
from vnpy_ctp import CtpGateway
from vnpy_datarecorder import DataRecorderApp, RecorderEngine
from vnpy_datarecorder.engine import EVENT_RECORDER_LOG

# 开启日志
SETTINGS["log.active"] = True
SETTINGS["log.level"] = INFO
SETTINGS["log.console"] = True

# CTP接口配置（使用你的SimNow账号）
ctp_setting = {
    "用户名": "251022",
    "密码": "Zxcvbnm3141!",
    "经纪商代码": "9999",
    "交易服务器": "182.254.243.31:30001",  # 盘中测试
    "行情服务器": "182.254.243.31:30011",  # 盘中测试
    "产品名称": "simnow_client_test",
    "授权编码": "0000000000000000",
    "柜台环境": "测试"
}

# 要录制数据的交易所（可以根据需要修改）
recording_exchanges = [
    Exchange.CFFEX,  # 中金所（股指期货）
    # Exchange.SHFE,  # 上期所（铜、铝、螺纹钢等）
    # Exchange.DCE,   # 大商所（豆粕、玉米等）
    # Exchange.CZCE,  # 郑商所（白糖、棉花等）
]

# 要录制数据的品种类型
recording_products = [
    Product.FUTURES,  # 期货
    # Product.OPTION,  # 期权
]


def run_recorder():
    """运行数据录制程序"""
    print("=" * 60)
    print("VeighNa 数据录制程序")
    print("=" * 60)
    print("\n【功能说明】")
    print("1. 连接CTP接口获取实时行情")
    print("2. 自动录制Tick和K线数据到数据库")
    print("3. 录制完成后可用于回测")
    print("\n【注意事项】")
    print("- 建议在交易时段运行（9:00-15:00，21:00-02:30）")
    print("- 至少录制1-2天数据才能进行有效回测")
    print("- 可以后台运行，不影响其他操作")
    print("=" * 60 + "\n")

    # 创建引擎
    event_engine = EventEngine()
    main_engine = MainEngine(event_engine)

    # 添加CTP接口
    main_engine.add_gateway(CtpGateway)

    # 添加数据录制模块
    recorder_engine: RecorderEngine = main_engine.add_app(DataRecorderApp)

    # 定义合约订阅函数
    def subscribe_data(event: Event) -> None:
        """当收到合约信息时，自动订阅符合条件的合约"""
        contract: ContractData = event.data

        # 检查合约是否符合录制条件
        if (
            contract.exchange in recording_exchanges
            and contract.product in recording_products
        ):
            # 添加录制任务
            recorder_engine.add_tick_recording(contract.vt_symbol)  # 录制Tick
            recorder_engine.add_bar_recording(contract.vt_symbol)   # 录制K线
            print(f"✓ 已添加录制任务：{contract.vt_symbol}")

    # 注册合约事件
    event_engine.register(EVENT_CONTRACT, subscribe_data)

    # 设置日志输出
    log_engine = main_engine.get_engine("log")

    def print_log(event: Event) -> None:
        """输出录制日志"""
        log_engine.logger.log(INFO, event.data)

    event_engine.register(EVENT_RECORDER_LOG, print_log)

    # 连接CTP接口
    print("正在连接CTP接口...")
    try:
        main_engine.connect(ctp_setting, CtpGateway.default_name)
        print("✓ CTP接口连接成功！")
    except Exception as e:
        print(f"❌ CTP接口连接失败：{e}")
        print("\n请检查：")
        print("1. 用户名和密码是否正确")
        print("2. 网络连接是否正常")
        print("3. SimNow服务器是否可用")
        return

    # 等待合约信息加载（CTP连接后需要一段时间）
    print("\n等待合约信息加载（约30秒）...")
    sleep(30)

    print("\n" + "=" * 60)
    print("数据录制已启动！")
    print("=" * 60)
    print("\n【提示】")
    print("- 程序正在后台录制数据")
    print("- 可以最小化窗口，不影响录制")
    print("- 建议至少录制1-2个交易日")
    print("- 按 Ctrl+C 或关闭窗口可以停止录制")
    print("\n" + "=" * 60 + "\n")

    try:
        # 保持程序运行
        while True:
            sleep(1)
    except KeyboardInterrupt:
        print("\n\n正在安全退出...")
        main_engine.close()
        print("✓ 数据录制已停止，数据已保存到数据库")


if __name__ == "__main__":
    run_recorder()

