# LLM Dashboard - GitHub 自动部署指南

## 项目结构

```
llm-dashboard/
├── data/
│   └── models.json          ← 你的评测数据（JSON格式）
├── template.html             ← HTML模板（包含CSS+JS+DYNAMIC标记）
├── generate.py               ← Python生成脚本（JSON → HTML）
├── setup_template.py         ← 模板初始化脚本（只需运行一次）
├── requirements.txt          ← Python依赖
└── .github/
    └── workflows/
        └── deploy.yml        ← GitHub Actions自动部署配置
```

## 部署到 GitHub Pages（3步）

### 第1步：创建 GitHub 仓库

1. 登录 https://github.com
2. 点击右上角 **"+" → "New repository"**
3. Repository name 填写：`llm-dashboard`
4. 选择 **Public**（GitHub Pages 免费版必须公开）
5. 勾选 **Add a README file**
6. 点击 **Create repository**

### 第2步：上传文件

在你的新仓库页面：

1. 点击 **"Add file" → "Upload files"**
2. 上传以下文件/文件夹：
   - `data/models.json`
   - `template.html`
   - `generate.py`
   - `setup_template.py`
   - `requirements.txt`
   - `.github/workflows/deploy.yml`（保留文件夹结构）
3. 点击 **"Commit changes"**

### 第3步：启用 GitHub Pages

1. 点击仓库顶部的 **Settings** 标签
2. 左侧菜单找到 **Pages**
3. 在 **Build and deployment** 下：
   - Source 选择：**Deploy from a branch**
   - Branch 选择：**main**，文件夹选择 **/(root)**
4. 点击 **Save**
5. 等待 1-3 分钟，页面顶部会显示你的访问链接：
   ```
   https://你的用户名.github.io/llm-dashboard/
   ```

## 自动更新

### 每天自动更新

配置已自动设置！`.github/workflows/deploy.yml` 中的定时任务会：
- **北京时间每天凌晨 3:00** 自动运行
- 拉取 `models.json` 中的最新数据
- 重新生成 `index.html`
- 自动部署到 GitHub Pages

### 手动触发更新

如果你想立即更新（不等定时任务）：

1. 进入你的仓库页面
2. 点击 **Actions** 标签
3. 左侧点击 **"Generate & Deploy Dashboard"**
4. 点击右侧 **"Run workflow"** → **"Run workflow"**
5. 等待约 1-2 分钟完成

### 更新数据

如果你想修改评测数据：

1. 编辑 `data/models.json` 文件
2. 提交更改（Commit changes）
3. 手动触发 Actions（见上方）或等待第二天自动运行

## 更新数据的格式

`data/models.json` 中每个模型的字段：

```json
{
  "id": "唯一标识",
  "name": "模型名称",
  "provider": "公司/组织",
  "origin": "国产 或 海外",
  "logo_class": "logo样式类名",
  "logo_url": "favicon地址",
  "composite_score": 综合分数,
  "scores": {
    "reasoning": 推理分数,
    "chinese": 中文分数,
    "coding": 编程分数,
    "multimodal": 多模态分数,
    "agent": Agent分数,
    "language": 语言分数
  },
  "price_input": 输入价格($/MTok),
  "price_output": 输出价格($/MTok),
  "context_window": "上下文窗口大小",
  "free": true或false,
  "tags": ["标签1", "标签2"]
}
```

## 本地测试

如果你想在本地生成 HTML 看看效果：

```bash
cd llm-dashboard
python generate.py
```

然后双击打开生成的 `index.html` 文件。

## 常见问题

**Q: GitHub Pages 国内能访问吗？**
A: 可以。GitHub Pages 在全球有 CDN 节点，国内访问速度尚可。如果追求更快的速度，可以考虑后面提到的国内托管方案。

**Q: 自动更新失败了怎么办？**
A: 进入 Actions 页面查看失败原因。常见原因是 JSON 格式错误（比如多了逗号、引号不匹配）。

**Q: 能不能用私有仓库？**
A: 可以，但需要 GitHub Pro 账户（$4/月）。免费版只能公开仓库使用 Pages。

## 国内托管替代方案

如果你希望国内访问更快，可以把生成的 `index.html` 上传到国内托管平台：

1. **Gitee Pages**：https://gitee.com （类似 GitHub Pages，国内直连）
2. **Vercel**：https://vercel.com （国内有节点，免费）
3. **Cloudflare Pages**：https://pages.cloudflare.com （全球CDN，国内加速）
