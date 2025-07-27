-- Mimi定制版 - 数据库初始化脚本
-- 数据库: mimi
-- 版本: 1.0

-- 设置字符集
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS `mimi` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `mimi`;

-- ----------------------------
-- 卡密表
-- ----------------------------
DROP TABLE IF EXISTS `licenses`;
CREATE TABLE `licenses` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `license_key` varchar(50) NOT NULL COMMENT '卡密',
  `key_type` varchar(20) NOT NULL COMMENT '卡密类型：7d, 30d, 90d, 365d',
  `status` varchar(20) NOT NULL DEFAULT 'unused' COMMENT '状态：unused, active, expired, banned',
  `hardware_id` varchar(255) DEFAULT NULL COMMENT '硬件指纹',
  `activated_at` datetime DEFAULT NULL COMMENT '激活时间',
  `expires_at` datetime DEFAULT NULL COMMENT '过期时间',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `last_check` datetime DEFAULT NULL COMMENT '最后验证时间',
  `user_info` text DEFAULT NULL COMMENT '用户信息JSON',
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_license_key` (`license_key`),
  KEY `idx_status` (`status`),
  KEY `idx_hardware_id` (`hardware_id`),
  KEY `idx_expires_at` (`expires_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='卡密表';

-- ----------------------------
-- 用户表
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `hardware_id` varchar(255) NOT NULL COMMENT '硬件指纹',
  `license_key` varchar(50) NOT NULL COMMENT '关联的卡密',
  `software_version` varchar(20) NOT NULL DEFAULT '1.0' COMMENT '软件版本',
  `last_login` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '最后登录时间',
  `login_count` int(11) NOT NULL DEFAULT 0 COMMENT '登录次数',
  `client_info` text DEFAULT NULL COMMENT '客户端信息JSON',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_hardware_id` (`hardware_id`),
  KEY `idx_license_key` (`license_key`),
  KEY `idx_last_login` (`last_login`),
  CONSTRAINT `fk_users_license` FOREIGN KEY (`license_key`) REFERENCES `licenses` (`license_key`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ----------------------------
-- 系统配置表
-- ----------------------------
DROP TABLE IF EXISTS `system_config`;
CREATE TABLE `system_config` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `config_key` varchar(50) NOT NULL COMMENT '配置键',
  `config_value` text NOT NULL COMMENT '配置值',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_config_key` (`config_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- ----------------------------
-- 更新日志表
-- ----------------------------
DROP TABLE IF EXISTS `update_logs`;
CREATE TABLE `update_logs` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `version` varchar(20) NOT NULL COMMENT '版本号',
  `download_url` varchar(500) NOT NULL COMMENT '下载链接',
  `update_description` text DEFAULT NULL COMMENT '更新说明',
  `is_force_update` tinyint(1) NOT NULL DEFAULT 0 COMMENT '是否强制更新',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `is_active` tinyint(1) NOT NULL DEFAULT 1 COMMENT '是否激活',
  PRIMARY KEY (`id`),
  KEY `idx_version` (`version`),
  KEY `idx_is_active` (`is_active`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='更新日志表';

-- ----------------------------
-- 操作日志表
-- ----------------------------
DROP TABLE IF EXISTS `operation_logs`;
CREATE TABLE `operation_logs` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `operation_type` varchar(50) NOT NULL COMMENT '操作类型',
  `license_key` varchar(50) DEFAULT NULL COMMENT '相关卡密',
  `hardware_id` varchar(255) DEFAULT NULL COMMENT '硬件指纹',
  `ip_address` varchar(45) DEFAULT NULL COMMENT 'IP地址',
  `user_agent` varchar(500) DEFAULT NULL COMMENT 'User Agent',
  `operation_data` text DEFAULT NULL COMMENT '操作数据JSON',
  `result` varchar(20) NOT NULL COMMENT '结果：success, failed, error',
  `error_message` text DEFAULT NULL COMMENT '错误信息',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_operation_type` (`operation_type`),
  KEY `idx_license_key` (`license_key`),
  KEY `idx_hardware_id` (`hardware_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_result` (`result`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';

-- ----------------------------
-- 初始化系统配置数据
-- ----------------------------
INSERT INTO `system_config` (`config_key`, `config_value`) VALUES
('software_version', '1.0'),
('update_check_interval', '3600'),
('max_devices_per_license', '1'),
('license_prefix', 'Kun'),
('admin_token', '42068654891'),
('encryption_key', 'MYK'),
('server_url', 'http://47.120.59.48:5000'),
('purchase_url', 'https://myklbwnb.icu/purchase'),
('support_email', 'support@mimi.com'),
('company_name', 'Mimi定制版'),
('api_rate_limit', '100'),
('session_timeout', '7200'),
('enable_offline_mode', '1'),
('log_retention_days', '90');

-- ----------------------------
-- 初始化测试卡密（可选）
-- ----------------------------
-- 插入一些测试卡密，生产环境可删除
INSERT INTO `licenses` (`license_key`, `key_type`, `status`) VALUES
('Kun-TEST-0001-DEMO', '30d', 'unused'),
('Kun-TEST-0002-DEMO', '7d', 'unused'),
('Kun-TEST-0003-DEMO', '90d', 'unused'),
('Kun-TEST-0004-DEMO', '365d', 'unused'),
('Kun-ADMIN-MASTER-42068654891', '365d', 'unused');

-- ----------------------------
-- 初始化更新信息（示例）
-- ----------------------------
INSERT INTO `update_logs` (`version`, `download_url`, `update_description`, `is_force_update`, `is_active`) VALUES
('1.0', 'https://myklbwnb.icu/downloads/mimi_v1.0.exe', '初始版本发布\n- 基础功能实现\n- 卡密验证系统\n- 硬件绑定保护', 0, 1);

-- ----------------------------
-- 创建视图：用户统计
-- ----------------------------
CREATE OR REPLACE VIEW `v_user_stats` AS
SELECT 
    DATE(created_at) as date,
    COUNT(*) as new_users,
    COUNT(CASE WHEN last_login >= DATE_SUB(NOW(), INTERVAL 7 DAY) THEN 1 END) as active_users_7d,
    COUNT(CASE WHEN last_login >= DATE_SUB(NOW(), INTERVAL 30 DAY) THEN 1 END) as active_users_30d
FROM users 
GROUP BY DATE(created_at)
ORDER BY date DESC;

-- ----------------------------
-- 创建视图：卡密统计
-- ----------------------------
CREATE OR REPLACE VIEW `v_license_stats` AS
SELECT 
    key_type,
    status,
    COUNT(*) as count,
    COUNT(CASE WHEN created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) THEN 1 END) as created_last_7d,
    COUNT(CASE WHEN activated_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) THEN 1 END) as activated_last_7d
FROM licenses 
GROUP BY key_type, status;

-- ----------------------------
-- 创建存储过程：生成卡密
-- ----------------------------
DELIMITER ;;
CREATE PROCEDURE `sp_generate_license`(
    IN p_key_type VARCHAR(20),
    IN p_quantity INT,
    OUT p_generated_count INT
)
BEGIN
    DECLARE i INT DEFAULT 0;
    DECLARE new_license_key VARCHAR(50);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_generated_count = 0;
    END;
    
    START TRANSACTION;
    
    WHILE i < p_quantity DO
        -- 生成卡密（简化版，实际应用中需要更复杂的生成逻辑）
        SET new_license_key = CONCAT('Kun-', 
            UPPER(SUBSTRING(MD5(CONCAT(NOW(), RAND(), i)), 1, 4)), '-',
            UPPER(SUBSTRING(MD5(CONCAT(NOW(), RAND(), i+1)), 1, 4)), '-',
            UPPER(SUBSTRING(MD5(CONCAT(NOW(), RAND(), i+2)), 1, 4)));
        
        -- 检查是否已存在
        IF NOT EXISTS (SELECT 1 FROM licenses WHERE license_key = new_license_key) THEN
            INSERT INTO licenses (license_key, key_type) VALUES (new_license_key, p_key_type);
            SET i = i + 1;
        END IF;
    END WHILE;
    
    SET p_generated_count = i;
    COMMIT;
END ;;
DELIMITER ;

-- ----------------------------
-- 创建存储过程：清理过期数据
-- ----------------------------
DELIMITER ;;
CREATE PROCEDURE `sp_cleanup_expired_data`()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
    END;
    
    START TRANSACTION;
    
    -- 更新过期的卡密状态
    UPDATE licenses 
    SET status = 'expired' 
    WHERE status = 'active' 
    AND expires_at <= NOW();
    
    -- 删除超过保留期的日志
    DELETE FROM operation_logs 
    WHERE created_at < DATE_SUB(NOW(), INTERVAL 90 DAY);
    
    COMMIT;
END ;;
DELIMITER ;

-- ----------------------------
-- 创建触发器：记录卡密状态变更
-- ----------------------------
DELIMITER ;;
CREATE TRIGGER `tr_license_status_change` 
AFTER UPDATE ON `licenses`
FOR EACH ROW 
BEGIN
    IF OLD.status != NEW.status THEN
        INSERT INTO operation_logs (
            operation_type, 
            license_key, 
            hardware_id,
            operation_data,
            result
        ) VALUES (
            'license_status_change',
            NEW.license_key,
            NEW.hardware_id,
            JSON_OBJECT(
                'old_status', OLD.status,
                'new_status', NEW.status,
                'change_time', NOW()
            ),
            'success'
        );
    END IF;
END ;;
DELIMITER ;

-- ----------------------------
-- 创建索引优化
-- ----------------------------
-- 为经常查询的字段创建组合索引
CREATE INDEX `idx_license_status_type` ON `licenses` (`status`, `key_type`);
CREATE INDEX `idx_license_expires_status` ON `licenses` (`expires_at`, `status`);
CREATE INDEX `idx_users_login_version` ON `users` (`last_login`, `software_version`);
CREATE INDEX `idx_operation_logs_type_time` ON `operation_logs` (`operation_type`, `created_at`);

-- ----------------------------
-- 设置权限（根据实际需要调整）
-- ----------------------------
-- 注意：生产环境中应该创建专门的应用用户，而不是使用root
-- CREATE USER 'mimi_app'@'%' IDENTIFIED BY 'your_secure_password';
-- GRANT SELECT, INSERT, UPDATE, DELETE ON mimi.* TO 'mimi_app'@'%';
-- FLUSH PRIVILEGES;

SET FOREIGN_KEY_CHECKS = 1;

-- ----------------------------
-- 完成初始化
-- ----------------------------
SELECT 'Database initialization completed successfully!' AS result; 