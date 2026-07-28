# ITeM-HM：面向OpenHarmony的GUI测试迁移增强方法

[English](./README.md) | [中文](./README_zh.md)

我们设计了ITeM的增强版本，称为 **ITeM-HM**，通过针对OpenHarmony特有特性进行优化，显著提升了迁移效果。

## 资源

- 论文：[arXiv](https://arxiv.org/abs/2607.11245)
- 原始ITeM：[ITeM](https://github.com/Vallxy/ITeM)

## 简介

**ITeM‑HM** 是一种从Android向OpenHarmony迁移GUI测试用例的增强方法。现有迁移技术在OpenHarmony上性能严重下降，根源在于其声明式UI框架（ArkUI）、基于Stage的生命周期以及面向服务的自定义控件设计，这些与Android存在根本差异。这些差异违背了Android环境下关于稳定控件层级和独立控件的假设，导致错误剪枝和低成功率。ITeM‑HM通过以下方式解决这些问题：*优化测试意图提取以泛化功能逻辑，引入功能控件组来聚合相关子控件以捕获整体服务语义，以及用边界缓存替代脆弱的控件重定位并扩展交互支持*。这种与OpenHarmony整体设计理念的对齐显著提升了迁移效果，在ATH基准测试上将成功率从26%提高到了81%。

## 快速开始

### 1. 环境准备

实现采用 **JAVA 8** 和 **Python 3.11**。运行以下命令安装方法所需的Python库：

```bash
cd ITeM-HM
pip install -r requirements.txt
```

此外还需要以下工具链：

- Appium
- Android SDK
- HarmonyOS SDK
- 一台安装有源应用的Android设备或模拟器（用于迁移）
- 一台安装有目标应用的OpenHarmony设备或模拟器（用于迁移）

### 2. 修改配置文件

根据您的环境修改以下配置文件：

- `ITeM-HM\config\app.yaml`
- `ITeM-HM\config\env.yaml`
- `ITeM-HM\gpt_client.py`

### 3. 准备数据集

将源测试用例复制到 `ITeM_Dataset\CATEGORY_TAG\FUNCTION_TAG\base\APP_TAG.json`。

### 4. 运行方法

（1）连接Android设备，在源应用上执行源测试，以记录执行轨迹。

> **main_trace.py**
>
> - 修改 `test_case` 或 `test_cases` 参数以指定源应用和功能
> - 运行 main_trace.py 获取执行轨迹

（2）生成源测试的测试意图。

> **main_generate_intentions.py**
>
> - 修改 `intention` 参数以指定源应用和功能，或使用 `intention_folder()` 处理所有轨迹
> - 运行 main_generate_intentions.py 生成测试意图

（3）连接OpenHarmony设备，在目标应用上迁移意图。

> **main_migrate_intentions.py**
>
> - 修改 `migrate` 或 `migrate_all` 参数以指定目标应用和功能
> - 运行 main_migrate_intentions.py 启动意图迁移任务

迁移后的测试用例将保存在 `assets\GPT_Guidance` 目录下。