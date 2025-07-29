# Mimi定制版 - 管理员操作指南

## 📋 概述

本指南详细说明管理员如何操作和管理Mimi定制版的卡密验证系统，包括卡密生成、用户管理、系统监控等功能。

## [SECURE] 管理员权限

### 管理员信息
- **管理员令牌**：`42068654891`
- **服务器地址**：`http://47.120.59.48:5000`
- **管理面板**：`http://47.120.59.48:5000`
- **数据库**：阿里云RDS MySQL

### 权限说明
- [OK] 生成卡密
- [OK] 查看用户统计
- [OK] 管理卡密状态
- [OK] 查看操作日志
- [OK] 发布软件更新
- [OK] 系统配置管理

## 🎫 卡密生成管理

### 1. 通过API生成卡密

#### 生成单个卡密类型：
```bash
curl -X POST http://47.120.59.48:5000/api/v1/license/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: 42068654891" \
  -d '{
    "key_type": "30d",
    "quantity": 10
  }'
```

#### 批量生成不同类型：
```bash
# 生成7天卡密
curl -X POST http://47.120.59.48:5000/api/v1/license/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: 42068654891" \
  -d '{"key_type": "7d", "quantity": 50}'

# 生成30天卡密  
curl -X POST http://47.120.59.48:5000/api/v1/license/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: 42068654891" \
  -d '{"key_type": "30d", "quantity": 100}'

# 生成365天卡密
curl -X POST http://47.120.59.48:5000/api/v1/license/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: 42068654891" \
  -d '{"key_type": "365d", "quantity": 20}'
```

#### 响应示例：
```json
{
  "success": true,
  "message": "成功生成 10 个卡密",
  "licenses": [
    "Kun-A1B2-C3D4-E5F6",
    "Kun-G7H8-I9J0-K1L2",
    "..."
  ],
  "key_type": "30d"
}
```

### 2. 通过数据库直接生成

#### 使用存储过程：
```sql
-- 连接数据库
mysql -h rm-f8z3k8k041qa2u3mc.mysql.rds.aliyuncs.com -u root -pm18003918041- mimi

-- 生成卡密
CALL sp_generate_license('30d', 50, @count);
SELECT @count as generated_count;

-- 查看生成的卡密
SELECT * FROM licenses WHERE created_at >= NOW() - INTERVAL 1 HOUR ORDER BY created_at DESC;
```

### 3. 卡密格式说明

#### 卡密结构：
```
格式：Kun-XXXX-XXXX-XXXX
示例：Kun-A1B2-C3D4-E5F6

组成部分：
├── Kun-     # 固定前缀
├── XXXX-    # 随机字符组1
├── XXXX-    # 随机字符组2  
└── XXXX     # 随机字符组3
```

#### 卡密类型：
| 类型 | 有效期 | 用途 | 建议售价 |
|------|--------|------|----------|
| 7d   | 7天    | 试用版 | ¥9.9 |
| 30d  | 30天   | 标准版 | ¥29.9 |
| 90d  | 90天   | 专业版 | ¥79.9 |
| 365d | 365天  | 企业版 | ¥199.9 |

## [STATS] 系统监控与统计

### 1. 获取系统统计

#### API查询：
```bash
curl -X GET http://47.120.59.48:5000/api/v1/stats \
  -H "Authorization: 42068654891"
```

#### 响应示例：
```json
{
  "license_stats": {
    "total": 1000,
    "active": 350,
    "expired": 120,
    "unused": 530
  },
  "user_stats": {
    "total": 370,
    "active_last_7_days": 280
  },
  "updated_at": "2024-01-15T10:30:00"
}
```

### 2. 数据库查询统计

#### 关键SQL查询：

```sql
-- 卡密状态统计
SELECT 
    key_type,
    status,
    COUNT(*) as count
FROM licenses 
GROUP BY key_type, status;

-- 用户活跃度统计
SELECT 
    DATE(last_login) as date,
    COUNT(*) as active_users
FROM users 
WHERE last_login >= DATE_SUB(NOW(), INTERVAL 30 DAY)
GROUP BY DATE(last_login)
ORDER BY date DESC;

-- 收入统计（基于激活的卡密）
SELECT 
    key_type,
    COUNT(*) as sold_count,
    CASE key_type
        WHEN '7d' THEN COUNT(*) * 9.9
        WHEN '30d' THEN COUNT(*) * 29.9
        WHEN '90d' THEN COUNT(*) * 79.9
        WHEN '365d' THEN COUNT(*) * 199.9
    END as estimated_revenue
FROM licenses 
WHERE status IN ('active', 'expired')
GROUP BY key_type;
```

