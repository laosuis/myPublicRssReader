# 喷嚏图卦阅读清单

静态 HTML 阅读页，文章链接从 [今日热榜·喷嚏网图卦](https://tophub.today/n/RrvWqNDe5z) 提取。点击文章会在当前浏览器中标记为已读，状态通过 `localStorage` 保存在该浏览器。

标准阅读页使用文章原始链接；[微信阅读页](./wx.html) 使用 `more.asp` 链接格式。

将仓库发布到 GitHub Pages 后即可访问。GitHub Actions 每天北京时间 00:13 起每 43 分钟检查一次，最后一次为 23:52；仅当来源包含当日图卦时才合并更新，数据无变化时不提交；也支持在 Actions 页面手动运行。新数据会与已有数据合并：保留历史文章；同一天完全相同的标题和链接只保留一份，同一天不同版本都会展示。获取到当日图卦后会自动部署 Pages；如果 `links.json` 有变化，工作流也会提交更新。自动提交需要仓库对 Actions 开放写入权限（Settings → Actions → General → Workflow permissions → Read and write permissions）。

本地预览：`python3 -m http.server 8000`，然后打开 `http://localhost:8000`。
