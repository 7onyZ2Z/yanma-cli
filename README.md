# 砚码 · Yanma CLI

在终端里用中文读代码、定位问题、验证改动。默认以只读模式启动，先问「这段逻辑在哪」，熟悉工作区后再按需允许写入。

砚码是 [Claw Code](https://github.com/ultraworkers/claw-code) 的独立中文实验版。模型收到的系统提示、操作边界、项目规则标题、记忆提示、后台任务指令和工具说明均在 Rust 运行时组装。中文启动器提供 DeepSeek、千问和本机服务三个入口。

## 一分钟看懂

```text
你    找出订单金额从分转元的地方，给出调用位置和一个边界用例。
砚码  应先读取相关源码，引用文件和行号，再说明哪些结论已经验证。
```

这是预期行为示例。实际回答和工具调用取决于模型。首次使用建议先在不含私密数据的示例项目里预览将要送入模型的上下文。

## 构建与离线检查

面向 macOS 或 Linux，需要 Git、稳定版 Rust 和 Python 3.9 以上。首次构建会从 Cargo 获取依赖。

```bash
git clone https://github.com/7onyZ2Z/yanma-cli.git
cd yanma-cli
cargo build --locked --release --manifest-path rust/Cargo.toml --bin claw
python3 tests/smoke.py
./yanma --help
./yanma preview
```

`preview` 在本地输出系统提示。模拟测试只向临时回环服务器发送虚构项目的数据，检查中文指令、模型 ID、响应读取和配置过滤。可用 `YANMA_BIN` 指定不同构建目录下的 `claw` 可执行文件。

## 连接模型

在已设置密钥环境变量的终端中调用。不要在仓库里保存密钥。下列命令以仓库根目录为例，分析其他项目时请切换到目标目录，用启动器的绝对路径执行。

| 服务 | 环境变量 | 模型 |
| --- | --- | --- |
| [DeepSeek](https://api-docs.deepseek.com/zh-cn/) | `DEEPSEEK_API_KEY` | 默认 `deepseek-flash`，可用 `--model` 指定 |
| [阿里云百炼](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope) | `DASHSCOPE_API_KEY` 和 `DASHSCOPE_BASE_URL` | 在控制台查找当前工作空间可用的模型 ID |
| 本机兼容服务 | `YANMA_LOCAL_URL` 默认 `http://127.0.0.1:11434/v1`，可选 `YANMA_LOCAL_KEY` | 传入已部署的模型 ID |

```bash
./yanma deepseek "用中文解释这个仓库的入口，引用文件路径"
./yanma qwen --model qwen-plus "找出测试命令，先不要执行"
./yanma local --model qwen3:8b "说明当前目录的组织方式"
```

千问需从百炼控制台复制对应地域的 HTTPS 兼容接口基础地址，通常以 `/compatible-mode/v1` 结尾。模型示例以实际可用列表为准。本机模式仅支持回环地址。服务需要支持 Chat Completions 及对应的工具调用协议。示例没有经过付费云端实测。

## 权限和数据

- 省略任务进入交互会话。单次提问可加 `--compact` 只看答案。明确要修改工作区时才使用 `--write`。
- 启动器设置的只读模式限制写入。实际请求仍可能包含目录、项目规则、Git 差异、记忆和工具返回的代码。先确认这些数据允许交给所选服务。
- 使用与上游相同的 `.claw` 配置和会话路径。只在可信项目运行，避免把私钥、生产配置或客户数据放入上下文。
- 启动器使用 `local/` 选择兼容协议，请求发送前会移除这个前缀。真正的目标由服务地址决定。直接调用底层 `claw` 时，上游默认权限和服务配置仍然适用。

## 继续阅读

[运行时提示](rust/crates/runtime/src/prompt.rs) · [工具声明](rust/crates/tools/src/lib.rs) · [斜杠命令](rust/crates/commands/src/lib.rs) · [本地验证](tests/smoke.py) · [来源和限制](NOTICE.md) · [MIT](LICENSE)
