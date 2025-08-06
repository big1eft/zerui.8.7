# SQLite系统应用部署指南（Jetson Nano - Ubuntu 18.04 ARM64）

本文档详细介绍如何在Jetson Nano开发板（运行Ubuntu 18.04 ARM64架构）上部署SQLite系统应用，包括Docker和非Docker两种部署方案，以及如何配置网络连接（网线和局域网）使其作为公司服务器供公网访问。

## 环境要求
- Jetson Nano开发板（运行Ubuntu 18.04 ARM64）
- 稳定的电源供应（建议使用5V/4A电源适配器）
- 网络连接（有线或无线）
- 至少16GB microSD卡（推荐32GB及以上）
- 确保已完成Jetson Nano的初始设置（包括系统安装和基本配置）

## 重要提示
Jetson Nano使用ARM64架构，与常见的x86_64架构存在差异，部署过程中请特别注意架构兼容性问题。本指南已针对ARM64架构进行优化。

## 部署方案选择

### 方案1: Docker部署（推荐）
适合希望快速部署、隔离环境的用户。Docker部署可以简化依赖管理，确保应用在不同环境中一致运行。

### 方案2: 非Docker部署
适合希望更深入控制系统配置或资源受限的用户。此方案需要手动配置所有依赖和服务。

## 准备工作

### 通用准备工作
无论选择哪种部署方案，都需要完成以下准备工作：

#### 1. 在Jetson Nano上安装Git
```bash
sudo apt-get install -y git
```

#### 2. 配置SSH密钥 (可选但推荐)
为了避免每次Git操作都输入密码，建议配置SSH密钥：
```bash
# 生成SSH密钥
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# 启动ssh-agent
eval "$(ssh-agent -s)"

# 添加私钥到ssh-agent
ssh-add ~/.ssh/id_rsa

# 显示公钥，复制到Git仓库的SSH密钥设置中
cat ~/.ssh/id_rsa.pub
```

#### 3. 克隆仓库
```bash
git clone git@<repository_domain>:<username>/<repository_name>.git
cd sqlite-system-app
```

> 注意：如果使用HTTPS而不是SSH，克隆命令为：
> ```bash
> git clone <repository_url>
> ```

## 部署应用

### 方案1: Docker部署（ARM64架构）

#### 1. 安装Docker
```bash
# 更新系统
sudo apt-get update && sudo apt-get upgrade -y

# 安装Docker依赖
sudo apt-get install -y apt-transport-https ca-certificates curl software-properties-common

# 添加Docker GPG密钥
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -

# 添加Docker仓库（ARM64架构）
sudo add-apt-repository "deb [arch=arm64] https://download.docker.com/linux/ubuntu bionic stable"

# 安装Docker
sudo apt-get update && sudo apt-get install -y docker-ce

# 将当前用户添加到docker组
sudo usermod -aG docker $USER

# 验证Docker安装
docker --version
```

#### 1.1. 验证Docker架构兼容性
安装完成后，验证Docker是否正确识别ARM64架构：
```bash
docker info | grep Architecture
```
预期输出应包含：`Architecture: aarch64`

如果未正确显示ARM64架构，请检查Docker安装是否有误，或尝试重启Docker服务：
```bash
sudo systemctl restart docker
```

#### 2. 配置Docker自动启动
```bash
sudo systemctl enable docker
sudo systemctl start docker
```

#### 3. 配置环境变量
创建`.env`文件，添加以下内容：
```
SECRET_KEY=your_secret_key_here
# 建议使用随机生成的密钥，可通过以下命令生成：
# python -c "import secrets; print(secrets.token_hex(16))"
```

#### 4. 构建Docker镜像

> 重要提示：确保您的Dockerfile使用兼容ARM64架构的基础镜像。推荐使用`python:3.9-slim-buster`或其他明确支持ARM64的镜像。

检查您的Dockerfile内容，确保第一行类似如下：
```dockerfile
FROM python:3.9-slim-buster
```

然后执行构建命令：
```bash
docker build -t sqlite-system-app .
```

如果构建过程中遇到架构不兼容的错误，可以尝试添加`--platform=linux/arm64`参数：
```bash
docker build --platform=linux/arm64 -t sqlite-system-app .
```

