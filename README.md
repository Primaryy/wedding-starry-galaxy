# 🌌 星河婚礼纪 · 永恒星轨 3D 交互纪念馆

送给新婚挚友的专属 3D WebGL 婚礼纪念网站，内置 **🏰 梦幻白堡**、**∞ 永恒星轨**、**♥ 璀璨星心**、**💍 双环誓言**、**✦ 漫天星雨** 五大 3D 幻境与双面翻转寄语卡片。

---

## 一、快速启动本地创作与预览

### Mac / Linux 原生启动
```bash
cd /Users/sugar/Documents/wedding-starry-galaxy
./start.sh
```

### Windows 原生启动
```bat
cd /d D:\wedding-starry-galaxy
python server.py
```

### Docker 一键启动（Linux & Windows 通用）
```bash
docker compose up -d --build
```
> 完整 **Windows / Linux Docker 容器部署、Nginx HTTPS 反代与防火墙放行指南**请查看：[DEPLOY.md](./DEPLOY.md)

浏览器打开：
- **创作编辑模式（可传照片、改环节名称与开关、换音乐）**：`http://localhost:8899`
- **纯净礼宾视角（隐藏编辑按钮）**：`http://localhost:8899/?gift=1`

---

## 二、如何定制朋友的结婚照、环节与音乐？

1. 打开 `http://localhost:8899`，点击右上角 **「✨ 传照片 / 换音乐」** 打开定制抽屉。
2. **上传专属背景音乐**：支持 `.mp3 / .m4a / .wav / .ogg`，未上传时自动使用内置 Web Audio《卡农》星光八音盒。
3. **分环节管理照片、自定义环节名称与开关**：
   - 可在 5 个 3D 幻境标签页中分别上传、排序或删除结婚照（支持 4K 原图高清无损模式）；
   - 每个环节均支持开关「启用并在底部栏显示此环节」，并可自定义**底部按钮名称**与**画卷篇章名**；
   - 可为每张照片设置正面诗意短句、时刻标签以及 180° 翻转背面的手写祝福与署名。
4. 修改新人姓名、婚礼日期（实时驱动左上角携手相伴计时器）与「挚友长信」内容，点击 **「💾 保存全部设置并更新 3D 星海」**，数据将持久化至 `data/wedding_data.json` 与 `uploads/`。

---

## 三、如何送给新婚朋友？

- **方式 A（零服务器依赖，导出单文件）**：在定制面板底部点击 **「🎁 导出独立成品单文件(.html)」**，系统会把照片、音乐与配置内联打包为一个独立 `.html` 文件（自动隐藏编辑入口），可直接上传至 Cloudflare Pages / Netlify Drop / Vercel 生成永久专属链接。
- **方式 B（Docker / 服务器部署）**：按 [DEPLOY.md](./DEPLOY.md) 部署到 Linux / Windows Docker 并配好域名 HTTPS 后，将 `/?gift=1` 纯净礼宾链接发给朋友即可。
