# 鹿角骰馆 · Antler Dice

在 Minecraft Java 版 26.2 里与朋友对坐掷骰，或和电脑对弈。转动视角摇杯，右键选择落在桌面的骰子，决定继续掷还是收分。先得 4000 分获胜。

## 安装

1. 将 [数据包](Antler-26.2.zip) 放入存档的 `datapacks` 文件夹。
2. 每位玩家将 [资源包](Antler-26.2-Resources.zip) 放入 `resourcepacks` 并启用。两个 ZIP 都无需解压。
3. 管理员在主世界平地面朝北，执行 `/reload` 和 `/function tavern:create`。每个存档共用一桌，重新创建会重置对局。移除时使用 `/function tavern:remove`。

空手右键椅子入座。先入座的人可在设置中选择双人或人机、经典或道具模式。道具模式下，右键桌角的背包，转向右侧展架选装备。每人最多两件，合计不超过 5 点。

- [完整操作与计分规则](使用说明.txt)
- [30 件道具图鉴](道具图鉴.txt)
- [可编辑的 Blockbench 模型](Antler-Blockbench.zip)

## 构建

在仓库根目录用 Python 3.10 或更高版本运行 `python tavern.py`，仅依赖标准库。`antler_models.py` 生成模型与贴图，`relics.py` 定义道具。打包结果在 `成品/鹿角骰馆/`，测试数据包在 `antler-tests/`。

如需运行服务端测试，请自行准备官方 Java 版 26.2 服务端及适配的 Java 运行环境。`antler-test.ps1` 使用本地 Windows 路径，运行前请按实际位置调整 Python 与 Java 路径。
