<?php
session_start();
// 判定是否登录
if (!isset($_SESSION['username']) || empty($_SESSION['username'])) {
    header("Location: /auth/login.php");
    exit();
}
?>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>EOGEE智能会话系统</title>
    <link rel="stylesheet" href="/css/style.css">
    <link rel="icon" href="/public/pic/logomini-2.ico" type="image/x-icon">
    <script type="text/javascript">
        function confirmLogout() {
            if (confirm("确定要退出登录吗？")) {
                window.location.href = "/auth/login.php";
            }
        }
    </script>
</head>
<body>
    <!-- 顶部导航栏 -->
    <div class="header">
        <button class="nav-btn" onclick="window.location.href='/index.php'">首页</button>
        <h1>EOGEE智能会话系统</h1>
        <button class="login-btn" onclick="confirmLogout()">退出</button>
    </div>
    <!-- 主内容区域 -->
    <div class="main-content">
        <h2>请从以下功能中选择以开始会话：</h2>
        <div class="function-buttons">
            <!-- 添加跳转链接 -->
            <button onclick="window.location.href='/index/photovoltaicExper.php'">光伏领域专家（智能客服）</button>
            <button onclick="window.location.href='/index/img2MDR.php'">图像报告诊断（智能图像报告判定）</button>            
            <button onclick="window.location.href='/index/know2report.php'">教师助手（多轮对话模板报告生成）</button>
        </div>
        <br>
        <div class="function-buttons">
            <button onclick="window.location.href='/index/text2sql.php'">数据库查询（精准数据匹配）</button>
            <button onclick="window.location.href='/index/table2sql.php'">表格转SQL语句（模板代码生成助手）</button>
            <button onclick="window.location.href='/index/text2QA.php'">多段落文本转问答（数据集/知识库制作）</button>
        </div>
        <br>
