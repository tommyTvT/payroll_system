# 工资管理系统

一个基于 Flask + 原生JavaScript的工资管理系统，支持管理员和员工两种角色。

## 项目架构

### 后端结构 (Flask)
```
app/
├── factory.py          # 应用工厂
├── __init__.py
├── models/             # 数据模型
│   ├── user.py
│   ├── position.py
│   └── work_record.py
├── routes/             # API路由
│   ├── auth.py
│   ├── positions.py
│   ├── users.py
│   └── work_records.py
├── utils/              # 工具函数
│   └── database.py
└── config.py           # 配置文件
```

### 前端结构 (原生JavaScript)
```
frontend/
├── app.js              # 主应用文件（纯JavaScript实现）
└── index.html          # HTML模板
```

## 功能特性

### 管理员功能
- 岗位管理（增删改查）
- 员工管理（增删改查）
- 查看所有工作记录
- **工作记录筛选**：支持按时间范围和员工筛选

### 员工功能
- 提交工作记录
- 查看个人工作记录

## 技术栈

### 后端
- **Flask**: Web框架
- **SQLAlchemy**: ORM数据库操作
- **Flask-JWT-Extended**: JWT认证
- **SQLite**: 数据库（开发环境）

### 前端
- **原生JavaScript**: 业务逻辑和DOM操作
- **Bootstrap 5**: UI框架
- **Fetch API**: HTTP请求

## 安装和运行

### 后端启动
```bash
# 激活虚拟环境
.venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动应用
python run.py
```

### 前端访问
打开浏览器访问：`http://localhost:5000`

## 默认账户

### 管理员账户
- 用户名：`admin`
- 密码：`admin123`

### 员工账户
- 用户名：`123`
- 密码：`123`

## API接口

### 认证接口
- `POST /api/login` - 用户登录
- `GET /api/me` - 获取当前用户信息

### 管理员接口
- `GET /api/admin/positions` - 获取岗位列表
- `POST /api/admin/positions` - 创建岗位
- `PUT /api/admin/positions/:id` - 更新岗位
- `DELETE /api/admin/positions/:id` - 删除岗位
- `GET /api/admin/users` - 获取用户列表
- `POST /api/admin/users` - 创建用户
- `DELETE /api/admin/users/:id` - 删除用户

### 工作记录接口
- `GET /api/work-records` - 获取工作记录（支持筛选参数）
- `POST /api/work-records` - 提交工作记录

### 筛选参数
- `start_date`: 开始日期 (YYYY-MM-DD)
- `end_date`: 结束日期 (YYYY-MM-DD)
- `user_id`: 员工ID

## 数据库模型

### User (用户)
- id: 主键
- username: 用户名
- password_hash: 密码哈希
- role: 角色 (admin/employee)
- position_id: 岗位ID（外键）
- created_at: 创建时间

### Position (岗位)
- id: 主键
- name: 岗位名称
- created_at: 创建时间

### WorkRecord (工作记录)
- id: 主键
- user_id: 用户ID（外键）
- work_date: 工作日期
- work_hours: 工作小时数
- description: 工作内容描述
- created_at: 创建时间

## 主要特性

### 1. 模块化架构
- 后端采用Flask应用工厂模式
- 前端采用原生JavaScript类封装
- 清晰的API接口设计

### 2. 安全认证
- JWT Token认证机制
- 密码哈希存储
- 角色权限控制（管理员/员工）

### 3. 工作记录管理
- 员工提交每日工作记录
- 管理员查看所有记录
- **高级筛选功能**：按时间范围和员工筛选

### 4. 响应式界面
- Bootstrap 5现代化UI设计
- 移动端友好
- 直观的用户交互

## 开发说明

### 代码规范
- 后端使用 Flask 应用工厂模式
- 前端采用面向对象的JavaScript编程
- API接口遵循 RESTful 设计原则
- 统一的错误处理和响应格式

### 安全特性
- JWT Token认证
- 密码哈希存储（Werkzeug security）
- 输入数据验证和过滤
- SQL注入防护（SQLAlchemy ORM）

### 部署说明
1. 配置数据库连接（生产环境建议使用MySQL/PostgreSQL）
2. 设置JWT密钥和加密盐
3. 配置静态文件服务
4. 设置生产环境变量

## 更新日志

### v2.0 (当前版本)
- 前端从Vue.js重构为原生JavaScript
- 添加工作记录筛选功能
- 优化用户界面和交互体验
- 修复已知问题和性能优化

### v1.0 (初始版本)
- 基础功能实现
- Vue.js前端框架
- Flask后端API