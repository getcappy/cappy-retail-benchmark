# 从零运行 Cappy Retail Benchmark

[English](RUN.md) · [中文首页](README_CN.md)

## 推荐使用 Docker Compose

一键运行使用 Cappy 26.6.1 和 Apache Doris 4.1.5。只需核对已发布成绩时，运行 `python3 scripts/reference_results.py` 即可。详见[运行环境](METHODOLOGY_CN.md#运行环境)。

使用 Bash 和带 Compose v2 或更新版本的 Docker，支持 Linux ARM64 和 x86-64 容器。建议为 Docker 分配 10 GiB 内存，预留 15 GB 磁盘。首次需要联网下载镜像、Cappy、依赖和两份数据。

[Compose 配置](compose.yaml)将 Doris 容器内存上限设为 8 GiB。Doris 后端进程使用可见内存的 60%，其余空间留给前端进程和其他开销。一键运行的临时库将每条查询的流水线并行度设为 1，并允许中间结果溢写到磁盘。每组可同时作答四题。手动连接已有数据库时，脚本不会修改服务端的全局设置。

在仓库根目录的本地 `.env` 或终端环境变量中设置密钥。两种配置都由 DeepSeek Flash 作答。根据评审模型选择一条命令即可。

| 评审模型 | 环境变量 | 命令 |
|---|---|---|
| Kimi K3.2 Flash（参考配置） | `DEEPSEEK_API_KEY` 和有 Kimi Coding Responses 权限的 `KIMI_API_KEY` | `bash run.sh --full` |
| DeepSeek Flash | 仅 `DEEPSEEK_API_KEY` | `bash run.sh --full --judge-model deepseek-flash` |

主集的 100 道题各在表结构组和语义组作答一次，共 200 份答卷。新题的 20 道题各在表结构组、语义组和示例组作答一次，共 60 份。两种配置每次都生成 260 份答卷并评分，均会产生模型费用。若选择 DeepSeek 评审，应与 Kimi 的判定分开报告。报告和逐题记录会标明实际评审模型。

**查看结果。** 在终端打印的 `runs/compose/<批次>/` 打开 `report.md`，点击项目链接查看对应的 `summary.json`。用 `scores.csv` 检查每道题的判定和理由。原始会话和请求也在批次目录内，分享前请单独检查。每次启动会创建新批次，重新运行会重新计费。

**检查脚本。** [run.sh](run.sh) 控制[同一个 Compose 项目](compose.yaml)内的两个容器 `doris` 和 `cappy`。Cappy 和评测脚本在第二个容器中用不同的系统用户运行。两个容器通过共享的回环网络通信。每批次使用独立的 Compose 项目，宿主机端口由 Docker 临时分配，仅绑定到 127.0.0.1。[容器入口](scripts/compose_benchmark.py) 自动创建临时账号、配置模型、校验可读上下文和汇总结果。退出时移除本批次容器与临时数据库，保留报告和下载缓存。想保留可交互的 Cappy 实例或按运行 ID 续跑，请走下面的手动流程。

**数据版本。** 从 Kaggle v8 导入时，脚本将商品维表从 2,233 个商品补到 2,517 个，核实 25 张表的行数和控制总额，并检查 FactSales 和 FactOnlineSales 中每一行都能关联到商品。

**下载受限时。** 脚本优先用宿主机 curl 获取 Kaggle 数据，速度过低会换官方地址。若没有 curl 或两个地址都失败，容器会自行下载。也可将[清单](fixtures/doris_data.json)指定的原始 ZIP 放入 `runs/setup-cache/`，文件名为 `contoso-v8.zip` 和 `DimProduct.zip`。支持缓存官方 `cappy-26.6.1-linux-arm64.tar.gz` 或 `cappy-26.6.1-linux-x64.tar.gz`。有 `runs/setup-cache/wheels/` 时只从该目录安装 Python 3.11 对应 Linux 架构的 wheel，请确保依赖齐全。脚本仍会校验哈希。

## 手动安装与运行

以下步骤适合需要保留数据库或单独运行测试组的用户。手动流程需要 Python 3.11、[uv](https://docs.astral.sh/uv/)、Docker Compose v2、本机 Cappy 和可用的模型额度。

## 1. 安装依赖

```bash
uv sync --locked
```

## 2. 准备本机 Apache Doris

启动 Docker，至少预留 10 GB 磁盘，并为数据库容器分配 8 GiB 内存及额外的虚拟机开销。手动部署时，[compose.yaml](compose.yaml) 默认将 SQL 和数据导入端口分别映射到本机的 19030 和 18040。可直接修改 `ports` 中的默认值，或在运行 setup 前设置 `DORIS_SQL_HOST_PORT` 和 `DORIS_LOAD_HOST_PORT`。导入脚本会自动读取实际映射。

```bash
uv run --frozen python scripts/reproduce.py setup
uv run --frozen python scripts/reproduce.py verify
```

首次运行会下载[两份固定数据](fixtures/doris_data.json)，创建本机专用容器，补齐商品维表并生成只读凭据 `runs/doris.env`。预期 25 张表、34,326,475 行、2,517 个商品，且汇总校验通过。下载受限时见[缓存路径](RUN.md#prepare-a-local-database)。已有同版数据可跳过 setup，在本地 `.env` 填写只读的 `DORIS_*` 参数。环境变量优先于 `runs/doris.env`，后者优先于 `.env`。

## 3. 部署 Cappy 并配置作答模型

1. 按 [Cappy 手动安装指南](https://getcappy.ai/docs/deployment#manual-installation)下载对应平台的发行包、校验并解压。在 **Cappy 解压目录**执行 `./bin/cappy start --daemon`。本例假定 Cappy 原生运行在 Docker 宿主机上，可以访问 127.0.0.1:19030。
2. 打开 [localhost:5005](http://localhost:5005)，完成首次配置。使用有权创建项目的专用测试账号。组织管理员在左下角账户菜单打开「组织 → LLM 配置 → 模型供应商 → 添加连接」，选择 DeepSeek，填入自己的供应商 API Key，启用 `deepseek-flash` 并保存。确认对话框可选择此模型。作答请求由 Cappy 发送。
3. 回到 **Benchmark 仓库**，运行下面的授权工具。在同一台电脑上打开终端显示的本地链接，确认账号并授权。工具仅监听本机回调，五分钟超时。会话文件保存在 `runs/cappy-auth.json`，再次授权会更新该文件。若已设置 `CAPPY_TOKEN`，运行器会优先使用该会话令牌。

```bash
uv run --frozen python scripts/cappy_login.py
```

工具使用 Cappy 的本地 CLI 授权接口和项目 API。若当前版本没有 `/cli-login`，可用兼容客户端已生成的会话文件并在 init 和 run 时指定 `--auth-file PATH`。组织 API Key 和模型供应商密钥均不能作为会话令牌。使用其他端口时给登录工具传 `--port PORT`，给 init 和 run 传 `--url http://localhost:PORT`。

## 4. 配置评审模型

在根目录本地 `.env` 中设置 `KIMI_API_KEY`，使用有权访问 Kimi Coding Responses 的凭据。默认评审为 `k3.2-flash`。也可以设置 `DEEPSEEK_API_KEY`，并在 run 后追加 `--judge-model deepseek-flash`。更换评审后应单列成绩。密钥变量见 [.env.example](.env.example)，使用自动配置的数据库时无需复制其中的连接占位值。不要提交 `.env`、`runs/` 或授权链接。

## 5. 先做单题验证

`init` 会写入对应的 [`agent.md`](contexts/README_CN.md)，其中包含五组共用的 5 条评测指令。Cappy 26.6.1 已内置通用分析规则和 Doris 方言指引，无需再把这些规则复制进项目。

```bash
uv run --frozen python scripts/reproduce.py init cappy_schema_only --name retail-main-raw
uv run --frozen python scripts/reproduce.py init cappy --name retail-main-sem
uv run --frozen python scripts/reproduce.py run main100 cappy_schema_only --ids 29 --run-id smoke-raw
uv run --frozen python scripts/reproduce.py run main100 cappy --ids 29 --run-id smoke-sem
```

init 新建项目，写入只读数据库配置、共享表和[所选项目资料](contexts/)，校验文件后保存项目选择。名称冲突时选择新名称。run 会临时关闭账号记忆并在结束时恢复。作答和评审均会产生费用，评审服务会收到题面、参考 SQL、结果证据和可见回答。查看 `runs/smoke-sem/summary.json`、`cappy/q29.json` 和 `scoring/cappy/q29.json`（后两者也在该运行目录中）。重新生成允许波动，可与[归档答卷](evidence/main100/q29.json)逐项对照。

## 6. 运行完整实验

先为全量测试新建干净项目。一次运行一个条件，ICL 使用独立项目。复用已有配置名时，最近一次 init 会更新该配置默认项目。下列流程共 260 份计分答卷，先确认费用预算。

```bash
uv run --frozen python scripts/reproduce.py init cappy_schema_only --name full-main-raw
uv run --frozen python scripts/reproduce.py init cappy --name full-main-sem
uv run --frozen python scripts/reproduce.py run main100 cappy_schema_only --workers 4
uv run --frozen python scripts/reproduce.py run main100 cappy --workers 4
uv run --frozen python scripts/reproduce.py init cappy_schema_only --name full-icl-raw
uv run --frozen python scripts/reproduce.py init cappy_semantic --name full-icl-sem
uv run --frozen python scripts/reproduce.py init cappy_question_sql_pairs --name full-icl-pairs
uv run --frozen python scripts/reproduce.py run icl20 all --workers 4
```

`cappy_semantic` 指向与主集相同的语义文件。每个条件都有独立运行 ID。评审接口错误可用同一 ID 和相同参数续跑。Cappy 响应流中断且确认完全无交付时，采集器自动补跑一次，只保留最终一份计分记录。若仍失败，汇总会报告缺失判定。已交付的错误答案和 SQL 执行失败均不重答。
