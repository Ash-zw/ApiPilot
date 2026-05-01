# ApiPilot 接口自动化测试框架

ApiPilot 是一个基于 `Python + Pytest + Requests + Allure` 的接口自动化测试框架项目，面向接口回归测试、冒烟测试和持续集成场景。项目内置本地 Mock API 服务，下载后无需依赖真实后端即可直接运行示例用例，适合作为测试开发练习项目、简历项目或团队接口自动化框架雏形。

## 项目目标

- 统一封装 HTTP 请求，降低用例重复代码
- 使用 YAML 管理测试数据，实现数据和测试逻辑分离
- 支持 `dev / test / pre / prod` 多环境切换
- 支持 Token 自动获取、缓存和请求头注入
- 支持 JSONPath 断言、状态码断言和响应耗时断言
- 自动记录请求地址、请求参数、响应结果和执行耗时
- 集成 Allure，生成结构化测试报告
- 提供 GitHub Actions 配置，支持 CI 自动执行

## 技术栈

| 类型 | 技术 |
| --- | --- |
| 编程语言 | Python 3.12 |
| 测试框架 | Pytest |
| HTTP 客户端 | Requests |
| 测试数据 | YAML |
| 断言增强 | jsonpath-ng |
| 测试报告 | Allure |
| 日志 | logging |
| 数据库扩展 | PyMySQL |
| 持续集成 | GitHub Actions |

## 项目结构

```text
ApiPilot/
├── common/
│   ├── assert_util.py       # 通用断言封装
│   ├── config.py            # 多环境配置读取
│   ├── context.py           # 变量缓存、提取和替换
│   ├── db_util.py           # 数据库操作工具
│   ├── logger.py            # 日志封装
│   ├── path_util.py         # 项目路径工具
│   ├── request_client.py    # HTTP 请求客户端封装
│   ├── token_manager.py     # Token 获取和缓存
│   └── yaml_util.py         # YAML 文件读取
├── config/
│   ├── config.yaml          # 环境配置
│   └── headers.yaml         # 公共请求头配置
├── data/
│   ├── login.yaml           # 登录模块测试数据
│   ├── order.yaml           # 订单模块测试数据
│   └── user.yaml            # 用户模块测试数据
├── testcases/
│   ├── test_login.py        # 登录接口用例
│   ├── test_order.py        # 订单接口用例
│   └── test_user.py         # 用户接口用例
├── .github/workflows/
│   └── api-tests.yml        # GitHub Actions 配置
├── conftest.py              # Pytest 配置和本地 Mock API 服务
├── pytest.ini               # Pytest 运行配置
├── requirements.txt         # 项目依赖
├── run.py                   # 测试运行入口
└── README.md
```

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/Ash-zw/ApiPilot.git
cd ApiPilot
```

### 2. 创建虚拟环境

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 运行测试

```bash
python run.py --env test --clean
```

也可以直接运行：

```bash
pytest --env=test
```

项目运行时会自动启动本地 Mock API 服务，默认地址为：

```text
http://127.0.0.1:18080
```

## 运行结果

当前项目内置 3 个业务模块、6 条示例接口用例：

| 模块 | 用例 |
| --- | --- |
| 登录模块 | 登录成功、密码错误 |
| 用户模块 | 获取用户信息成功、未授权访问 |
| 订单模块 | 创建订单成功、创建订单数量非法 |

本地验证结果：

```text
6 passed
```

## Allure 报告

执行测试后会生成 Allure 原始结果：

```text
reports/allure-results
```

如果本机已安装 Allure 命令行工具，可以运行：

```bash
allure serve reports/allure-results
```

报告中会展示：

- 测试模块和用例名称
- 请求 URL、请求头、请求参数
- 响应状态码、响应体、响应耗时
- 失败用例的断言信息

## 多环境配置

环境配置位于 `config/config.yaml`：

```yaml
env: test

test:
  base_url: "http://127.0.0.1:18080"
  username: "test_user"
  password: "123456"
  timeout: 5
```

命令行切换环境：

```bash
python run.py --env dev
python run.py --env test
python run.py --env pre
python run.py --env prod
```

也可以通过 Pytest 参数切换：

```bash
pytest --env=test
```

## 数据驱动示例

测试数据存放在 `data/` 目录下。以登录接口为例：

```yaml
- case_name: 登录成功
  method: POST
  url: /api/login
  json:
    username: test_user
    password: "123456"
  expected:
    status_code: 200
    code: 0
    message: success
```

测试用例通过 `pytest.mark.parametrize` 读取 YAML 数据，实现一份代码执行多组测试数据。

## 请求封装示例

```python
response = RequestClient().request(
    method="GET",
    url="/api/user/info",
    auth=True,
)
```

请求客户端会自动完成：

- 拼接 `base_url`
- 合并公共请求头
- 按需注入 Token
- 替换 `${变量名}`
- 输出请求和响应日志
- 将请求和响应写入 Allure 附件

## Token 鉴权设计

需要鉴权的用例在 YAML 或测试代码中设置：

```yaml
auth: true
```

执行时框架会自动：

1. 调用登录接口获取 Token
2. 缓存 Token
3. 在后续请求头中加入 `Authorization`
4. 发送目标接口请求

## 断言能力

框架封装了常用断言：

```python
AssertUtil.assert_status_code(response, 200)
AssertUtil.assert_json_value(response, "$.code", 0)
AssertUtil.assert_response_time(response, 1000)
AssertUtil.assert_contains(response.text, "success")
```

断言失败时会输出明确的实际值、期望值和响应内容，便于定位问题。

## 日志

日志文件默认输出到：

```text
logs/apipilot.log
```

日志内容包含：

- 请求方法
- 请求地址
- 请求参数
- 响应状态码
- 响应耗时
- 响应内容

## CI/CD

项目已内置 GitHub Actions 工作流：

```text
.github/workflows/api-tests.yml
```

触发方式：

- 推送到 `main` 或 `master`
- 提交 Pull Request
- 手动触发 workflow

CI 会自动：

1. 拉取代码
2. 安装 Python
3. 安装项目依赖
4. 执行接口自动化测试
5. 上传 Allure 原始结果为构建产物

## 后续扩展方向

- 支持接口依赖链路编排
- 支持数据库前置准备和后置清理
- 支持接口签名、加密和解密
- 支持失败重试和用例分级执行
- 支持钉钉、企业微信或邮件通知
- 支持 Excel 测试数据源
- 支持更多断言类型和 Schema 校验
- 支持真实业务系统的接口回归套件

## 项目价值

该项目覆盖接口自动化测试框架的核心能力，能够体现：

- Pytest 测试框架使用能力
- Python 工程化组织能力
- 接口测试设计能力
- 测试数据驱动思想
- 鉴权和接口依赖处理能力
- 测试报告和 CI/CD 落地能力

