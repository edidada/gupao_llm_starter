<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>EOGEE智能会话系统 - 后台管理</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Arial', sans-serif;
        }
        
        body {
            background-color: #121212;
            color: #e0e0e0;
            display: flex;
            min-height: 100vh;
        }
        
        /* 侧边栏样式 */
        .sidebar {
            width: 250px;
            background-color: #1e1e1e;
            border-right: 1px solid #333;
            padding: 20px 0;
            height: 100vh;
            position: sticky;
            top: 0;
        }
        
        .logo {
            text-align: center;
            padding: 20px 0;
            border-bottom: 1px solid #333;
            margin-bottom: 20px;
        }
        
        .logo h2 {
            color: #16baaa;
            font-size: 22px;
        }
        
        .nav-menu {
            list-style: none;
        }
        
        .nav-item {
            margin-bottom: 5px;
        }
        
        .nav-link {
            display: block;
            padding: 12px 20px;
            color: #b0b0b0;
            text-decoration: none;
            transition: all 0.3s;
            border-left: 3px solid transparent;
        }
        
        .nav-link:hover, .nav-link.active {
            background-color: #2d2d2d;
            color: #e0e0e0;
            border-left: 3px solid #16baaa;
        }
        
        .nav-link i {
            margin-right: 10px;
            width: 20px;
            text-align: center;
        }
        
        /* 主内容区样式 */
        .main-content {
            flex: 1;
            padding: 20px;
        }
        
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 0;
            border-bottom: 1px solid #333;
            margin-bottom: 20px;
        }
        
        .user-info {
            display: flex;
            align-items: center;
        }
        
        .user-avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background-color: #16baaa;
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-right: 10px;
            font-weight: bold;
        }
        
        .search-bar {
            display: flex;
            align-items: center;
            background-color: #2d2d2d;
            border-radius: 5px;
            padding: 8px 15px;
            width: 300px;
        }
        
        .search-bar input {
            background: transparent;
            border: none;
            color: #e0e0e0;
            width: 100%;
            padding: 5px;
            outline: none;
        }
        
        .search-bar i {
            margin-right: 10px;
            color: #b0b0b0;
        }
        
        /* 卡片样式 */
        .card-container {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .card {
            background-color: #1e1e1e;
            border-radius: 8px;
            padding: 20px;
            border: 1px solid #333;
            transition: transform 0.3s;
        }
        
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
        }
        
        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        
        .card-title {
            font-size: 16px;
            color: #b0b0b0;
        }
        
        .card-value {
            font-size: 28px;
            font-weight: bold;
            color: #16baaa;
            margin-bottom: 10px;
        }
        
        .card-footer {
            font-size: 14px;
            color: #b0b0b0;
        }
        
        /* 数据表格样式 */
        .data-table {
            width: 100%;
            background-color: #1e1e1e;
            border-radius: 8px;
            border: 1px solid #333;
            overflow: hidden;
        }
        
        .table-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 20px;
            border-bottom: 1px solid #333;
        }
        
        .table-title {
            font-size: 18px;
            font-weight: bold;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
        }
        
        th, td {
            padding: 15px 20px;
            text-align: left;
            border-bottom: 1px solid #333;
        }
        
        th {
            background-color: #2d2d2d;
            color: #b0b0b0;
            font-weight: normal;
        }
        
        tr:hover {
            background-color: #2d2d2d;
        }
        
        .status {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 12px;
        }
        
        .status.active {
            background-color: rgba(22, 186, 170, 0.2);
            color: #16baaa;
        }
        
        .status.inactive {
            background-color: rgba(255, 107, 107, 0.2);
            color: #ff6b6b;
        }
        
        .btn {
            padding: 8px 15px;
            border-radius: 5px;
            border: none;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.3s;
        }
        
        .btn-primary {
            background-color: #16baaa;
            color: white;
        }
        
        .btn-primary:hover {
            background-color: #119c8e;
        }
        
        .btn-outline {
            background-color: transparent;
            border: 1px solid #333;
            color: #b0b0b0;
        }
        
        .btn-outline:hover {
            background-color: #2d2d2d;
            color: #e0e0e0;
        }
        
        /* 响应式设计 */
        @media (max-width: 768px) {
            .sidebar {
                width: 70px;
                overflow: hidden;
            }
            
            .logo h2, .nav-link span {
                display: none;
            }
            
            .nav-link {
                text-align: center;
                padding: 15px 0;
            }
            
            .nav-link i {
                margin-right: 0;
                font-size: 20px;
            }
            
            .card-container {
                grid-template-columns: 1fr;
            }
            
            .search-bar {
                width: 200px;
            }
        }
    </style>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css">
