# 空白BlankPage

一个平台，一片天空，一张白纸。

## 运行

在 `teachSemicon1` 目录中安装 `requirements.txt` 中的依赖，然后运行以下命令。

```powershell
python -m streamlit run web_app.py
python -m unittest discover -s tests -v --failfast
```

聊天使用现有 Gemini 配置。Varshni 预测使用随项目提供的 `varshin_use.csv`，无需网络。平台带隙模型比较与需要实验数据的材料查询使用 Matminer 数据，首次使用需要联网或配置已准备好的 `MATMINER_DATA` 缓存。

## 模块边界

| 层 | 模块 | 职责 |
|---|---|---|
| 页面入口 | `web_app.py` | 欢迎页、账号入口和模式路由 |
| Beginner Friendly | `learning_ui.py`、`learning_teacher.py`、`learning_llm.py`、`learning_main.py` | Frank 的双模式聊天、教学与工具调用、终端入口 |
| 学习状态与文件 | `learning_curriculum.py`、`learning_memory.py`、`learning_files.py` | 课程目录、按用户保存的章节进度，以及独立的学习附件与图表 |
| 学习工具 | `learning_predictor.py`、`learning_analyzer.py`、`learning_plotter.py` | 学习预测、材料查询与绘图入口 |
| Creator Mode | `engineering_mode.py`、`engineer_workspace.py`、`engineering_workspace_tools.py` | Miru 对话、当前工程项目和已实现的操作页面 |
| 工程工具 | `engineering_data.py`、`engineering_models.py`、`engineer_predictor.py`、`engineer_graphs.py` | 私有数据集和版本、模型配置与评估、带隙预测、工程图表输出 |
| 工程执行与状态 | `engineering_executor.py`、`engineering_history.py`、`engineering_projects.py`、`engineering_permissions.py`、`engineer_memory.py` | 操作分发、任务状态和历史、项目状态、权限、工程私有笔记 |
| 共享基础设施 | `blankpage_shared/`、`engineering_store.py`、`engineering_storage.py` | 账号和密码哈希、Gemini 连接、科学数据与算法、已发布内容只读查询、SQLite 和本地文件路径 |

两个模式的业务入口各自调用共享层。Miru 的外部文字请求使用共享的 Gemini 连接，Frank 的工具注册表留在学习端。两边沿用同一个账号和用户 ID。工程数据集和生成的图表使用 Engineer 私有路径。测试按 `tests/learning`、`tests/engineer` 和 `tests/shared` 分类，现有后端回归测试保留在 `tests/`。

## Frank Learning Mode

审查确认旧版 Frank 使用一套通用提示、手动工具选择，以及每条消息后的独立资料提取调用。旧提取器还会输出原始模型响应，而模型比较工具实际返回验证分数，旧提示却将其当成单个材料预测。学习模块现统一使用 `learning_` 前缀，应用与测试已更新为新路径。终端入口使用 `python learning_main.py`。旧档案记录保留，`learning_profile.py` 的历史个人资料提取流程不再由网页聊天自动调用。账号 JSON 保存采用同目录临时文件和原子替换。

Beginner Friendly 默认进入 **Conversation Mode**。切换 **Learning Mode** 后，Frank 在聊天里主动开始或继续《半导体的世界》。序章完成前锁定其他章节，完成后第一至第五章可独立学习。理解判断与课程进度更新分离。SQLite 仅存当前章节和各章进度，账户 JSON 的结构保持兼容。

**New Conversation** 和 **Conversations** 管理当前浏览器会话的自由聊天。**Fun Fact Magazine** 显示已发布内容。**My Files** 是独立学习附件区，可上传 UTF-8 文本、Markdown、CSV、TSV 或 JSON，单个文件上限 50,000 字节。选中附件后，下一条消息会向配置的 Gemini 服务发送该附件，成功后清除选择。Frank 生成的图表保存在当前学生的学习目录。

