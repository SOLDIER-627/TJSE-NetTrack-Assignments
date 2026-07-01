# Foundry 安装指南

## 方法 1: 使用批处理脚本（推荐）
1. 右键点击 `install_foundry.bat`
2. 选择 "以管理员身份运行"
3. 按照提示完成安装

## 方法 2: 手动安装（如果脚本失败）
### 步骤 A: 打开管理员权限的 PowerShell
1. 按 `Win + X` 键
2. 选择 "Windows PowerShell (管理员)"
3. 或者搜索 "PowerShell"，右键选择 "以管理员身份运行"

### 步骤 B: 运行安装命令
在 PowerShell 中运行：
```powershell
irm https://foundry.paradigm.xyz | iex
```

### 步骤 C: 按提示安装
1. 如果询问是否继续，输入 `Y` 或按回车
2. 等待安装完成

### 步骤 D: 安装组件
安装完成后，运行：
```powershell
foundryup
```

### 步骤 E: 验证安装
```powershell
anvil --version
```

## 如果遇到网络问题
如果下载失败，可以尝试：
1. 检查网络连接
2. 使用 VPN
3. 或者使用手机热点

## 安装成功后的下一步
1. 重启你的命令行终端
2. 进入项目目录：`cd C:\Users\29845\else\Desktop\blockchain\VACP`
3. 运行：`anvil --version` 验证安装

## 常见问题
**问题**: "无法识别的命令"
**解决**: 重启终端或重新打开 CMD

**问题**: "权限被拒绝"
**解决**: 确保以管理员身份运行 PowerShell

**问题**: 网络超时
**解决**: 检查网络连接或尝试使用 VPN