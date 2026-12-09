# 暑期实训：可信证书存证系统

[![CI](https://github.com/Puss-M/certificate-evidence-system/actions/workflows/ci.yml/badge.svg)](https://github.com/Puss-M/certificate-evidence-system/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.139-009688.svg?logo=fastapi)](backend/requirements.txt)
[![Vue 3](https://img.shields.io/badge/Vue-3-4FC08D.svg?logo=vuedotjs)](frontend/package.json)

本仓库用于完成暑期实训创新项目 1：基于区块链的实训证书与学业证明存证系统。当前定位为：

> 证书生命周期管理系统 + 哈希存证验真系统。

主线闭环包括模板配置、Excel 导入、证书 PDF 与二维码生成、SHA-256 哈希、本地哈希链或测试链存证、扫码验真、撤销补发和审计日志。DID/VC、Merkle Root、多机构协同和可信简历属于后续扩展，不阻塞当前交付。

## 一分钟看懂验真闭环

证书的 PDF 字节没有变化，撤销之后还应通过吗？**不应通过**。下面的可执行演示用同一份 PDF 判断“内容是否一致”和“凭证现在是否有效”两个不同的问题。

在新建并激活的 Python 3.12 虚拟环境中，从仓库根目录运行：

```sh
python -m pip install -r backend/requirements.txt httpx==0.28.1 pytest==9.1.1
python -m pytest backend/tests/test_portfolio_lifecycle.py -q -s
```

演示用虚构学生创建批次并签发一份临时 PDF，分别按编号和原文件验真（PASS），改动副本（HASH_MISMATCH），撤销原证书，再用原编号和未改动的原 PDF 验真（REVOKED）。重复撤销须返回 409。任一结果不符，测试即失败。

这条路径实际调用进程内 FastAPI 路由和 PDF 生成器；使用测试专用身份、内存 SQLite、临时目录和本地回执，不写生产数据库、不连链，也不证明生产身份或公链可信性。

## 当前工程

```text
backend/                 FastAPI 后端、数据库模型、证书与验真服务、自动化测试
frontend/                Vue 3 管理员端
docs/                    原始材料、提交模板、填写稿、项目规划和协作记录
scripts/                 项目辅助脚本
outputs/、logs/          本地生成物和运行日志，不提交 Git
```

后端已覆盖管理员端主要接口、证书生成、本地哈希链回执、公共验真和学生证书查询；前端已完成管理员端、学生证书中心和公共验真页面。学生端当前通过 `student_no` 参数识别模拟学生，只能按演示版能力说明；正式登录和 token 身份隔离仍是待完成项。

## 快速开始

后端启动、建表、迁移和测试命令见 [`backend/README.md`](backend/README.md)。前端安装、开发和构建命令见 [`frontend/README.md`](frontend/README.md)。

常用验证命令：

```powershell
& 'D:\Anaconda3\envs\datacompenv\python.exe' -m pytest backend/tests -q
npm --prefix frontend run build
```

## 文档入口

- [`AGENTS.md`](AGENTS.md)：项目协作规则、开发边界和验收口径。
- [`docs/项目规划/开发目标收束.md`](docs/项目规划/开发目标收束.md)：范围、风险、里程碑和验收标准。
- [`docs/项目规划/目录说明.md`](docs/项目规划/目录说明.md)：完整目录索引和文件归档规则。
- `docs/提交内容/`：课程提交文档的当前填写稿。
- [`docs/协作管理/接口规范.md`](docs/协作管理/接口规范.md)：前后端接口和字段契约。
- [`docs/协作管理/演示验收脚本.md`](docs/协作管理/演示验收脚本.md)：固定演示流程和异常用例。

## 当前优先级

1. 先完成发证、下载、扫码、验真和撤销闭环。
2. 优先使用 SHA-256 + 本地哈希链保证稳定演示。
3. 确保证书编号、PDF、二维码、哈希、回执和状态可互相追踪。
4. 提高项必须通过独立适配层接入，不扩大主线范围。

