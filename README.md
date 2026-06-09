<div align="center">

# 🛡️ WiFiGuard-CLI

**Lightweight Wi-Fi Signal Analysis & LAN Security Monitoring Engine**

**轻量级 Wi-Fi 信号分析与局域网安全监控引擎**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Cross--Platform-lightgrey)]()
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen)]()

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="english"></a>
## 🇺🇸 English

### 🎉 Project Introduction

WiFiGuard-CLI is a **privacy-first, zero-dependency** terminal security tool that transforms your Wi-Fi signal into a powerful sensing and monitoring system. Inspired by cutting-edge Wi-Fi CSI (Channel State Information) research, WiFiGuard achieves **human presence detection** and **LAN security monitoring** through pure software implementation — no additional hardware required.

**Core Value Propositions:**
- 🔒 **Privacy Protection**: No cameras, no microphones — detect presence purely through Wi-Fi signal fluctuations
- 🏠 **Smart Home Security**: Monitor unauthorized device access and anomalous network behavior
- 🚀 **Zero Dependencies**: Pure Python standard library implementation, install and run instantly
- 🖥️ **Developer-Friendly**: Rich TUI dashboard, comprehensive CLI commands, JSON/CSV export

**Differentiation Highlights:**
Unlike traditional network scanners (Nmap, Angry IP Scanner) or hardware-dependent presence sensors, WiFiGuard uniquely combines **RSSI fluctuation analysis** with **device fingerprinting** and **anomaly detection** in a single lightweight tool. It is the first open-source project to bring Wi-Fi sensing technology to pure software CLI tools.