Creator Mode 当前只有首次文字介绍，没有可复用的入场动画。动画方案待定，Frank 目前直接开始教学。

## 当前开发范围

Dataset 可上传数据或添加随应用提供的材料表，检查列类型、缺失值、重复值和数值分布，并可把去重结果保存为派生版本。Models 可沿用项目已选数据集，选择回归目标、特征和模型，确认后在后台训练并保存评估指标。Prediction 可使用同项目的已训练模型预测选定数据集，显示预测表、按输入行排列的图表和训练时的验证指标。Varshni 入口与平台数据的带隙模型比较流程仍可使用。

新模型产物保存在训练项目的私有目录，与现有模型运行记录和数据集 ID 关联。预测只读取通过完整性校验的应用生成模型文件。只有历史指标的旧模型运行可供查阅，重新训练后方可用于预测。本轮沿用现有数据库表。

Workspace 同时只显示一个 Active Project。Dataset、Models、Prediction 和 Graphs 各自最多打开一次，标签集合、当前标签和工具输入保存在项目的界面状态中。退出 Creator Mode 或重新建立浏览器会话时，可选择 Restore 或 Don't Restore。主动关闭 Workspace 后可以从 Workspace History 手动重开。

Phase 4 新增项目级 My Files，上传、选择和平台材料表都使用同一个 Engineer 私有文件目录。Dataset、Models、Prediction 和 Graphs 使用同一批数据集记录和项目范围。此入口暂未包含跨项目文件整理或删除功能。

Graphs 可使用项目数据集、已保存的模型评估，或本会话的最近一次数据集预测，选择坐标轴及散点图、折线图或柱状图。生成的 PNG 保存在项目目录，重开 Workspace 后仍可下载。预测结果作为图表输入保留在当前浏览器会话，已生成的图表按项目持久化。

Models 默认使用原有训练配置。启用自定义后，可按模型调整估计器数量、迭代次数、树深、学习率和随机种子；训练确认摘要和后端校验使用同一组参数。

SQLite 自动创建 `engineering_workspace_snapshots` 表，保存按 Engineer 区分的 Workspace 标识、项目引用和打开／关闭时间。旧项目保留原有界面 JSON，其中的最后浏览页面会作为第一个已打开的标签。Snapshot 引用项目中保存的界面状态，任务仍由原任务表管理。当前训练线程可跨标签和模式切换运行，其运行周期仍取决于应用进程。

### Miru 任务计划

在 Miru 页面选择 **Task planning**，指定项目，并为需要数据的任务选择项目内的数据集和已训练模型。Gemini 只接收用户输入的目标和工具说明。Miru 返回计划后，页面显示绑定的数据、模型、步骤、依赖和 Varshni 参数。Engineer 点击 **Approve and run plan** 后，应用才创建并执行工程任务。

目前支持数据检查、应用项目模型、生成预测图，以及独立的 Varshni 计算。每个计划最多调度两个已就绪的步骤。某步失败时，其依赖步骤标为阻塞，独立步骤继续执行。已批准的计划与步骤状态可在 **Approved plans** 中查看，预测 CSV 和图表 PNG 保存于项目私有目录。

失败的计划可以用 **Review retry** 重新审阅。Engineer 再次批准后，整个计划用新的任务 ID 和输出文件重跑，原任务及历史记录保持可查。结果先写入临时文件，再原子替换为可下载文件。

### Phase 5 可靠性与控制验收

**Planning Reliability** 的真实服务探测使用三条合成请求，分别检查明确的 Varshni 参数、缺失参数时的澄清、以及多工具计划的依赖顺序。运行命令会调用配置的 Gemini 服务。

```powershell
@'
import runpy
runpy.run_path("tests/engineer/live_miru_probe.py", run_name="__main__")
'@ | python -
```

**Execution Reliability** 的本地回归验证了计划确认、失败与阻塞状态、独立步骤继续执行、重新批准后重试、旧任务历史保留，以及结果发布失败时的清理。