#### 5. 运行Docker容器
```bash
docker run -d --restart unless-stopped --name sqlite-app -p 5000:5000 -v $(pwd)/instance:/app/instance sqlite-system-app
```
参数说明：
- `-d`: 后台运行容器
- `--restart unless-stopped`: 除非手动停止，否则容器总是重启（确保断电恢复后自动启动）
- `--name sqlite-app`: 容器名称
- `-p 5000:5000`: 映射端口（主机:容器）
- `-v $(pwd)/instance:/app/instance`: 挂载数据库目录，确保数据持久化

#### 6. 验证Docker部署
```bash
# 检查容器是否运行
docker ps

# 查看应用日志
docker logs sqlite-app
```

### 方案2: 非Docker部署

#### 1. 安装系统依赖
```bash
sudo apt-get update && sudo apt-get upgrade -y
# 安装Python3和pip
sudo apt-get install -y python3 python3-pip python3-venv
# 安装其他必要依赖
sudo apt-get install -y build-essential libffi-dev python3-dev
# 安装SQLite3开发库（ARM64架构需要）
sudo apt-get install -y libsqlite3-dev
```

#### 2. 创建并激活虚拟环境
```bash
# 创建虚拟环境
python3 -m venv venv
# 激活虚拟环境
source venv/bin/activate
```

#### 3. 安装Python依赖
```bash
# 升级pip
pip install --upgrade pip
# 对于ARM64架构，某些包可能需要从源码编译，增加超时时间
pip install --default-timeout=100 -r requirements.txt
# 如果遇到特定包安装失败，可以尝试单独安装
# 例如，对于numpy等科学计算库
# pip install numpy --no-binary :all:
```

> 注意：在ARM64架构上，某些Python包可能需要从源代码编译安装，这可能需要较长时间。请确保Jetson Nano有足够的存储空间和耐心等待编译完成。

#### 4. 配置环境变量
创建`.env`文件，添加以下内容：
```
SECRET_KEY=your_secret_key_here
FLASK_APP=app.py
FLASK_ENV=production
```

#### 5. 初始化数据库
应用提供两种数据库初始化方式：

**方式一：使用Flask-Migrate命令（推荐生产环境使用）**
> 注意：此方式依赖于Flask-Migrate扩展，已包含在requirements.txt中。
```bash
# 确保已激活虚拟环境
source venv/bin/activate
# 运行Flask命令初始化数据库迁移环境
flask db init
# 创建迁移脚本
flask db migrate -m "Initial migration"
# 应用迁移脚本，创建数据库表
flask db upgrade
```

**方式二：直接运行应用（适合快速测试）**
> 注意：此方式会在应用启动时自动创建数据库表，但不支持后续的数据库迁移。
```bash
# 确保已激活虚拟环境
source venv/bin/activate
# 直接运行应用，会自动创建数据库表
python app.py
```

如果您看到"No such command 'db'"错误，可能是因为Flask-Migrate未正确安装。请确保已运行`pip install -r requirements.txt`命令，并且requirements.txt中包含Flask-Migrate依赖。

#### 6. 配置Gunicorn服务
创建系统服务文件：
```bash
sudo nano /etc/systemd/system/sqlite-app.service
```

添加以下内容（请替换`<your_username>`为您的实际用户名）：
```ini
[Unit]
Description=Gunicorn instance to serve sqlite-system-app
After=network.target

[Service]
User=<your_username>  # 替换为您的Jetson Nano用户名
Group=www-data
WorkingDirectory=/home/<your_username>/sqlite-system-app  # 替换为您的实际项目路径
Environment="PATH=/home/<your_username>/sqlite-system-app/venv/bin"  # 替换为您的实际虚拟环境路径
# 针对Jetson Nano的ARM64架构，建议使用较少的workers和适当的threads
ExecStart=/home/<your_username>/sqlite-system-app/venv/bin/gunicorn --workers 1 --threads 4 --bind 0.0.0.0:5000 app:app  # 替换为您的实际项目路径
# 增加超时设置以适应ARM架构可能的性能限制
TimeoutSec=120

[Install]
WantedBy=multi-user.target
```

> 注意：Jetson Nano的CPU资源有限，建议只使用1个worker进程和4个线程，以避免过度消耗资源导致性能下降。

启用并启动服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable sqlite-app
sudo systemctl start sqlite-app
```

#### 7. 验证非Docker部署
```bash
# 检查服务状态
sudo systemctl status sqlite-app

