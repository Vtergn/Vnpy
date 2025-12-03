"""
VeighNa 快速回测示例脚本

这个脚本演示如何使用VeighNa进行策略回测，验证策略收益。

使用前请确保：
1. 已安装VeighNa和相关依赖
2. 已下载历史数据（使用DataManager或数据服务）
3. 已了解策略的基本参数

运行方式：
    python quick_backtest.py
"""

import os
from pathlib import Path
from datetime import datetime

# 【关键】在导入 VeighNa 模块之前，切换到项目根目录
# 这样 VeighNa 就会使用项目目录下的数据库配置
script_dir = Path(__file__).parent.absolute()
os.chdir(script_dir)  # 切换到项目根目录（脚本就在根目录）

from vnpy_ctastrategy.backtesting import BacktestingEngine
from vnpy_ctastrategy.strategies.atr_rsi_strategy import AtrRsiStrategy


def main():
    """执行快速回测"""
    
    print("=" * 60)
    print("VeighNa 策略回测示例")
    print("=" * 60)
    
    # 创建回测引擎
    engine = BacktestingEngine()
    
    # 设置回测参数
    print("\n【步骤1】设置回测参数...")
    engine.set_parameters(
        vt_symbol="IF888.CFFEX",      # 合约代码（格式：代码.交易所）
        # 注意：vt_symbol格式为 "合约代码.交易所"
        # 常见交易所代码：
        # - CFFEX: 中金所（股指期货）
        # - SHFE: 上期所（铜、铝、螺纹钢等）
        # - DCE: 大商所（豆粕、玉米等）
        # - CZCE: 郑商所（白糖、棉花等）
        
        interval="1m",                 # K线周期
        # 可选：1m(1分钟)、5m(5分钟)、15m(15分钟)、1h(1小时)、d(日线)
        
        start=datetime(2019, 1, 1),     # 开始日期
        end=datetime(2019, 4, 30),     # 结束日期
        
        rate=0.3/10000,                # 手续费率（万0.3，即0.00003）
        # 不同品种手续费不同，需要根据实际情况调整
        # 股指期货通常为万0.23-0.3
        
        slippage=0.2,                  # 滑点（单位：价格跳动）
        # 滑点是指下单价格与实际成交价格的差异
        # 股指期货通常设置为0.2个点
        
        size=300,                      # 合约乘数
        # IF（沪深300股指期货）的合约乘数为300
        # 不同合约乘数不同，需要查询合约信息
        
        pricetick=0.2,                 # 价格跳动（最小变动价位）
        # IF合约的最小变动价位为0.2点
        
        capital=1_000_000,            # 初始资金（100万）
    )
    print("✓ 回测参数设置完成")
    
    # 添加策略
    print("\n【步骤2】添加策略...")
    engine.add_strategy(AtrRsiStrategy, {
        # 策略参数（可以根据需要调整）
        # 如果不设置，将使用策略的默认参数
        # "atr_length": 25,
        # "atr_ma_length": 20,
    })
    print("✓ 策略添加完成")
    
    # 加载历史数据
    print("\n【步骤3】加载历史数据...")
    print("提示：如果数据不存在，请先使用DataManager下载数据")
    engine.load_data()
    print("✓ 历史数据加载完成")
    
    # 运行回测
    print("\n【步骤4】运行回测...")
    print("正在回放历史数据，请稍候...")
    engine.run_backtesting()
    print("✓ 回测运行完成")
    
    # 计算结果
    print("\n【步骤5】计算结果...")
    df = engine.calculate_result()
    print("✓ 结果计算完成")
    
    # 计算统计指标
    print("\n【步骤6】计算统计指标...")
    engine.calculate_statistics()
    print("✓ 统计指标计算完成")
    
    # 显示图表
    print("\n【步骤7】生成图表...")
    print("正在生成回测结果图表...")
    engine.show_chart()
    print("✓ 图表生成完成")
    
    print("\n" + "=" * 60)
    print("回测完成！请查看上方的统计指标和图表。")
    print("=" * 60)
    
    # 返回结果DataFrame，方便进一步分析
    return df


if __name__ == "__main__":
    try:
        df = main()
        
        # 可选：保存结果到CSV
        # df.to_csv("backtest_result.csv")
        # print("\n结果已保存到 backtest_result.csv")
        
    except Exception as e:
        print(f"\n❌ 回测过程中出现错误：{e}")
        print("\n可能的原因：")
        print("1. 历史数据不存在，请先使用DataManager下载数据")
        print("2. 合约代码格式错误，应为 '代码.交易所' 格式")
        print("3. 策略参数设置错误")
        print("4. 日期范围超出数据范围")
        import traceback
        traceback.print_exc()

