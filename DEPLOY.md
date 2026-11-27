# 🚀 部署指南（Linux & Windows Docker + 静态托管）

本项目服务端（`server.py`）仅依赖 Python 3 标准库（无额外第三方安装包），核心数据与用户上传媒体均存储在 `data/` 与 `uploads/` 目录中。

支持三种常见部署方式：
1. **Linux Docker / Docker Compose 部署**（推荐用于阿里云 / 腾讯云 / 自建 VPS）
2. **Windows Docker Desktop 部署**（推荐用于 Windows 10 / 11 本机或局域网展示）
3. **无服务器纯 HTML 静态托管**（推荐导出成品后免运维分享）

---

## 一、目录与端口说明

- **默认监听地址**：`0.0.0.0:8899`（可通过环境变量 `PORT` 修改）
- **创作编辑入口**：`http://<服务器IP或域名>:8899`
- **纯净礼宾入口（隐藏编辑按钮）**：`http://<服务器IP或域名>:8899/?gift=1`
- **持久化挂载目录**（容器重建或更新镜像时必须挂载，避免照片与文案丢失）：
  - 容器内 `/app/data` → 宿主机 `./data`（保存 `wedding_data.json`）
  - 容器内 `/app/uploads` → 宿主机 `./uploads`（保存上传的照片与 MP3 音乐）

> **注意**：`index.html` 默认通过 `registry.npmmirror.com` CDN 加载 Three.js 0.160.0 模块，浏览器访问设备需可联网；若服务器尚未替换示例图，未替换的图集仍从 `images.unsplash.com` 加载。

---

## 二、Linux Docker 部署（Ubuntu / Debian / CentOS）

### 1. 安装 Docker 与 Compose 插件（如已安装可跳过）

```bash
curl -fsSL https://get.docker.com | sh
sudo systemctl enable --now docker
docker --version && docker compose version
```

### 2. 上传项目并启动（方式 A：Docker Compose，最推荐）

将整个 `wedding-starry-galaxy` 目录上传到服务器（例如 `/opt/wedding-starry-galaxy`），进入目录后一键构建并后台启动：

```bash
cd /opt/wedding-starry-galaxy
mkdir -p data uploads/photos uploads/music
docker compose up -d --build
```

查看运行状态与日志：

```bash
docker compose ps
docker compose logs -f wedding-galaxy
```

停止 / 重启 / 代码更新后重建：

```bash
docker compose down
docker compose restart
docker compose up -d --build
```

### 3. 方式 B：直接使用 `docker build` & `docker run`

如果环境中只有 `docker` 而没有 `docker compose`：

```bash
cd /opt/wedding-starry-galaxy
mkdir -p data uploads/photos uploads/music

# 构建镜像
docker build -t wedding-starry-galaxy:latest .

# 启动容器（挂载数据与上传目录，自动重启）
docker run -d \
  --name wedding-starry-galaxy \
  --restart unless-stopped \
  -p 8899:8899 \
  -e PORT=8899 \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/uploads:/app/uploads" \
  wedding-starry-galaxy:latest
```

> 如需改用其他宿主机端口（例如 `80` 或 `9000`），将 `-p 8899:8899` 改为 `-p 80:8899` 即可。

### 4. Linux 防火墙与云服务器安全组放行

如果不用 Nginx 反代、直接用 `IP:8899` 访问：

- **云厂商控制台**：在安全组入站规则放行 TCP `8899`（或 Nginx 所需的 `80` / `443`）。
- **Ubuntu (UFW)**：
  ```bash
  sudo ufw allow 8899/tcp
  ```
- **CentOS / Rocky / RHEL (firewalld)**：
  ```bash
  sudo firewall-cmd --permanent --add-port=8899/tcp
  sudo firewall-cmd --reload
  ```

### 5. （推荐）Linux Nginx 反向代理 + HTTPS 配置

若需绑定正式域名并在微信、手机浏览器中直接打开，建议用 Nginx 反向代理本机 `127.0.0.1:8899`（注意放大请求体上限以支持 4K 原图与 MP3 Base64 上传）：

```nginx
server {
    listen 80;
    server_name wedding.example.com;

    # 照片开启原图无损上传会转为 JSON Base64（约增大 33%），建议设为 64m 或更高
    client_max_body_size 64m;

    location / {
        proxy_pass http://127.0.0.1:8899;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }
}
```

配好 Nginx 并解析域名后，可用 Certbot 一键签发免费 HTTPS 证书：

```bash
sudo certbot --nginx -d wedding.example.com
```

---

## 三、Windows Docker 部署（Windows 10 / 11）