# 查看应用日志
sudo journalctl -u sqlite-app
```

## 网络配置与访问

### 方案1: 通过网线连接到公司局域网

#### 1. 连接Jetson Nano到公司内网
- 使用网线将Jetson Nano的以太网端口与公司网络交换机或路由器的LAN端口相连
- 确保Jetson Nano已开机并正常运行

#### 2. 获取Jetson Nano的内网IP地址
有两种方法可以获取Jetson Nano的IP地址：

**方法一：直接在Jetson Nano上查看**
```bash
# 打开终端
# 输入以下命令查看IP地址
ifconfig
```
在输出结果中，找到`eth0`或`enp0s`开头的网络接口，其对应的`inet`后面的数值即为IP地址（如：192.168.1.100）。

**方法二：通过路由器管理界面查看**
- 登录公司路由器的管理界面（通常在浏览器中输入路由器IP地址，如192.168.1.1）
- 找到"设备列表"或"已连接设备"选项
- 查找名为"jetson-nano"或类似的设备，记录其IP地址

#### 3. 配置Jetson Nano的静态IP地址（推荐）
为了确保Jetson Nano的IP地址长期稳定，建议配置静态IP：

首先，确认您的网络接口名称（在ARM64架构上可能不是eth0）：
```bash
ip addr
```

查找以太网接口名称（通常以enp开头，如enp0s31f6）。

然后编辑网络配置文件：
```bash
# 编辑网络配置文件
sudo nano /etc/netplan/50-cloud-init.yaml
```

修改文件内容如下（根据公司网络环境调整参数，将<interface_name>替换为您实际的网络接口名称）：
```yaml
network:
  version: 2
  ethernets:
    <interface_name>:
      dhcp4: no
      addresses: [192.168.1.100/24]  # 替换为您想要的静态IP地址
      gateway4: 192.168.1.1  # 替换为公司路由器的网关地址
      nameservers:
        addresses: [114.114.114.114, 8.8.8.8]  # DNS服务器地址
```

应用配置：
```bash
sudo netplan apply
```

> 注意：配置静态IP地址前，请确保该IP地址未被其他设备使用，并且与公司网络的IP地址段相匹配。建议咨询公司网络管理员获取正确的网络参数。

#### 4. 在内网中访问应用
- 在公司内网中的任何一台计算机上打开浏览器
- 输入Jetson Nano的IP地址和端口号：`http://<jetson-nano-ip>:5000`
  例如：`http://192.168.1.100:5000`
- 如果一切正常，您应该能够看到应用的登录页面或首页

### 方案2: 配置公网访问
要让公网用户访问Jetson Nano上的应用，需要进行以下配置：

#### 1. 确认公司网络环境
- 联系公司网络管理员，确认是否可以进行端口转发
- 了解公司公网IP类型（静态或动态）

#### 2. 配置端口转发
在公司路由器上配置端口转发，将公网端口转发到Jetson Nano的5000端口：
- 登录路由器管理界面
- 找到"端口转发"或"虚拟服务器"选项
- 添加转发规则：
  - 外部端口：80（HTTP）或443（HTTPS，推荐）
  - 内部IP：Jetson Nano的内网IP地址（如192.168.1.100）
  - 内部端口：5000
  - 协议：TCP

#### 3. 防火墙配置
确保Jetson Nano的防火墙允许5000端口的流量：
```bash
sudo ufw allow 5000/tcp
sudo ufw enable
# 检查防火墙状态
sudo ufw status
```

#### 4. 配置动态DNS (如果公网IP是动态的)
如果公司公网IP是动态的，建议使用动态DNS服务（如No-IP、DuckDNS等）来绑定一个域名到您的公网IP：
1. 注册动态DNS服务账号
2. 获取一个域名（如your-company.dyndns.org）
3. 在Jetson Nano上安装动态DNS客户端，定期更新IP地址

以No-IP为例：
```bash
# 安装No-IP客户端
sudo apt-get install -y noip2
# 配置No-IP
sudo noip2 -C
```

#### 5. 访问应用
通过以下方式访问应用：
- 使用公网IP: `http://<your_public_ip>`（如果转发了80端口）或`http://<your_public_ip>:5000`
- 使用域名: `http://<your_domain>`（如果转发了80端口）或`http://<your_domain>:5000`

> 注意：为了安全起见，建议在生产环境中配置HTTPS。可以使用Let's Encrypt等服务获取免费SSL证书。

