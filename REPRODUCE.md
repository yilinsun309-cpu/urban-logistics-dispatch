# 复现指南

## 离线分析

在项目根目录执行以下命令，在 Jupyter 中选择 Python 3 内核并运行全部单元。只依赖随附 CSV，不要求 MySQL。Notebook 重绘两张 SVG，并检查订单数量及四类异常。

```powershell
python -m pip install jupyterlab ipykernel
python -m jupyter lab dispatch.ipynb
```

## 启动 Web 应用

使用 Python 3.11 或 3.12、MySQL 8 和独立虚拟环境。在 MySQL 中执行 `CREATE DATABASE urban_demo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`，使用仅能管理此演示库的账号，需有建表、索引、视图和触发器权限。以下 PowerShell 命令从公开版根目录开始。

```powershell
cd code/backend
python -m pip install -r requirements.txt
$env:DB_NAME = "urban_demo"
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3306"
$env:DB_USER = Read-Host "MySQL user"
$env:DB_PASSWORD = [System.Net.NetworkCredential]::new("", (Read-Host "MySQL password" -AsSecureString)).Password
$env:DJANGO_SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(48))"
python manage.py check
python manage.py migrate
python manage.py seed_china_logistics --scale small
python manage.py runserver 127.0.0.1:8000
```

造数命令只在新建空库执行一次，会更新时间并安装数据库对象。无需再导入建表 SQL。后续启动沿用同一环境变量，仅执行 runserver。打开 http://127.0.0.1:8000/login/ 并选择匹配身份。仅供本机演示，客户 customer / customer123，调度员 dispatcher / dispatcher123，司机 driver / driver123，管理员 admin / admin123456。不要将演示账号或调试配置用于公网。

在同一环境进入 code/backend 后，可运行 `python performance_test.py` 观测本机订单写入和查询，测试事务结束时回滚。此脚本测量的操作与历史客户记录耗时不同。用 [SQL](data/export.sql) 查看新样本，保留随附快照以便复核报告。

本次隔离验证使用 Python 3.13、Django 6.0.4 和 MySQL 8.0.46。源码保留原依赖清单中的 Django 5.2.14，未在该固定版本组合下重新验证。
