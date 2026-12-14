# 《禾川渡口》角色基础网格与动作来源

| 素材 | 作者 / 来源 | 授权与改动 |
|---|---|---|
| player.glb | [Ara 3D Gen / TuriaArt](https://github.com/TuriaArt/3d-gen-TU) · [MakeHuman Community](https://static.makehumancommunity.org/makehuman.html) | 使用 Ara 3D Gen 的 MIT 工具，以及由 Data Collection AB、Joel Palmius、Jonas Hauquier 公布的 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 人体资源。项目自行设定体型、服装、配色和动画筛选，并对游戏用贴图降采样，以优化浏览器载入。|

保留 [Ara 3D Gen MIT 许可](./ARA-3D-GEN-MIT.txt) 和 [MakeHuman 资产声明](./MAKEHUMAN-CC0.txt)。本次沿用旧工程的人体和四段动作，另制驴首、背篓、衣饰、高髻和动作叠加。

## 角色工坊

本轮独立模型用 [工坊脚本](../角色工坊/源码/) 生成。人类头部以本页记录的头颈网格为基础，沿用游戏原有骨架定义与四段基础动作。渡口群演共享裁片、臂手和头部拓扑，按人物调整发式、头巾、笠帽、面部比例和背负物。人脸细节、旧麻和织锦的纹理由内置图像生成工具制作，[原始素材和提示文字](../角色工坊/原材/) 同目录保存。游戏与独立模型中的手指、袖口、皮肤、发束、鞋底和道具都按三维网格处理。

## 0.3.0 的阿衡

[阿衡.py](阿衡.py) 单独制作了阿衡的头颈、眼睛、眉毛、发髻和散发。初始头颈拓扑来自 MakeHuman 的 [基础网格](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj) 与 [青年体型形变](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/targets/macrodetails/asian-male-young.target)。两个文件的文件头均明确标注 CC0，发布时权利人包括 Data Collection AB、Joel Palmius 和 Jonas Hauquier。形变文件同时列有原作者 Manuel Bastioni。参见[仓库许可](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md)。

- [头坯.npz](头坯.npz) 保存本场所需的头颈片段，共 4,412 个顶点和 4,384 个四边面。保留顶点索引用于复核。游戏内另行塑形、细分和绘制肤色，运行时会眨眼、张口和改变嘴角。
- 平常运行 [重新生成素材.command](../重新生成素材.command) 直接读这份数据，不需要联网。
- 要从原始数据重新提取，按以上链接取得两个原始文件，在「制作/角色」目录用装有 NumPy 的 Python 运行 `python3 提取头坯.py base.obj asian-male-young.target`。脚本先核对两份源文件的 Git 对象摘要，再输出头坯。无需将两份外部原件放进交付包。