</head>
<body>
    <!-- 侧边导航栏 -->
    <aside class="sidebar">
        <div class="logo">
            <h2>EOGEE</h2>
        </div>
        <ul class="nav-menu">
            <li class="nav-item">
                <a href="#" class="nav-link active">
                    <i class="fas fa-tachometer-alt"></i>
                    <span>控制面板</span>
                </a>
            </li>
            <li class="nav-item">
                <a href="#" class="nav-link">
                    <i class="fas fa-users"></i>
                    <span>用户管理</span>
                </a>
            </li>
            <li class="nav-item">
                <a href="#" class="nav-link">
                    <i class="fas fa-comments"></i>
                    <span>会话管理</span>
                </a>
            </li>
            <li class="nav-item">
                <a href="#" class="nav-link">
                    <i class="fas fa-cog"></i>
                    <span>系统设置</span>
                </a>
            </li>
            <li class="nav-item">
                <a href="#" class="nav-link">
                    <i class="fas fa-chart-line"></i>
                    <span>数据分析</span>
                </a>
            </li>
            <li class="nav-item">
                <a href="#" class="nav-link">
                    <i class="fas fa-file-alt"></i>
                    <span>日志记录</span>
                </a>
            </li>
        </ul>
    </aside>

    <!-- 主内容区 -->
    <main class="main-content">
        <div class="header">
            <div class="search-bar">
                <i class="fas fa-search"></i>
                <input type="text" placeholder="搜索...">
            </div>
            <div class="user-info">
                <button class="user-avatar" onclick="window.location.href='/admin/auth/logout.php'">退出</button>
            </div>
        </div>

        <!-- 数据概览卡片 -->
        <div class="card-container">
            <div class="card">
                <div class="card-header">
                    <div class="card-title">活跃用户</div>
                    <i class="fas fa-users" style="color: #16baaa;"></i>
                </div>
                <div class="card-value">1,248</div>
                <div class="card-footer">较上周 ↑12%</div>
            </div>
            <div class="card">
                <div class="card-header">
                    <div class="card-title">今日会话</div>
                    <i class="fas fa-comments" style="color: #16baaa;"></i>
                </div>
                <div class="card-value">3,456</div>
                <div class="card-footer">较昨日 ↑5%</div>
            </div>
            <div class="card">
                <div class="card-header">
                    <div class="card-title">问题解决率</div>
                    <i class="fas fa-check-circle" style="color: #16baaa;"></i>
                </div>
                <div class="card-value">92%</div>
                <div class="card-footer">目标 95%</div>
            </div>
            <div class="card">
                <div class="card-header">
                    <div class="card-title">系统负载</div>
                    <i class="fas fa-server" style="color: #16baaa;"></i>
                </div>
                <div class="card-value">65%</div>
                <div class="card-footer">运行正常</div>
            </div>
        </div>

        <!-- 最近会话表格 -->
        <div class="data-table">
            <div class="table-header">
                <div class="table-title">最近会话</div>
                <button class="btn btn-primary">查看全部</button>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>会话ID</th>
                        <th>用户</th>
                        <th>开始时间</th>
                        <th>持续时间</th>
                        <th>状态</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>#12345</td>
                        <td>user@example.com</td>
                        <td>2023-05-15 14:30</td>
                        <td>12分钟</td>
                        <td><span class="status active">已解决</span></td>
                        <td>
                            <button class="btn btn-outline">详情</button>
                        </td>
                    </tr>
                    <tr>
                        <td>#12344</td>
                        <td>user2@example.com</td>
                        <td>2023-05-15 13:45</td>
                        <td>8分钟</td>
                        <td><span class="status active">已解决</span></td>
                        <td>
                            <button class="btn btn-outline">详情</button>
                        </td>
                    </tr>
                    <tr>
                        <td>#12343</td>
                        <td>user3@example.com</td>
                        <td>2023-05-15 12:20</td>
                        <td>25分钟</td>
                        <td><span class="status inactive">未解决</span></td>
                        <td>
                            <button class="btn btn-outline">详情</button>
                        </td>
                    </tr>
                    <tr>
                        <td>#12342</td>
                        <td>user4@example.com</td>
                        <td>2023-05-15 11:05</td>
                        <td>15分钟</td>
                        <td><span class="status active">已解决</span></td>
                        <td>
                            <button class="btn btn-outline">详情</button>
                        </td>
                    </tr>
                    <tr>
                        <td>#12341</td>
                        <td>user5@example.com</td>
                        <td>2023-05-15 10:30</td>
                        <td>18分钟</td>
                        <td><span class="status active">已解决</span></td>
                        <td>
                            <button class="btn btn-outline">详情</button>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </main>
</body>
</html>