### 1. 安装与前置检查

1. 安装 [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)（建议勾选使用 **WSL 2** 后端）。
2. 启动 Docker Desktop，确认右下角托盘图标处于运行状态，且模式为 **Linux containers**（默认即 Linux 容器；如果托盘菜单显示 `Switch to Windows containers...` 说明当前已是正确的 Linux 容器模式）。
3. 建议把项目放到纯英文路径下（例如 `D:\wedding-starry-galaxy`），避免早期环境偶发路径编码问题。

### 2. 启动容器（方式 A：Docker Compose，推荐）

打开 **PowerShell** 或 **Windows Terminal**，进入项目目录后运行：

```powershell
cd D:\wedding-starry-galaxy
docker compose up -d --build
```

查看状态与日志：

```powershell
docker compose ps
docker compose logs -f
```

### 3. 方式 B：Windows 下手动 `docker build` & `docker run`

注意 **PowerShell** 与 **CMD（命令提示符）** 获取当前路径的写法不同，不要混用：

**PowerShell 写法（使用 `${PWD}`）：**

```powershell
cd D:\wedding-starry-galaxy
New-Item -ItemType Directory -Force -Path data, uploads\photos, uploads\music | Out-Null

docker build -t wedding-starry-galaxy:latest .

docker run -d `
  --name wedding-starry-galaxy `
  --restart unless-stopped `
  -p 8899:8899 `
  -e PORT=8899 `
  -v "${PWD}\data:/app/data" `
  -v "${PWD}\uploads:/app/uploads" `
  wedding-starry-galaxy:latest
```

**CMD 命令提示符写法（使用 `%cd%`）：**

```bat
cd /d D:\wedding-starry-galaxy
if not exist data mkdir data
if not exist uploads\photos mkdir uploads\photos
if not exist uploads\music mkdir uploads\music

docker build -t wedding-starry-galaxy:latest .

docker run -d --name wedding-starry-galaxy --restart unless-stopped -p 8899:8899 -e PORT=8899 -v "%cd%\data:/app/data" -v "%cd%\uploads:/app/uploads" wedding-starry-galaxy:latest
```

启动后在本机浏览器访问：`http://localhost:8899`（或 `http://localhost:8899/?gift=1`）。

### 4. Windows 同 WiFi 手机预览 & 防火墙放行

如果想让同一 WiFi 下的手机也能打开测试：

1. 在 PowerShell 查看本机局域网 IPv4（例如 `192.168.x.x`）：
   ```powershell
   ipconfig
   ```
2. 以**管理员身份**运行 PowerShell 放行 TCP `8899` 端口：
   ```powershell
   New-NetFirewallRule -DisplayName "Wedding Starry Galaxy 8899" -Direction Inbound -Protocol TCP -LocalPort 8899 -Action Allow
   ```
3. 手机连接同一 WiFi 后访问 `http://<本机IPv4>:8899/?gift=1`。

> **Windows 不用 Docker 也可以直接跑**：若本机已安装 Python 3，直接在项目目录运行 `python server.py` 即可启动在 `8899` 端口。

---

## 四、零运维纯静态单文件部署（免 Docker / 免 Python）

如果已经完成照片、音乐、环节名称与祝福语编辑，不需要再在服务器动态上传：

1. 打开创作页 `http://localhost:8899` → 点击右上角 **「✨ 传照片 / 换音乐」**。
2. 点击面板底部 **「🎁 导出独立成品单文件(.html)」**。
3. 系统会把图片与音乐打包进 `window.__EMBEDDED_WEDDING_DATA__`，自动隐藏编辑按钮。
4. 将导出文件改名为 `index.html`，直接拖放到 **Cloudflare Pages / Netlify Drop / Vercel / GitHub Pages** 或任意静态 Nginx 目录即可获得永久 HTTPS 链接。

---

## 五、备份与常见问题排查

- **数据备份**：只需定期备份项目下的 `data/wedding_data.json` 与 `uploads/` 目录即可完整迁移所有配置、写真与音乐。
- **上传大图报 `413` 错误**：检查前端反向代理（如 Nginx）是否配置了 `client_max_body_size 64m;`。
- **容器内修改完设置重启后还在吗？**：只要 `docker-compose.yml` 或 `docker run -v` 正确挂载了 `./data:/app/data` 和 `./uploads:/app/uploads`，删除重建容器数据不会丢失。
- **Windows 上 `docker compose` 报错挂载失败**：确认 Docker Desktop 设置中的 File Sharing / WSL 2 权限正常，并确保路径写的是 `${PWD}`（PowerShell）或 `%cd%`（CMD）。
