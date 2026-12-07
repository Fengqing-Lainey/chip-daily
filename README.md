# CHIP Daily | China Healthcare Intelligence Pulse

中国医药政策脉搏。当前为 **政策线索发现 MVP**，不代表正式、经过全文核实的政策简报。

## 可维护结构
- `config/sources.json`：监测网站清单；`enabled` 开关；`kind=html` 的公开网页标题扫描。微信文章目前不能自动抓取，需用 `data/manual_links.json` 手工提供公开链接，或后续接入合法授权 RSS/API。
- `config/rules.json`：政策关键词、排除词、解读检查清单、是否启用AZ关联提示。
- `config/products.json`：公开的产品关键词。**禁止将AZ内部价格、未公开策略、公司文件等上传公开仓库**。
- `collect.py`：采集候选标题和来源链接；没有全文核实，不生成政策事实结论。
- `index.html`：网页展示；浏览器朗读仅为概览测试，非3分钟正式播报、非MP3。
- `data/latest.json`：生成的公开候选线索。

## 部署
1. GitHub 创建公共仓库 `chip-daily`。
2. 上传根目录的 `index.html`、`collect.py`、`README.md`，以及 `config/`、`data/manual_links.json`。在 GitHub 网页上传时要保留子目录结构。
3. 新建 `.github/workflows/daily.yml`，粘贴对应文件内容。
4. Settings > Actions > General > Workflow permissions 选择 Read and write permissions。
5. Actions > CHIP Daily discovery > Run workflow，确认生成 `data/latest.json`。
6. Settings > Pages > Deploy from a branch > main / (root)。

## 后续迭代
V1: 稳定抓取 + 发布日期与全文验证 + 去重 + 地方站点适配器。
V2: 可配置的AI解读（事实/推断/待确认分栏）、每机构最多1条，3分钟播报稿。
V3: TTS生成MP3、历史归档；再做文字卡片+配音短视频。

**提醒：** 一些官网会屏蔽自动访问，采集状态会标记失败，不能将“无候选”视为“无政策”。网页和公众号的访问应遵守服务条款、robots规则及合理频率。
