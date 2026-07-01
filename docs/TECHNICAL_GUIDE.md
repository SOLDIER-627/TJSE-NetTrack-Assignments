# 技术说明与维护指南

这份文档说明当前作业合集仓库的目录设计、submodule 机制和后续维护方式。

## 1. 当前结构

仓库根目录按照四个学期组织：

```text
Second_year_first_semester/
Second_year_second_semester/
Third_year_first_semester/
Third_year_second_semester/
```

课程内容分为两类：

| 类型 | 说明 |
| --- | --- |
| 本地目录 | 轻量课程资料直接保留在总仓库中 |
| submodule | 内容较多或适合独立维护的课程/项目拆分为独立仓库 |

## 2. 当前 submodule

| 本仓库位置 | 独立仓库 |
| --- | --- |
| `Second_year_second_semester/操作系统` | `TJSE-Operating-Systems-Coursework` |
| `Second_year_second_semester/人工智能导论` | `TJSE-Intro-to-AI-Coursework` |
| `Second_year_second_semester/用户交互技术` | `TJSE-HCI` |
| `Second_year_second_semester/期末复习资料` | `TJSE-Sophomore-Spring-Final-Review` |
| `Third_year_first_semester/分布式系统` | `TJSE-Distributed-Systems-Coursework` |
| `Third_year_first_semester/微服务架构/TJSE-Microservices-CourseProject` | `TJSE-Microservices-CourseProject` |
| `Third_year_first_semester/微服务架构/TJSE-Microservices-Personal-Project` | `TJSE-Microservices-Personal-Project` |
| `Third_year_first_semester/统计分析与建模` | `TJSE-Statistical-Analysis-and-Modeling-Coursework` |
| `Third_year_second_semester/大型数据库系统管理` | `TJSE-Advanced-Database-Systems-Coursework` |
| `Third_year_second_semester/信息安全基础` | `TJSE-Information-Security-Coursework` |
| `Third_year_second_semester/专业方向综合项目` | `TJSE-Professional-Project-AITutor` |

## 3. 克隆方式

只浏览 GitHub 页面时，直接点击目录即可。需要完整克隆主仓库与所有 submodule 时：

```bash
git clone --recurse-submodules <repo-url>
```

如果已经普通克隆主仓库：

```bash
git submodule update --init --recursive
```

## 4. 新增 submodule

```bash
git submodule add git@github.com:SOLDIER-627/<repo>.git <path>
git add .gitmodules <path>
```

## 5. README 维护规则

- 根 README 负责总导航和 submodule 总表。
- 学期 README 负责课程列表，并标注本地目录或 submodule。
- 普通课程目录可以保留课程 README。
- submodule 目录的详细 README 由对应独立仓库维护。

## 6. 提交前检查

```bash
git status
git submodule status
find . -path './.git' -prune -o -type f -size +100M -print
```