### 3. 实时监控

#### 使用视图查看统计：
```sql
-- 用户统计视图
SELECT * FROM v_user_stats LIMIT 30;

-- 卡密统计视图  
SELECT * FROM v_license_stats;
```

## 👥 用户管理

### 1. 查看用户列表

#### API查询：
```bash
# 获取用户列表（分页）
curl -X GET "http://47.120.59.48:5000/api/v1/license/list?page=1&per_page=20" \
  -H "Authorization: 42068654891"

# 查看特定状态的卡密
curl -X GET "http://47.120.59.48:5000/api/v1/license/list?status=active&page=1" \
  -H "Authorization: 42068654891"
```

### 2. 用户问题处理

#### 常见问题及处理：

**1. 硬件指纹变化**
```sql
-- 查看用户信息
SELECT * FROM licenses WHERE license_key = 'Kun-XXXX-XXXX-XXXX';
SELECT * FROM users WHERE license_key = 'Kun-XXXX-XXXX-XXXX';

-- 重置硬件绑定
UPDATE licenses SET hardware_id = NULL WHERE license_key = 'Kun-XXXX-XXXX-XXXX';
DELETE FROM users WHERE license_key = 'Kun-XXXX-XXXX-XXXX';
```

**2. 卡密状态管理**
```sql
-- 激活卡密
UPDATE licenses SET status = 'unused' WHERE license_key = 'Kun-XXXX-XXXX-XXXX';

-- 禁用卡密
UPDATE licenses SET status = 'banned' WHERE license_key = 'Kun-XXXX-XXXX-XXXX';

-- 延长有效期
UPDATE licenses SET expires_at = DATE_ADD(expires_at, INTERVAL 30 DAY) 
WHERE license_key = 'Kun-XXXX-XXXX-XXXX';
```

**3. 查看用户活动**
```sql
-- 查看特定用户的登录记录
SELECT 
    u.hardware_id,
    u.license_key,
    u.last_login,
    u.login_count,
    l.expires_at,
    l.status
FROM users u
JOIN licenses l ON u.license_key = l.license_key
WHERE l.license_key = 'Kun-XXXX-XXXX-XXXX';

-- 查看操作日志
SELECT * FROM operation_logs 
WHERE license_key = 'Kun-XXXX-XXXX-XXXX' 
ORDER BY created_at DESC 
LIMIT 50;
```

## [REFRESH] 软件更新管理

### 1. 发布新版本

#### 添加更新信息：
```sql
INSERT INTO update_logs (
    version, 
    download_url, 
    update_description, 
    is_force_update, 
    is_active
) VALUES (
    '1.1',
    'https://myklbwnb.icu/downloads/mimi_v1.1.exe',
    '新版本更新内容：\n- 修复已知问题\n- 优化用户体验\n- 新增功能模块',
    0,  -- 0=可选更新, 1=强制更新
    1   -- 1=激活, 0=禁用
);
```

### 2. 管理更新策略

#### 更新策略控制：
```sql
-- 设置强制更新
UPDATE update_logs SET is_force_update = 1 WHERE version = '1.1';

-- 禁用旧版本更新
UPDATE update_logs SET is_active = 0 WHERE version < '1.1';

-- 查看当前激活的更新
SELECT * FROM update_logs WHERE is_active = 1 ORDER BY created_at DESC;
```

## [CONFIG] 系统维护

### 1. 日常维护任务

#### 清理过期数据：
```sql
-- 执行清理存储过程
CALL sp_cleanup_expired_data();

-- 手动清理操作日志
DELETE FROM operation_logs WHERE created_at < DATE_SUB(NOW(), INTERVAL 90 DAY);

-- 更新过期卡密状态
UPDATE licenses SET status = 'expired' 
WHERE status = 'active' AND expires_at <= NOW();
```

#### 数据库优化：
```sql
-- 优化表结构
OPTIMIZE TABLE licenses, users, operation_logs;

-- 重建索引
ALTER TABLE licenses DROP INDEX idx_license_status_type;
ALTER TABLE licenses ADD INDEX idx_license_status_type (status, key_type);

-- 查看表状态
SHOW TABLE STATUS WHERE Name IN ('licenses', 'users', 'operation_logs');
```

### 2. 备份管理

#### 数据库备份：
```bash
# 创建备份脚本 backup.sh
#!/bin/bash
DATE=$(date +"%Y%m%d_%H%M%S")
BACKUP_DIR="/backup/mimi"
mkdir -p $BACKUP_DIR

# 备份数据库
mysqldump -h rm-f8z3k8k041qa2u3mc.mysql.rds.aliyuncs.com \
  -u root -pm18003918041- \
  --single-transaction \
  --lock-tables=false \
  mimi > $BACKUP_DIR/mimi_backup_$DATE.sql

# 压缩备份文件
gzip $BACKUP_DIR/mimi_backup_$DATE.sql

echo "备份完成: mimi_backup_$DATE.sql.gz"
```

