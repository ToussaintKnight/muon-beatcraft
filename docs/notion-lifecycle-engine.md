# 伯图馆生命周期引擎

自动维护「业界雷达-升级-试验场」数据库中每条知识的**保鲜状态**。

## 规则

| 规则 | 触发条件 | 动作 |
|------|---------|------|
| 鲜活→需重审 | 最近自检 > 30天 | 保鲜状态 = "需重审" |
| 需重审→已过期 | 最近自检 > 90天 | 保鲜状态 = "已过期" |
| 新条目默认值 | 无状态/保鲜/纯度 | 初始化: 待处理/鲜活/0.3 |
| 引力W继承 | 无引力W但有旧相关性 | 从相关性字段迁移 |

## 部署

脚本位于 `~/.hermes/scripts/notion-lifecycle-sync.py`。

通过 Hermes cron 自动运行，每天 03:00 北京时区执行：

```bash
hermes cron list          # 查看任务
hermes cron run <job_id>  # 手动触发
```

## 手动执行

```bash
python3 ~/.hermes/scripts/notion-lifecycle-sync.py
```