**Task Control** 在 **Approved plans** 中提供。暂停和取消等待已启动的步骤结束，再停止派发后续步骤。取消作用于选中的 Miru 计划，保留其项目和已保存的工作。

SQLite 新增 `engineering_task_checkpoints` 表，保留完整计划、已提交的步骤结果和工作进程租约。应用重启后，界面读取到过期租约会将计划标为 **Interrupted**。Engineer 点击 **Resume plan** 后，保留已有完成记录的步骤，并重新执行没有保存结果的步骤。步骤在工具完成后、检查点提交前中断时，恢复可能重新调用该工具。独立模型训练保存工作进程租约，目前没有模型内部检查点。训练中断后需要重新开始一轮训练。此机制用于启用检查点后启动的任务。

控制验收用例如下。

| 场景 | 验收结果 |
|---|---|
| Engineer 请求修改正在执行的计划 | Miru 先询问是否允许暂停。询问期间原计划继续执行。 |
| Engineer 拒绝暂停 | 原计划保持原样，继续按已批准的步骤执行。 |
| Engineer 同意暂停 | 等待正在执行的步骤到达安全边界，暂停后续步骤，再准备修改稿。 |
| 计划修改稿待确认 | 展示完整计划、变更项、已完成步骤及后续依赖。相关新步骤保持暂停。 |
| Engineer 拒绝修改稿 | 不执行修改稿。明确告知原计划的暂停状态，由 Engineer 决定是否恢复原计划。 |
| Engineer 批准修改稿 | 记录新的批准，保留已完成结果，从确认后的待执行步骤恢复。 |
| Pause、Resume、Cancel 与并行调度 | 验证暂停后不启动新步骤、恢复不重复执行、取消保留历史、并行步骤遵守依赖且失败仅阻塞下游。 |

## 验证范围

Phase 3 和 Phase 4 的测试覆盖数据版本、训练、推理和图表核心流程。Phase 5 用固定规划响应验证工具执行、依赖失败与重试。Task Control 新增了并行、暂停、恢复、取消、修改后重新批准，以及独立进程读取过期租约并恢复的测试。材料数据、模型参数组合及异常输入仍未逐项验证。

### Creator Mode 集成与可靠性审查

| 功能 | Miru 调用路径及验收范围 |
|---|---|
| Dataset | 可检查所选项目数据集。执行层校验实际读取的字节是否匹配已批准版本。 |
| Models | 可读取并应用同项目已训练模型。训练仍由 Models 页面单独配置和确认。 |
| Prediction | 可执行已训练模型的批量推理和 Varshni 计算。缺少显式材料、开尔文温度或能谷时，应用会要求补充。 |
| Graphs | 可消费前序预测的 CSV 并导出 PNG。读取 CSV 时校验检查点记录的摘要。 |

调度器同时检查依赖和资源访问。两步可以并行读取同一数据集或模型，写入与其他步骤的读写冲突时则等待。两个计划使用各自的文件名。Dataset 原地修改从独占写入声明开始，工程读取只接受批准的版本。

计划、批准记录和工作租约在同一事务提交后才启动。单步声明先提交，再交给线程；步完成后的状态和事件一起写入。取消请求等待已在写出的结果发布，随后阻止下游步骤启动。权限测试覆盖外部服务授权、数据检查、模型推理和绘图的禁止设置。

目前的资源调度适用于已声明访问范围的工具。恢复可能重跑没有提交完成状态的步骤，因此新增会修改数据或具有外部副作用的工具前需单独验证其资源声明和重试行为。

真实 Gemini 探测曾遇到 HTTP 503，也发现模型会为缺少必要参数的请求补值。加入本地参数校验后，三条合成用例全部通过：指定 Varshni 参数、缺参返回澄清、多工具计划保留依赖顺序且草稿阶段没有执行。该结果验证的是配置服务和本地校验的组合，覆盖范围为这三条合成请求。
