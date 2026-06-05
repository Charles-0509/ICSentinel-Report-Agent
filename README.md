# 面向工业控制网络渗透测试的智能报告 Agent

这是一个课程设计级的工控网络渗透测试报告 Agent。它不执行扫描、利用或真实控制指令，只接收上游 Agent 的结构化结果，生成可解释、可追溯、可整改的中文报告与可视化看板。

## 功能

- FastAPI 后端：输入标准化、工控风险评分、攻击路径分析、合规映射、整改计划、报告导出
- React + Vite 前端：上传 JSON、风险看板、资产拓扑、漏洞详情、攻击路径、合规矩阵、报告下载
- 离线可用：未配置 LLM 时使用规则模板生成摘要和建议
- 可选 LLM 增强：配置 `OPENAI_API_KEY` 后可扩展摘要润色能力
- 导出文件：PDF、Word、Excel、标准化 JSON

## 快速开始

### 后端

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python -m backend analyze backend/data/sample_input.json --out outputs/demo
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

### 前端

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5300
```

打开 `http://127.0.0.1:5300`，可以加载示例数据或上传自己的上游 Agent JSON。

## API

- `POST /api/reports/analyze`
- `POST /api/reports/upload`
- `GET /api/reports/{report_id}`
- `GET /api/reports/{report_id}/download/{format}`
- `GET /api/schema/sample`
- `GET /api/health`

## 测试

```powershell
pytest
cd frontend
npm run build
```
