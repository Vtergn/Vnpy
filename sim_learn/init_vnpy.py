"""
VeighNa 初始化模块

这个模块用于统一配置 VeighNa 的数据存储路径，确保所有脚本都使用项目目录下的数据库。

使用方法：
    在任何脚本的开头导入此模块：
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from sim_learn.init_vnpy import init_vnpy_path
    init_vnpy_path()

或者在脚本开头直接执行：
    exec(open('sim_learn/init_vnpy.py').read())
"""

import os
import sys
from pathlib import Path


def init_vnpy_path():
    """
    初始化 VeighNa 路径配置
    
    这个函数会：
    1. 切换到项目根目录
    2. 创建 .vntrader 文件夹（如果不存在）
    3. 确保数据库路径指向项目目录下的 .vntrader/database.db
    """
    # 获取项目根目录（假设脚本在 sim_learn 目录下，或者项目根目录）
    if __file__:
        # 如果是从文件导入
        script_dir = Path(__file__).parent.absolute()
        # 如果脚本在 sim_learn 目录下，则项目根目录是父目录
        if script_dir.name == "sim_learn":
            project_root = script_dir.parent
        else:
            project_root = script_dir
    else:
        # 如果是从其他方式调用，使用当前工作目录
        project_root = Path.cwd()
        # 尝试找到项目根目录（包含 .vntrader 或 vnpy 文件夹的目录）
        while project_root != project_root.parent:
            if (project_root / "vnpy").exists() or (project_root / ".vntrader").exists():
                break
            project_root = project_root.parent
    
    # 切换到项目根目录
    os.chdir(project_root)
    
    # 创建 .vntrader 文件夹（如果不存在）
    vntrader_dir = project_root / ".vntrader"
    vntrader_dir.mkdir(exist_ok=True)
    
    # 设置数据库路径（在导入 VeighNa 模块之前设置）
    # 注意：这个需要在导入 VeighNa 之前调用
    database_path = str(vntrader_dir / "database.db")
    
    return project_root, vntrader_dir, database_path


# 如果直接运行此脚本，执行初始化
if __name__ == "__main__":
    project_root, vntrader_dir, database_path = init_vnpy_path()
    print(f"项目根目录: {project_root}")
    print(f"VeighNa 配置目录: {vntrader_dir}")
    print(f"数据库路径: {database_path}")