**Inspiration Source:**
Inspired by the [espectre](https://github.com/francescopace/espectre) project on GitHub Trending — we reimagined Wi-Fi CSI-based motion detection as a cross-platform, zero-hardware software solution.

---

### ✨ Core Features

| Feature | Description | Emoji |
|---------|-------------|-------|
| **RSSI Presence Detection** | Detect human presence through Wi-Fi signal strength fluctuations | 👤 |
| **LAN Device Scanning** | Comprehensive network discovery with OS fingerprinting | 🔍 |
| **Device Fingerprinting** | MAC vendor lookup, port scanning, TTL-based OS guessing | 📱 |
| **Anomaly Detection** | Port scan detection, unusual hours alerts, new device notifications | 🚨 |
| **Interactive TUI** | Beautiful terminal dashboard with real-time monitoring | 🖥️ |
| **Continuous Monitoring** | Background monitoring with configurable intervals | ⏱️ |
| **Multi-format Export** | JSON and CSV export for further analysis | 📊 |
| **Cross-platform** | Works on Linux, macOS, and Windows | 🌐 |

---

### 🚀 Quick Start

#### Requirements
- **Python** 3.8 or higher
- **Root/Administrator privileges** (for ICMP ping and port scanning)
- Wi-Fi interface (for presence detection features)

#### Installation

```bash
# Install from PyPI (recommended)
pip install wifiguard-cli

# Or install from source
git clone https://github.com/gitstq/wifiguard-cli.git
cd wifiguard-cli
pip install -e .
```

#### Basic Usage

```bash
# Launch interactive TUI dashboard
wifiguard

# Quick network scan
wifiguard scan --quick

# Full network scan with export
wifiguard scan --output scan_results.json

# Start continuous monitoring
wifiguard monitor --interval 60

# Wi-Fi presence detection mode
wifiguard detect

# View security alerts
wifiguard alerts

# Export results to CSV
wifiguard export --output devices.csv --format csv
```

---

### 📖 Detailed Usage Guide

#### Network Scanning

```bash
# Scan specific network range
wifiguard scan --network 192.168.1.0/24

# Full scan with device fingerprinting
wifiguard scan --network 10.0.0.0/24 --output network_audit.json
```

**Sample Output:**
```
📱 192.168.1.1
   Status: online
   OS: Linux/Unix
   Vendor: TP-Link
   MAC: AC-DE-48-XX-XX-XX
   Response Time: 2.45ms
   Open Ports: 80, 443, 22
```

#### Presence Detection

```bash
# Start presence detection with custom parameters
wifiguard detect --window 50 --threshold 2.5
```

The presence detection algorithm analyzes Wi-Fi RSSI (Received Signal Strength Indicator) fluctuations. When human bodies move within the Wi-Fi coverage area, they cause multipath interference changes, resulting in detectable signal variance.

#### Continuous Monitoring

```bash
# Monitor for 1 hour with 30-second intervals
wifiguard monitor --interval 30 --duration 60
```

Monitors will automatically detect:
- 🚨 **Port Scanning**: Multiple ports accessed from single source
- 🌙 **Unusual Hours**: Activity outside configured time windows
- 📱 **New Devices**: Previously unknown devices joining the network

---

### 💡 Design Philosophy & Roadmap

**Design Principles:**
1. **Privacy by Design**: No data leaves your machine, no cloud dependencies
2. **Zero-Dependency Philosophy**: Pure Python standard library for maximum portability
3. **Unix Philosophy**: Do one thing well — Wi-Fi security monitoring

**Technical Choices:**
- **Pure Python**: Ensures cross-platform compatibility without compilation
- **Standard Library Only**: Eliminates dependency management issues
- **Modular Architecture**: Core, Scanner, TUI, and CLI are independently testable

**Future Roadmap:**
- [ ] Wi-Fi CSI data extraction on Linux (via nl80211)
- [ ] Machine learning-based device behavior classification
- [ ] Home Assistant integration
- [ ] Web dashboard (optional local server)
- [ ] Alert notifications (email, webhook, MQTT)

---

### 📦 Packaging & Deployment

#### From Source

```bash
git clone https://github.com/gitstq/wifiguard-cli.git
cd wifiguard-cli
make install      # Development install
make test         # Run test suite
make build        # Build distribution packages
```

#### Build Distribution

```bash
python -m build
# Generates: dist/wifiguard_cli-1.0.0-py3-none-any.whl
```

#### System Requirements

| OS | Minimum Version | Notes |
|----|----------------|-------|
| Linux | Kernel 4.0+ | Full feature support |
| macOS | 10.14+ | May require sudo for ping |
| Windows | 10+ | Limited Wi-Fi CSI features |

---

### 🤝 Contributing Guide

We welcome contributions! Please follow these guidelines:

1. **Fork** the repository
2. Create a **feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit** with conventional messages: `feat:`, `fix:`, `docs:`, `refactor:`
4. **Push** to your fork
5. Open a **Pull Request**

**Code Standards:**
- Follow PEP 8 style guide
- Maintain test coverage above 90%
- Document all public APIs

**Issue Reporting:**
- Use GitHub Issues for bug reports
- Include Python version and OS information
- Provide minimal reproduction steps

---

### 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🇨🇳 简体中文

### 🎉 项目介绍

WiFiGuard-CLI 是一款**隐私优先、零依赖**的终端安全工具，将您的 Wi-Fi 信号转化为强大的感知与监控系统。受前沿 Wi-Fi CSI（信道状态信息）研究启发，WiFiGuard 通过纯软件实现**人体存在检测**与**局域网安全监控**——无需任何额外硬件。

**核心价值主张：**
- 🔒 **隐私保护**：无需摄像头、无需麦克风，仅通过 Wi-Fi 信号波动检测存在
- 🏠 **智能家居安全**：监控未授权设备接入与异常网络行为
- 🚀 **零依赖**：纯 Python 标准库实现，即装即用
- 🖥️ **开发者友好**：丰富的 TUI 仪表板、完善的 CLI 命令、JSON/CSV 导出

**自研差异化亮点：**
与传统网络扫描器（Nmap、Angry IP Scanner）或依赖硬件的存在传感器不同，WiFiGuard 独特地将 **RSSI 波动分析**、**设备指纹识别**和**异常检测**整合于单一轻量级工具中。它是首个将 Wi-Fi 感知技术带入纯软件 CLI 工具的开源项目。

**灵感来源：**
受 GitHub Trending 上的 [espectre](https://github.com/francescopace/espectre) 项目启发——我们将基于 Wi-Fi CSI 的运动检测重新构想为跨平台、零硬件的软件解决方案。

---

### ✨ 核心特性

| 特性 | 描述 | 表情 |
|---------|-------------|-------|
| **RSSI 存在检测** | 通过 Wi-Fi 信号强度波动检测人体存在 | 👤 |
| **局域网设备扫描** | 全面的网络发现与操作系统指纹识别 | 🔍 |
| **设备指纹识别** | MAC 厂商查询、端口扫描、基于 TTL 的操作系统猜测 | 📱 |
| **异常检测** | 端口扫描检测、非工作时间告警、新设备通知 | 🚨 |
| **交互式 TUI** | 美观的终端仪表板，支持实时监控 | 🖥️ |
| **持续监控** | 可配置间隔的后台监控 | ⏱️ |
| **多格式导出** | JSON 和 CSV 导出，便于进一步分析 | 📊 |
| **跨平台** | 支持 Linux、macOS 和 Windows | 🌐 |

---

### 🚀 快速开始

#### 环境要求
- **Python** 3.8 或更高版本
- **Root/管理员权限**（用于 ICMP ping 和端口扫描）
- Wi-Fi 网卡（用于存在检测功能）

#### 安装

```bash
# 从 PyPI 安装（推荐）
pip install wifiguard-cli

# 或从源码安装
git clone https://github.com/gitstq/wifiguard-cli.git
cd wifiguard-cli
pip install -e .
```

#### 基本用法

```bash
# 启动交互式 TUI 仪表板
wifiguard

# 快速网络扫描
wifiguard scan --quick

# 完整网络扫描并导出
wifiguard scan --output scan_results.json

# 启动持续监控
wifiguard monitor --interval 60

# Wi-Fi 存在检测模式
wifiguard detect

# 查看安全告警
wifiguard alerts

# 导出结果为 CSV
wifiguard export --output devices.csv --format csv
```

---

### 📖 详细使用指南

#### 网络扫描

```bash
# 扫描指定网段
wifiguard scan --network 192.168.1.0/24

# 完整扫描并指纹识别
wifiguard scan --network 10.0.0.0/24 --output network_audit.json
```

**示例输出：**
```
📱 192.168.1.1
   状态: 在线
   操作系统: Linux/Unix
   厂商: TP-Link
   MAC: AC-DE-48-XX-XX-XX
   响应时间: 2.45ms
   开放端口: 80, 443, 22
```

#### 存在检测

```bash
# 使用自定义参数启动存在检测
wifiguard detect --window 50 --threshold 2.5
```

存在检测算法分析 Wi-Fi RSSI（接收信号强度指示）波动。当人体在 Wi-Fi 覆盖范围内移动时，会引起多径干扰变化，产生可检测的信号方差。

#### 持续监控

```bash
# 以 30 秒间隔监控 1 小时
wifiguard monitor --interval 30 --duration 60
```

监控器将自动检测：
- 🚨 **端口扫描**：单一来源访问多个端口
- 🌙 **异常时间**：配置时间窗口外的活动
- 📱 **新设备**：先前未知设备接入网络

---

### 💡 设计思路与迭代规划

**设计理念：**
1. **隐私优先设计**：数据不离开您的机器，无云端依赖
2. **零依赖哲学**：纯 Python 标准库，最大化可移植性
3. **Unix 哲学**：做好一件事——Wi-Fi 安全监控

**技术选型原因：**
- **纯 Python**：确保跨平台兼容性，无需编译
- **仅标准库**：消除依赖管理问题
- **模块化架构**：Core、Scanner、TUI、CLI 独立可测试

**后续功能迭代计划：**
- [ ] Linux 平台 Wi-Fi CSI 数据提取（通过 nl80211）
- [ ] 基于机器学习的设备行为分类
- [ ] Home Assistant 集成
- [ ] Web 仪表板（可选本地服务器）
- [ ] 告警通知（邮件、Webhook、MQTT）

---

### 📦 打包与部署指南

#### 源码安装

```bash
git clone https://github.com/gitstq/wifiguard-cli.git
cd wifiguard-cli
make install      # 开发模式安装
make test         # 运行测试套件
make build        # 构建分发包
```

#### 构建分发包

```bash
python -m build
# 生成: dist/wifiguard_cli-1.0.0-py3-none-any.whl
```

#### 系统要求

| 操作系统 | 最低版本 | 备注 |
|----|----------------|-------|
| Linux | Kernel 4.0+ | 完整功能支持 |
| macOS | 10.14+ | 可能需要 sudo 执行 ping |
| Windows | 10+ | Wi-Fi CSI 功能受限 |

---

### 🤝 贡献指南

欢迎贡献！请遵循以下规范：

1. **Fork** 本仓库
2. 创建**功能分支**：`git checkout -b feature/amazing-feature`
3. 使用约定式提交：**`feat:`**、`fix:`、`docs:`、`refactor:`
4. **推送**到您的 Fork
5. 发起 **Pull Request**

**代码规范：**
- 遵循 PEP 8 代码风格
- 保持测试覆盖率 90% 以上
- 为所有公共 API 编写文档

**问题反馈：**
- 使用 GitHub Issues 提交 Bug 报告
- 包含 Python 版本和操作系统信息
- 提供最小复现步骤

---

### 📄 开源协议

本项目采用 **MIT 协议** 开源——详见 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🇹🇼 繁體中文

### 🎉 專案介紹

WiFiGuard-CLI 是一款**隱私優先、零依賴**的終端安全工具，將您的 Wi-Fi 信號轉化為強大的感知與監控系統。受前沿 Wi-Fi CSI（信道狀態資訊）研究啟發，WiFiGuard 透過純軟體實現**人體存在檢測**與**區域網路安全監控**——無需任何額外硬體。

**核心價值主張：**
- 🔒 **隱私保護**：無需攝影機、無需麥克風，僅透過 Wi-Fi 訊號波動檢測存在
- 🏠 **智慧家居安全**：監控未授權裝置接入與異常網路行為
- 🚀 **零依賴**：純 Python 標準庫實現，即裝即用
- 🖥️ **開發者友善**：豐富的 TUI 儀表板、完善的 CLI 命令、JSON/CSV 匯出

**自研差異化亮點：**
與傳統網路掃描器（Nmap、Angry IP Scanner）或依賴硬體的存在感測器不同，WiFiGuard 獨特地將 **RSSI 波動分析**、**裝置指紋識別**和**異常檢測**整合於單一輕量級工具中。它是首個將 Wi-Fi 感知技術帶入純軟體 CLI 工具的開源專案。

**靈感來源：**
受 GitHub Trending 上的 [espectre](https://github.com/francescopace/espectre) 專案啟發——我們將基於 Wi-Fi CSI 的運動檢測重新構想為跨平台、零硬體的軟體解決方案。

---

### ✨ 核心特性

| 特性 | 描述 | 表情 |
|---------|-------------|-------|
| **RSSI 存在檢測** | 透過 Wi-Fi 訊號強度波動檢測人體存在 | 👤 |
| **區域網路裝置掃描** | 全面的網路發現與作業系統指紋識別 | 🔍 |
| **裝置指紋識別** | MAC 廠商查詢、連接埠掃描、基於 TTL 的作業系統猜測 | 📱 |
| **異常檢測** | 連接埠掃描檢測、非工作時間告警、新裝置通知 | 🚨 |
| **互動式 TUI** | 美觀的終端儀表板，支援即時監控 | 🖥️ |
| **持續監控** | 可配置間隔的後台監控 | ⏱️ |
| **多格式匯出** | JSON 和 CSV 匯出，便於進一步分析 | 📊 |
| **跨平台** | 支援 Linux、macOS 和 Windows | 🌐 |

---

### 🚀 快速開始

#### 環境要求
- **Python** 3.8 或更高版本
- **Root/管理員權限**（用於 ICMP ping 和連接埠掃描）
- Wi-Fi 網卡（用於存在檢測功能）

#### 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install wifiguard-cli

# 或從原始碼安裝
git clone https://github.com/gitstq/wifiguard-cli.git
cd wifiguard-cli
pip install -e .
```

#### 基本用法

```bash
# 啟動互動式 TUI 儀表板
wifiguard

# 快速網路掃描
wifiguard scan --quick

# 完整網路掃描並匯出
wifiguard scan --output scan_results.json

# 啟動持續監控
wifiguard monitor --interval 60

# Wi-Fi 存在檢測模式
wifiguard detect

# 查看安全告警
wifiguard alerts

# 匯出結果為 CSV
wifiguard export --output devices.csv --format csv
```

---

### 📖 詳細使用指南

#### 網路掃描

```bash
# 掃描指定網段
wifiguard scan --network 192.168.1.0/24

# 完整掃描並指紋識別
wifiguard scan --network 10.0.0.0/24 --output network_audit.json
```

**範例輸出：**
```
📱 192.168.1.1
   狀態: 在線
   作業系統: Linux/Unix
   廠商: TP-Link
   MAC: AC-DE-48-XX-XX-XX
   回應時間: 2.45ms
   開放連接埠: 80, 443, 22
```

#### 存在檢測

```bash
# 使用自訂參數啟動存在檢測
wifiguard detect --window 50 --threshold 2.5
```

存在檢測演算法分析 Wi-Fi RSSI（接收訊號強度指示）波動。當人體在 Wi-Fi 覆蓋範圍內移動時，會引起多徑干擾變化，產生可檢測的訊號變異數。

#### 持續監控

```bash
# 以 30 秒間隔監控 1 小時
wifiguard monitor --interval 30 --duration 60
```

監控器將自動檢測：
- 🚨 **連接埠掃描**：單一來源存取多個連接埠
- 🌙 **異常時間**：配置時間視窗外的活動
- 📱 **新裝置**：先前未知裝置接入網路

---

### 💡 設計理念與迭代規劃

**設計理念：**
1. **隱私優先設計**：資料不離開您的機器，無雲端依賴
2. **零依賴哲學**：純 Python 標準庫，最大化可移植性
3. **Unix 哲學**：做好一件事——Wi-Fi 安全監控

**技術選型原因：**
- **純 Python**：確保跨平台相容性，無需編譯
- **僅標準庫**：消除依賴管理問題
- **模組化架構**：Core、Scanner、TUI、CLI 獨立可測試

**後續功能迭代計畫：**
- [ ] Linux 平台 Wi-Fi CSI 資料提取（透過 nl80211）
- [ ] 基於機器學習的裝置行為分類
- [ ] Home Assistant 整合
- [ ] Web 儀表板（可選本地伺服器）
- [ ] 告警通知（電子郵件、Webhook、MQTT）

---

### 📦 打包與部署指南

#### 原始碼安裝

```bash
git clone https://github.com/gitstq/wifiguard-cli.git
cd wifiguard-cli
make install      # 開發模式安裝
make test         # 執行測試套件
make build        # 構建分發包
```

#### 構建分發包

```bash
python -m build
# 產生: dist/wifiguard_cli-1.0.0-py3-none-any.whl
```

#### 系統要求

| 作業系統 | 最低版本 | 備註 |
|----|----------------|-------|
| Linux | Kernel 4.0+ | 完整功能支援 |
| macOS | 10.14+ | 可能需要 sudo 執行 ping |
| Windows | 10+ | Wi-Fi CSI 功能受限 |

---

### 🤝 貢獻指南

歡迎貢獻！請遵循以下規範：

1. **Fork** 本倉庫
2. 建立**功能分支**：`git checkout -b feature/amazing-feature`
3. 使用約定式提交：**`feat:`**、`fix:`、`docs:`、`refactor:`
4. **推送**到您的 Fork
5. 發起 **Pull Request**

**程式碼規範：**
- 遵循 PEP 8 程式碼風格
- 保持測試覆蓋率 90% 以上
- 為所有公共 API 編寫文件

**問題回饋：**
- 使用 GitHub Issues 提交 Bug 報告
- 包含 Python 版本和作業系統資訊
- 提供最小復現步驟

---

### 📄 開源協議

本專案採用 **MIT 協議** 開源——詳見 [LICENSE](LICENSE) 檔案。
