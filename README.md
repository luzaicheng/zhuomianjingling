# 桌面精灵 zhuomianjingling

一个用 Python 写的桌面透明像素桌宠。它会自己在桌面上走动、打瞌睡、说台词,也会根据你的系统状态和时间主动搭话。

[![Download](https://img.shields.io/badge/Download-v2.0.1-2ea44f?style=for-the-badge)](https://github.com/luzaicheng/zhuomianjingling/releases/download/v2.0.1/zhuomianjingling_v2.0.1_win64.zip)

> 普通用户下载上面这个 zip,解压后双击 `桌面精灵V2.exe` 即可运行,无需安装 Python。压缩包内附《使用说明.txt》,写明了配 API Key、改台词和存档位置。

## 功能

- **真透明窗口**:桌宠背景完全透明,不带方框边。
- **点击穿透**:点宠物以外的区域,鼠标事件直接落到桌面上。
- **帧动画与状态机**:待机、走路、睡觉、被拖拽四种状态按权重自动切换。
- **右键菜单**:右键宠物可查看好感度、饱腹度、睡眠度,并可退出程序。
- **台词外置**:所有对白存放在 `dialogues.json`,改文字不用动代码。
- **系统感知**:深夜、整点、周五傍晚、午休、CPU 占用超过 80% 时会说不同的话。
- **养成数值**:好感度、饱腹度、睡眠度会随离线时间衰减,存档写入 `save_data.json`。

## 运行

如果你下载的是 Release 里的 zip,解压后直接双击 `桌面精灵V2.exe` 即可,不需要安装 Python。

如果你要从源码运行,需要 Python 3,并安装以下依赖(已整理在 `requirements.txt`):

```bash
pip install -r requirements.txt
```

装好后在项目根目录执行:

```bash
python main.py
```

## 自定义台词

打开 `dialogues.json`,修改 `click_quotes`(点击时说的话)或 `idle_quotes`(闲置时说的话),保存后重启程序即可生效。

## AI 聊天配置

AI 聊天功能需要你自己的 API Key,**本项目不包含任何密钥**。推荐在程序目录新建 `api_key.txt` 并填入自己的 Key,该文件已被 `.gitignore` 排除,不会被提交。

申请方式、填写步骤与费用说明见 [API配置说明.md](API配置说明.md)。

## 自己打包

如果你改了代码,想重新生成可执行程序:

```bash
pip install pyinstaller
python build.py
```

脚本会自动完成打包、复制素材、压缩三步,产物在 `dist_build/` 目录,其中 `桌面精灵_V2.zip` 就是可以上传到 Release 的文件。

## 目录结构

```
main.py            主程序入口
config.py          全局参数(窗口、物理、动画、状态机)
dialogues.json     台词配置
assets/            图片素材、字体与音效
entities/          宠物与小球实体
systems/           存档、系统监测、AI 行为、窗口追踪
ui/                右键菜单、聊天窗口、气泡、音效、粒子
core/              分层窗口与动画等底层模块
```

## 已知限制

本项目目前只支持 Windows,依赖 `win32api` 等 Win32 接口。程序窗口默认不显示在任务栏,退出请用右键菜单。
