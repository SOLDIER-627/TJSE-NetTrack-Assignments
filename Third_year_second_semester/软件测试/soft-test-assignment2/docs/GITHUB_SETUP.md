# 将本仓库推送到 GitHub（仓库名：`soft-test-assignment2`）

本目录为**独立 Git 仓库**（由 `assignment1/ass2` 复制而来），与课程大仓库无嵌套关系。

## 1. 在 GitHub 上新建空仓库

- 仓库名建议：**`soft-test-assignment2`**
- 不要勾选「用 README / .gitignore 初始化」（避免首次 push 冲突）。

## 2. 在本机执行（在仓库根目录打开 PowerShell）

```powershell
cd $env:USERPROFILE\Desktop\soft-test-assignment2
git remote add origin https://github.com/<你的用户名>/soft-test-assignment2.git
git branch -M main
git push -u origin main
```

将 `<你的用户名>` 换成你的 GitHub 账号。若使用 SSH：

```powershell
git remote add origin git@github.com:<你的用户名>/soft-test-assignment2.git
```

## 3. 组员克隆

```powershell
git clone https://github.com/<你的用户名>/soft-test-assignment2.git
cd soft-test-assignment2
```

## 4. 勿提交密钥

- 仅本地保留 `.env`（从 `.env.example` 复制）；**永远不要**把含真实 API Key 的 `.env` push 上去。