## 测试网络连接
配置完成后，测试网络连接是否正常：
```bash
# 在Jetson Nano上测试网络连通性
ping 192.168.1.1  # 替换为公司路由器的网关地址
ping 8.8.8.8  # 测试互联网连接

# 在公网计算机上测试能否访问Jetson Nano
ping <your_public_ip>  # 替换为公司公网IP
```

## 数据备份
定期备份数据库文件以防止数据丢失：
```bash
# 创建备份
cp instance/test_system.db instance/test_system_backup_$(date +%Y%m%d).db

# 可选：将备份复制到其他位置
```

## 应用更新

### Docker部署更新
当需要更新应用时：
1. 停止并删除现有容器：
```bash
docker stop sqlite-app
docker rm sqlite-app
```

2. 更新代码：
```bash
git pull  # 或手动更新代码
```

3. 重新构建镜像并运行：
```bash
docker build -t sqlite-system-app .
docker run -d --restart unless-stopped --name sqlite-app -p 5000:5000 -v $(pwd)/instance:/app/instance sqlite-system-app
```

### 非Docker部署更新
当需要更新应用时：
1. 进入项目目录：
```bash
cd sqlite-system-app
```

2. 更新代码：
```bash
git pull  # 或手动更新代码
```

3. 激活虚拟环境：
```bash
source venv/bin/activate
```

4. 安装可能的新依赖：
```bash
pip install -r requirements.txt
```

5. 迁移数据库（如果有模型更改）：
```bash
flask db migrate
flask db upgrade
```

6. 重启Gunicorn服务：
```bash
sudo systemctl restart sqlite-app
```

## 应用优化说明

本应用已针对Jetson Nano和20人左右的小公司环境进行了优化：

1. **多线程支持**：启用了多线程模式，可以同时处理多个请求
2. **数据库优化**：
   - 增加了连接池大小和溢出容量
   - 设置了连接超时和回收机制
   - 优化了SQLite锁机制
3. **缓存机制**：
   - 为仪表盘等频繁访问的页面添加了缓存
   - 减少数据库查询次数，提高响应速度
4. **Docker优化**：
   - 使用非root用户运行应用
   - 配置自动重启策略
   - 数据持久化存储

## 安全建议
1. 定期备份数据库文件
2. 使用强密码作为SECRET_KEY
3. 限制Jetson Nano的网络访问权限
4. 定期更新应用代码和依赖包

## 故障排除
1. **容器无法启动**：查看日志 `docker logs sqlite-app`
2. **数据库锁定问题**：重启容器 `docker restart sqlite-app`
3. **性能问题**：
   - 考虑优化Jetson Nano的散热（添加散热片或风扇）
   - 关闭不必要的后台服务
   - 针对ARM64架构，可适当降低应用的并发设置
4. **网络访问问题**：检查Jetson Nano的IP地址和网络连接
5. **无法获取IP地址**
   - 检查网线连接是否牢固
   - 确认公司网络交换机或路由器是否正常工作
   - 尝试重启Jetson Nano
   - 检查网络配置文件是否正确
6. **可以ping通Jetson Nano，但无法访问应用**
   - 确认应用是否正在运行（Docker部署：`docker ps`；非Docker部署：`sudo systemctl status sqlite-app`）
   - 检查Jetson Nano的防火墙设置，确保5000端口已开放：`sudo ufw status`
   - 确认应用监听的端口是否为5000（检查app.py文件或Docker运行命令）
7. **访问应用时出现错误**
   - 查看应用日志（Docker部署：`docker logs sqlite-app`；非Docker部署：`sudo journalctl -u sqlite-app`）
   - 确认环境变量配置是否正确（特别是SECRET_KEY）
   - 检查数据库是否初始化成功
8. **Docker构建失败（ARM64架构）**
   - 确保使用的基础镜像支持ARM64架构
   - 尝试添加`--platform=linux/arm64`参数重新构建
   - 检查Docker版本是否支持ARM64
9. **Python包安装失败（ARM64架构）**
   - 尝试使用`--no-binary :all:`参数从源码编译安装
   - 确保已安装所有必要的编译依赖（如build-essential、python3-dev等）
   - 对于特定包，可能需要访问其官方文档查看ARM64支持情况
10. **Gunicorn服务启动失败**
    - 检查服务配置文件中的路径是否正确
    - 确认虚拟环境中的Gunicorn已正确安装
    - 尝试减少worker数量以适应Jetson Nano的资源限制

## 联系方式
如有任何问题，请联系系统管理员。