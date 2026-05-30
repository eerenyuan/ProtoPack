# ProtoPack — 原型 + 文档离线打包查看器

把 HTML 原型页面和 Markdown 文档打包成一个自包含 ZIP，接收方解压双击 `index.html` 即可浏览——无需服务器、无需安装、完全离线。

![ProtoPack Viewer](screenshots/viewer.png)

## 特性

- **离线可用** — 生成纯静态 HTML，`file://` 协议直接打开
- **框架无关** — 原型页面写任意 HTML/CSS/JS，无任何限制
- **三栏查看器** — 目录树 + 原型预览（可交互）+ 文档面板，各自可折叠、可拖拽调整宽度
- **手机/电脑双模式** — 360×640 手机框 或 全宽桌面视图一键切换
- **Canvas 总览** — 暗色大画布按分组展示所有页面缩略图
- **页面跳转** — 原型内的 `<a href>` 链接自动拦截，查看器同步切换原型与文档
- **所见即所得** — 每个 `prototype.html` 可独立在浏览器中打开，链接正常工作
- **一键打包** — `python build.py` 输出 `dist.zip`，发送即完成

## 快速开始

### 安装依赖

```bash
pip install markdown
```

### 创建页面

```
pages/
  home/
    prototype.html      ← 原型页面（必需）
    doc.md              ← PRD 文档（必需）
    title.txt           ← 显示名称（可选，默认用文件夹名）
    assets/             ← 静态资源（可选）
      logo.png
  auth/
    login/
      prototype.html
      doc.md
      title.txt         ← 内容：登录
  settings/
    profile/
      prototype.html
      doc.md
```

### 配置项目

编辑 `project.json`：

```json
{
  "name": "我的 App",
  "groups": {
    "主流程": ["home", "auth/login"],
    "设置": ["settings/profile"]
  }
}
```

- `name` — 项目名，显示在查看器标题和浏览器标签
- `groups` — 页面分组与排列顺序（key 为分组名，value 为 `pages/` 下的相对路径）
- 未在 groups 中列出的页面追加到"默认"组

### 构建发布

```bash
python build.py
```

输出 `dist.zip`，发给对方即可。

## 编写原型

### 页面跳转

用普通 `<a>` 标签，写相对路径：

```html
<a href="prototype.html">刷新当前页</a>
<a href="../orders/prototype.html">订单</a>
<a href="../../auth/login/prototype.html">去登录</a>
```

独立打开 `prototype.html` 时链接正常跳转；在查看器中打开时链接自动拦截并同步切换。

非 `<a>` 元素的跳转方式：

```html
<button data-nav="auth/login">去登录</button>
<button onclick="navigateTo('auth/login')">去登录</button>
```

### 静态资源

页面文件夹下建 `assets/` 子目录，构建时自动复制：

```html
<img src="assets/logo.png">
<link rel="stylesheet" href="assets/style.css">
```

### 共享资源

项目根目录的 `shared/` 文件夹中的资源会被复制到输出的 `shared/` 路径下，所有页面可引用：

```html
<link rel="stylesheet" href="../../shared/reset.css">
```

## 编写文档

标准 Markdown，支持表格、代码块、列表等：

```markdown
# 首页 — PRD

## 页面结构

| # | 区块 | 说明 |
|---|------|------|
| 1 | 顶部栏 | 门店选择器 |
| 2 | 主操作 | 首屏可见 CTA |

## 交互规则

- 未绑定门店时，选择器置灰
- 点击 CTA 跳转到进件页
```

## 查看器

解压 `dist.zip` 打开 `index.html`：

| 功能 | 说明 |
|------|------|
| 目录树 | 左侧按文件夹层级展示所有页面，点击切换 |
| 原型预览 | 中间 iframe 渲染原型，完整交互 |
| 文档面板 | 右侧展示当前页面的 Markdown 文档 |
| 面板折叠 | 工具栏按钮或各面板内置按钮独立控制三栏显隐 |
| 拖拽分栏 | 拖拽面板间的分割线调整宽度 |
| 设备切换 | 手机（360×640）/ 电脑（全宽）模式 |
| Canvas 总览 | 按分组展示所有页面缩略图，点击跳转 |
| URL 同步 | 页面切换同步到 URL hash，可分享直链 |

## 项目结构

```
ProtoPack/
├── build.py              # 构建脚本
├── viewer_template.html  # 查看器 HTML 模板
├── prototype-nav.js      # 导航脚本（构建时注入到原型中）
├── project.json          # 项目配置
├── pages/                # 原型页面源文件
│   ├── home/
│   ├── auth/login/
│   └── settings/profile/
└── shared/               # 共享资源（可选）
```

## 依赖

- Python 3.6+
- [markdown](https://pypi.org/project/markdown/) — `pip install markdown`

## 为什么不用 X？

| 工具 | 限制 |
|------|------|
| Zeplin / InVision | 在线服务，需账号，不支持自定义 HTML 原型 |
| Storybook | 需 Node.js，绑定 React/Vue 等框架 |
| Figma / Penpot | 设计工具，非原型交付 |
| Axure | 商业软件，输出需特定运行时 |
| 普通静态站 | 无三栏查看器、无页面跳转拦截、无文档面板 |

ProtoPack 专注于一个场景：**把任意 HTML 原型 + 文档打包成离线可交付物，接收方零门槛查看。**

## License

MIT
