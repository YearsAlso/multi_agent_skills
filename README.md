# 🤖 Multi-Agent Skills

**多Agent协同开发系统** - 基于OpenClaw框架

## 📋 需求概述

### 核心需求
1. **多Agent协同** - 多个专业Agent协作完成开发任务
2. **任务状态管理** - 用MySQL记录任务状态和结果
3. **流程自动化** - 支持需求分析→架构设计→代码实现→测试审查完整流程

### 功能列表

| 功能 | 描述 | 优先级 |
|------|------|--------|
| Agent调用 | 调用OpenClaw的不同角色Agent | P0 |
| 任务状态保存 | MySQL存储任务状态和结果 | P0 |
| 需求分析阶段 | 产品经理+架构师 | P1 |
| 代码执行阶段 | 软件工程师+交互设计师 | P1 |
| 代码审查阶段 | 测试工程师+软件工程师 | P1 |
| 完整流程 | 协调器一键执行 | P2 |

### 技术架构

```
multi_agent_skills/
├── scripts/
│   ├── multi_agent_dev.py    # 核心脚本（MySQL版）
│   ├── analyze/             # 需求分析
│   ├── execute/            # 代码执行
│   ├── review/             # 代码审查
│   └── coordinator/        # 流程协调
├── skills/                 # Skill配置
├── references/            # 参考资料
└── artifacts/            # 任务输出
```

### 数据库设计

**projects表**
- id, name, description, created_at, updated_at

**tasks表**
- id, project_id, phase, agent, status, result, created_at, updated_at

### 使用方式

```bash
# 初始化数据库
python3 scripts/multi_agent_dev.py --project myapp --init-db

# 需求分析
python3 scripts/multi_agent_dev.py --project myapp --phase analyze --requirement "实现登录功能"

# 完整流程
python3 scripts/multi_agent_dev.py --project myapp --phase coordinator --requirement "实现用户系统"
```

## 待实现

- [ ] MySQL连接配置
- [ ] 任务状态自动更新
- [ ] Agent结果解析
- [ ] 错误处理