#### 自动备份设置：
```bash
# 添加到crontab（每天凌晨3点备份）
crontab -e
# 添加以下行：
0 3 * * * /path/to/backup.sh
```

### 3. 性能监控

#### 关键指标监控：
```sql
-- 连接数监控
SHOW STATUS LIKE 'Threads_connected';

-- 查询性能监控
SELECT 
    SUBSTRING(sql_text, 1, 50) as query,
    exec_count,
    avg_timer_wait/1000000000 as avg_time_sec
FROM performance_schema.events_statements_summary_by_digest
ORDER BY avg_timer_wait DESC
LIMIT 10;

-- 表空间使用情况
SELECT 
    TABLE_NAME,
    ROUND(((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024), 2) AS "Size (MB)"
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'mimi'
ORDER BY (DATA_LENGTH + INDEX_LENGTH) DESC;
```

## [CHART] 业务分析

### 1. 销售数据分析

#### 销售趋势分析：
```sql
-- 每日激活统计
SELECT 
    DATE(activated_at) as date,
    key_type,
    COUNT(*) as activations
FROM licenses 
WHERE activated_at IS NOT NULL
    AND activated_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
GROUP BY DATE(activated_at), key_type
ORDER BY date DESC, key_type;

-- 收入统计
SELECT 
    YEAR(activated_at) as year,
    MONTH(activated_at) as month,
    key_type,
    COUNT(*) as sales_count,
    CASE key_type
        WHEN '7d' THEN COUNT(*) * 9.9
        WHEN '30d' THEN COUNT(*) * 29.9
        WHEN '90d' THEN COUNT(*) * 79.9
        WHEN '365d' THEN COUNT(*) * 199.9
    END as revenue
FROM licenses 
WHERE status != 'unused'
GROUP BY YEAR(activated_at), MONTH(activated_at), key_type
ORDER BY year DESC, month DESC;
```

### 2. 用户行为分析

#### 用户留存分析：
```sql
-- 用户留存率
SELECT 
    DATEDIFF(last_login, created_at) as retention_days,
    COUNT(*) as user_count
FROM users 
GROUP BY DATEDIFF(last_login, created_at)
ORDER BY retention_days;

-- 活跃用户分析
SELECT 
    CASE 
        WHEN DATEDIFF(NOW(), last_login) <= 1 THEN '今日活跃'
        WHEN DATEDIFF(NOW(), last_login) <= 7 THEN '7日活跃'
        WHEN DATEDIFF(NOW(), last_login) <= 30 THEN '30日活跃'
        ELSE '非活跃'
    END as activity_level,
    COUNT(*) as user_count
FROM users
GROUP BY activity_level;
```

## 🚨 故障处理

### 1. 常见故障及解决

#### 服务器无响应：
```bash
# 检查服务状态
systemctl status MimiLicenseServer

# 重启服务
systemctl restart MimiLicenseServer

# 查看日志
tail -f /var/log/mimi/license_server.log
```

#### 数据库连接失败：
```bash
# 测试数据库连接
mysql -h rm-f8z3k8k041qa2u3mc.mysql.rds.aliyuncs.com -u root -pm18003918041- -e "SELECT 1"

# 检查网络连通性
ping rm-f8z3k8k041qa2u3mc.mysql.rds.aliyuncs.com

# 检查防火墙
netstat -tlnp | grep 3306
```

### 2. 应急预案

#### 服务器故障：
1. **临时措施**：启用备用服务器
2. **数据恢复**：从备份恢复数据
3. **服务切换**：更新DNS指向
4. **用户通知**：发布维护公告

#### 大量激活失败：
1. **问题定位**：检查错误日志
2. **服务重启**：重启相关服务
3. **数据检查**：验证数据完整性
4. **用户安抚**：提供临时解决方案

## 📞 联系信息

### 技术支持
- **服务器供应商**：阿里云
- **数据库支持**：阿里云RDS技术支持
- **监控报警**：配置钉钉/邮件通知

### 应急联系
- **主管理员**：XXXXXXX
- **技术负责人**：XXXXXXX
- **业务负责人**：XXXXXXX

---

**注意事项**：
1. 所有管理操作请做好记录
2. 重要操作前请先备份数据
3. 定期检查系统运行状态
4. 及时响应用户反馈问题 