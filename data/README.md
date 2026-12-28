# 样本与来源

[orders.csv](orders.csv) 来自项目自带的[生成器](../code/backend/apps/reports/management/commands/seed_china_logistics.py)。在独立 MySQL 8.0 空库完成迁移后运行 small 档，按[导出查询](export.sql)左连接订单、支付与任务。只导出业务字段，不包含联系人、地址、车牌或账号。无外部抓取和真实客户数据。

每行一笔订单。order_id 和 area_id 是合成主键与区域键。status 表示订单状态，priority 为 normal、urgent 或 express。distance_km 和 weight_kg 分别以公里、公斤计。estimated_fee 和 amount 是以元计的预估运费与支付记录金额，未付款也有应付金额。payment_status 来自订单，payment_record 来自支付表。task_status 为空代表尚无任务。

生成器随机抽取日期、优先级和履约状态。固定 CSV 用于逐数复现，重新造数会改变分布。历史记录不等同于实时派单日志。

[timings.csv](timings.csv) 抄录自项目原技术报告的 MySQL Workbench 性能记录表，按 1 秒等于 1,000 毫秒换算。各项各观测一次，审核队列的 0 来自显示值 0.000 秒。该表与本次订单快照、独立的订单性能脚本分属不同运行，不能直接比较。
