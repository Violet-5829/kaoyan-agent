# 考研问答助手

面向考研用户的智能问答 Agent，支持自主导入考研资料，围绕公共课、专业课、院校政策、学习规划等场景提供 RAG 驱动的问答和辅助决策。

## 技术栈

| 模块 | 方案 |
|------|------|
| 前端 | Vue 3 + Vite + TypeScript + Tailwind CSS + Pinia |
| 后端 | FastAPI + Uvicorn（Python） |
| 向量库 | ChromaDB（本地持久化） |
| 关系数据库 | SQLite + SQLAlchemy |
| 大模型 | OpenAI 兼容 API（DeepSeek / Mimo 等） |
| 文档解析 | pypdf（PDF）+ python-docx（DOCX） |
| 向量化 | BGE-large-zh-v1.5（本地模型，无需 API） |

## 项目结构

```
kaoyan-agent/
├── backend/                        # FastAPI 后端
│   ├── app/
│   │   ├── api/                    # REST API
│   │   │   ├── chat.py             #   对话（SSE 流式 + 历史持久化）
│   │   │   ├── documents.py        #   文档上传/列表/删除/重解析
│   │   │   ├── plans.py            #   学习规划（生成/历史/详情）
│   │   │   └── users.py            #   用户画像 CRUD
│   │   ├── core/
│   │   │   ├── config.py           #   配置（pydantic-settings）
│   │   │   └── logging.py          #   日志
│   │   ├── db/sqlite.py            #   数据库初始化
│   │   ├── models/                 # ORM 模型
│   │   │   ├── conversation.py     #   对话 + 消息
│   │   │   ├── document.py         #   文档元数据
│   │   │   ├── chunk.py            #   文档分块
│   │   │   ├── plan.py             #   学习规划
│   │   │   └── user_profile.py     #   用户画像
│   │   ├── services/
│   │   │   ├── agent_service.py        # Agent 编排：意图→检索→生成
│   │   │   ├── intent_classifier.py    # 意图分类（关键词 + LLM）
│   │   │   ├── retriever.py            # 向量检索 + 重排序 + 去重
│   │   │   ├── reranker.py             # 结果重排序
│   │   │   ├── vector_store.py         # ChromaDB 封装
│   │   │   ├── embedding_service.py    # 本地 BGE 模型向量化
│   │   │   ├── document_loader.py      # PDF/DOCX/TXT/MD 解析
│   │   │   ├── chunker.py              # 文档智能分块
│   │   │   ├── prompt_loader.py        # 提示词加载
│   │   │   ├── answer_checker.py       # 回答质量检查
│   │   │   ├── memory_service.py       # 用户画像管理
│   │   │   ├── study_planner.py        # 备考规划生成
│   │   │   ├── school_selector.py      # 择校分析
│   │   │   └── subject_qa.py           # 分科目问答
│   │   └── main.py                 # 应用入口
│   └── requirements.txt
├── frontend/                       # Vue 3 前端
│   └── src/
│       ├── pages/
│       │   ├── ChatPage.vue            # 问答（桌面三栏 / 移动单栏）
│       │   ├── DocumentsPage.vue       # 文档管理
│       │   ├── PlanPage.vue            # 学习规划 + 历史
│       │   └── ProfilePage.vue         # 个人中心
│       ├── components/             # UI 组件
│       │   ├── ChatWindow.vue          # 对话窗口
│       │   ├── ChatInput.vue           # 输入框
│       │   ├── MessageBubble.vue       # 消息气泡 + 思考中指示
│       │   ├── MarkdownRenderer.vue    # Markdown 渲染
│       │   ├── SourcePanel.vue         # 引用来源
│       │   ├── DocumentUploader.vue    # 文件上传
│       │   ├── DocumentList.vue        # 文档列表
│       │   ├── DocumentCard.vue        # 文档卡片（含重解析）
│       │   ├── SubjectSelector.vue     # 问答模式选择
│       │   ├── TagFilter.vue           # 标签筛选
│       │   ├── PlanForm.vue            # 规划表单
│       │   ├── PlanDisplay.vue         # 规划展示
│       │   ├── ProfileForm.vue         # 画像表单
│       │   ├── ProfileDisplay.vue      # 画像展示
│       │   ├── StatCard.vue            # 统计卡片
│       │   └── MobileBottomTab.vue     # 移动端导航
│       ├── stores/                 # Pinia 状态
│       │   ├── chat.ts                 # 对话 + 对话历史 + SSE
│       │   ├── documents.ts            # 文档
│       │   └── profile.ts              # 画像 + 规划
│       ├── api/                    # API 封装
│       ├── router/                 # 路由
│       └── styles/                 # Tailwind 样式
├── model/                          # 本地模型
│   └── bge-large-zh-v1___5/        #   BGE-large-zh-v1.5 嵌入模型
├── prompts/                        # 12 个场景提示词
├── deploy/                         # 部署脚本
├── storage/                        # 运行时数据（自动创建）
│   ├── raw_docs/                   #   原始文件
│   ├── vector_db/                  #   ChromaDB 向量
│   └── metadata.db                 #   SQLite
├── .env.example
└── .env
```

