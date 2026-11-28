# 桌面精灵 zhuomianjingling

一个用 Python 写的桌面透明像素桌宠。它会自己在桌面上走动、打瞌睡、说台词,也会根据你的系统状态和时间主动搭话。

[![Download](https://img.shields.io/badge/Download-v1.0.0-2ea44f?style=for-the-badge)](https://github.com/luzaicheng/zhuomianjingling/releases/latest/download/_V1.zip)

## 功能

- **真透明窗口**:桌宠背景完全透明,不带方框边。
- **点击穿透**:点宠物以外的区域,鼠标事件直接落到桌面上。
- **帧动画与状态机**:待机、走路、睡觉、被拖拽四种状态按权重自动切换。
- **右键菜单**:右键宠物可查看好感度、饱腹度、睡眠度,并可退出程序。
- **台词外置**:所有对白存放在 `dialogues.json`,改文字不用动代码。
- **系统感知**:深夜、整点、周五傍晚、午休、CPU 占用超过 80% 时会说不同的话。
- **养成数值**:好感度、饱腹度、睡眠度会随离线时间衰减,存档写入 `save_data.json`。

## 运行

需要 Python 3,并安装以下依赖:

```bash
pip install pygame pywin32 psutil
