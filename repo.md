# b1736_pre

## Repo简介

这是一个热带气旋轨迹分析和可视化项目，用于下载气象模型数据、识别热带气旋轨迹并绘制可视化图表。

**项目名称**：Tropical Cyclone Track Analyzer - 热带气旋轨迹分析器

**主要功能**：
- 下载GEFS（集合模型，包含30个模型）的气象数据
- 识别和追踪热带气旋轨迹
- 绘制"意大利面条图"（spaghetti plot），显示所有30条轨迹
- 按强度（风速）对轨迹进行着色
- 支持多个海盆区域的分析
- 支持GFS和NAVGEM模型的数据下载和处理（当前正在开发中）

**技术栈**：
- Python 3
- Matplotlib - 数据可视化
- Numpy - 数值计算
- Basemap - 地图投影
- wgrib2 - GRIB文件处理
- Perl - 数据下载脚本
- Fortran - 极值查找算法（find_extrema.F90）

**项目结构**：
- `cyclone_main.py` - 主程序入口，配置模型运行参数和区域设置
- `cyclone_finder.py` - 核心算法，用于识别和追踪热带气旋
- `cyclone_plotting.py` - 绘图功能，生成轨迹可视化图表
- `data_grabbing_functions.py` - 数据下载函数
- `GEFS_helper_functions.py` - GEFS模型辅助函数
- `GFS_helper_functions.py` - GFS模型辅助函数（数据下载）
- `NAVGEM_helper_functions.py` - NAVGEM模型辅助函数（数据下载）
- `call_fortran.py` - Fortran代码调用接口
- `find_extrema.F90` - Fortran代码，用于查找极值
- `get_GEFS.pl`, `get_GEFSA.pl`, `get_parallel.pl` - Perl脚本，用于下载数据
- `README.md` - 项目说明文档
- `Dockerfile` 和构建脚本 - Docker容器化支持

**核心算法**：
- 使用多个气象变量（风速、气压、温度、高度、涡度）来识别热带气旋
- 通过Fortran程序查找极值点
- 追踪气旋轨迹随时间的变化
- 计算风暴的最大风速

**当前状态**：
- GEFS模型数据处理和绘图功能完整
- GFS和NAVGEM模型的数据下载代码已存在，但处理和绘图功能尚未实现
- 需要扩展代码以支持任意数量的模型，每个模型指定初始日期和时间
- 需要实现GFS和NAVGEM模型的轨迹分析和绘图功能

## 题目Prompt

I have code that downloads GEFS model data, finds tropical cyclone tracks, and then plots them colored by intensity. I want to now include other models as well. In particular I want to include the GFS model and the NAVGEM model. Make the code allow any number of models and for each model specify the initial date and time of the run. Analyze the GFS and NAVGEM models (these are not ensembles so only one model each) to get tracks just like is done for GEFS with the following differences:

1. 850 mb vorticity is not available in NAVGEM and so skip that criteria for NAVGEM.

2. The wind speed for GFS and NAVGEM that is used to find the max wind of the storm will be sqrt(u^2 + v^2) where u is the 10 meter high east wind speed and v is the 10 meter high north wind speed.

For each variable that you need to download you will need the codes for variable name, levels, and mult_fact. For GFS these are

UGRD 10_m_above_ground 2.23694 (10 meter high east wind speed)
VGRD 10_m_above_ground 2.23694 (10 meter high north wind speed)
MSLET mean_sea_level 0.01 (surface pressure)
ABSV 850_mb 1.0 (850 mb vorticity)
TMP 500_mb 1.0 (500 mb temp; other levels similar)
HGT 1000_mb 1.0 (height of 1000 mb level; other levels similar)

For NAVGEM they are the same except pressure is PRMSL and the underscores are replaced with spaces in levels.

Finally, in addition to making the plot of all tracks colored by intensity make a new plot colored by model (all GEFS tracks would be the same color and then the GFS and NAVGEM tracks would have their own color). In the legend include the name of the model and the initialization time in the color of the corresponding tracks.

Do not add helper functions for the GFS and NAVGEM models. Just use the ones already there.

## PR链接

https://github.com/1935Zz/b1736_pre/pull/1
