# ITeM-HM: Harmony Knowledge Enhanced GUI Test Migration Approach ITeM

[English](./README.md) | [中文](./README_zh.md)

We design an enhanced version of ITeM, referred to as **ITeM-HM**, which significantly improves migration effectiveness by addressing OpenHarmony-specific characteristics.

## Resources

- Paper: [arXiv](https://arxiv.org/abs/2607.11245)
- ITeM: [ITeM](https://github.com/Vallxy/ITeM)

## Introduction

**ITeM‑HM** is an enhanced approach for migrating GUI test cases from Android to OpenHarmony. Existing migration techniques suffer from severe performance drops on OpenHarmony due to fundamental differences in its declarative UI framework (ArkUI), Stage‑based lifecycle, and service‑oriented custom widget design. These differences violate Android‑centric assumptions about stable hierarchies and isolated widgets, leading to erroneous pruning and low success rates. ITeM‑HM addresses these issues by *refining test intention extraction to generalize functional logic, introducing functional widget groups that aggregate related child widgets to capture holistic service semantics, and replacing fragile widget relocation with bounds caching while extending interaction support*. This alignment with OpenHarmony’s holistic design philosophy significantly improves migration effectiveness, raising success rates from 26% to 81% on the ATH Benchmark.

## Quick Start

### 1. Environment Preparation

JAVA 8 and Python 3.11 are used for the implementation. Run the following commands to install the Python libraries required by the approach:

```bash
cd ITeM-HM
pip install -r requirements.txt
```

The following toolchain are required as well:

- Appium
- Android SDK
- HarmonnyOS SDK
- An Android device or emulator installed with the source applications for migration
- A OpenHarmony device or emulator installed with the target applications for migration

### 2. Modify the Configuration Files

Modify the following configuration files to match your environment:

- `ITeM-HM\config\app.yaml`
- `ITeM-HM\config\env.yaml`
- `ITeM-HM\gpt_client.py`

### 3. Modify the Dataset

Copy the source test case to `ITeM_Dataset\CATEGORY_TAG\FUNCTION_TAG\base\APP_TAG.json`.

### 4. Run the Approach

(1) Connect to the Android device and execute the source test on the source app to get the record the trace.

> **main_trace.py**
>
> - Change the parameters of `test_case` or `test_cases` to specify the source app and the functionality
> - Run main_trace.py to get the execution trace

(2) Generate the test intentions of the source test.

> **main_generate_intentions.py**
>
> - Change the parameters of `intention` to specify the source app and the functionality or use `intention_folder()` to process all the traces
> - Run main_generate_intentions.py to generate the test intentions

(3) Connect to the OpenHarmony device and migrate the intentions on the target app.

> **main_migrate_intentions.py**
>
> - Change the parameters of `migrate` or `migrate_all` to specify the target app and the functionality
> - Run main_migrate_intentions.py to start the intention migration tasks

The migrated test cases will be saved in `assets\GPT_Guidance`.