## 桌面端布局

```
┌──────────────────────────────────────────────────────┐
│  [Logo] 考研问答助手        问答 │ 文档 │ 规划 │ 我的  │
├──────────┬──────────────┬────────────────────────────┤
│ 智能问答  │ 智能问答 ▸    │                            │
│ 文档问答  │ ├ 对话1      │  对话区域                    │
│ 科目问答  │ ├ 对话2      │  (聊天气泡 + Markdown)       │
│ 学习规划  │ └ 对话3      │                            │
│ 择校分析  │             │                            │
│          │ [+新对话]    │  [输入框]                    │
│          │ [收起]       │                            │
├──────────┴──────────────┴────────────────────────────┤
```

- 左侧：5 种问答模式，切换自动筛选对应历史对话
- 中间：可收缩历史面板，按模式分类，支持查看/删除
- 右侧：铺满剩余宽度的问答区

## RAG 问答流水线

```
用户提问 → 意图分类 → 条件分支 → 上下文拼装 → LLM 生成 → 质量检查
                │
        ┌───────┼───────┐
        ▼       ▼       ▼
    文档检索  用户画像  风险标记
   (向量检索 (备考信息) (择校/政策)
   +重排序)
```

## 意图分类

| 意图 | 说明 | 触发动作 |
|------|------|----------|
| A | 择校/政策类 | 高风险，回答质量检查 |
| B | 数据查询类 | 高风险，检索文档 |
| C | 学习规划 | 读取用户画像 |
| D | 分科答疑 | 按科目路由 Prompt |
| E | 公共课答疑 | 通用辅导 Prompt |
| H | 文档问答 | 检索用户上传文档 |
| I | 通用对话 | 直接对话 |

## API 概览

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| POST | `/api/chat` | 问答（完整响应） |
| POST | `/api/chat/stream` | 问答（SSE 流式） |
| GET | `/api/conversations` | 对话列表 |
| GET | `/api/conversations/{id}` | 对话详情 + 消息历史 |
| DELETE | `/api/conversations/{id}` | 删除对话 |
| POST | `/api/documents/upload` | 上传文档（解析+分块+向量化） |
| GET | `/api/documents` | 文档列表 |
| PATCH | `/api/documents/{id}` | 更新文档信息 |
| DELETE | `/api/documents/{id}` | 删除文档（含向量） |
| POST | `/api/documents/{id}/reindex` | 重新解析文档 |
| GET | `/api/plans` | 规划历史列表 |
| GET | `/api/plans/current` | 最新规划 |
| GET | `/api/plans/{id}` | 规划详情 |
| POST | `/api/plans/generate` | 生成新规划 |
| GET | `/api/users/profile` | 获取用户画像 |
| PATCH | `/api/users/profile` | 更新用户画像 |
| DELETE | `/api/users/profile` | 删除用户画像 |

## 快速开始

### 1. 环境要求

- Python 3.10+
- Node.js 18+
- 本地嵌入模型：`model/bge-large-zh-v1___5/`（首次使用自动从 HuggingFace 下载）
- OpenAI 兼容 API Key

### 2. 配置

```bash
cp .env.example .env
```

`.env` 配置项：

| 变量 | 说明 | 示例 |
|------|------|------|
| `DEEPSEEK_API_KEY` | API 密钥 | 必填 |
| `DEEPSEEK_BASE_URL` | API 地址 | `https://api.deepseek.com/v1` |
| `CHAT_MODEL` | 对话模型 | `deepseek-v4-pro` |
| `EMBEDDING_MODEL` | 备选（本地优先） | `bge-large-zh-v1.5` |

### 3. 启动后端

```bash
cd backend
pip install -r requirements.txt
PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端 `http://localhost:8888`，`/api` 代理到后端 `:8000`。

## 设计原则

- **准确优先**：政策/院校/招生数据不编造，高风险回答自动触发质量检查
- **文档优先**：基于上传文档回答时引用具体来源（片段编号 + 页码）
- **意图路由**：先分类再回答，不同意图走不同 Prompt 和处理逻辑
- **历史连续**：对话自动持久化，LLM 请求携带最近 20 条历史消息
- **数据隔离**：全部数据按 `user_id` 严格隔离
- **双端适配**：桌面三栏布局 + 移动单栏布局，响应式自适应

## License

MIT
